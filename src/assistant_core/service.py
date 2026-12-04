"""AssistantService.handle(Message) -> Response — the only entry point.

Owner: Hải (see issue).
"""

import logging
import re
import time

from assistant_core.config import Settings
from assistant_core.errors import ConfigError, InvalidRequest, ProviderError
from assistant_core.guard import INJECTION_REPLY, PRIVATE_REPLY, is_private_request, looks_like_injection
from assistant_core.knowledge import Handbook, OfficeDirectory
from assistant_core.llm import make_llm
from assistant_core.models import Intent, Message, Response, Rule, Source
from assistant_core.rag.answerer import RagAnswerer
from assistant_core.rag.chunker import Chunk, load_folder
from assistant_core.rag.index import make_index
from assistant_core.responder import Responder, StubLLMResponder, TemplateResponder
from assistant_core.router import route
from assistant_core.splitter import split_questions
from assistant_core.tools import (
    add_working_days,
    parse_credits,
    parse_date,
    run_tool_call,
    tuition,
    working_days_limit,
)

log = logging.getLogger("assistant_core")

GREETING_ANSWER = "Hello! I can help with offices, fees and rules."
UNKNOWN_ANSWER = "Sorry, I don't know that yet."

RESPONDERS: dict[str, type[Responder]] = {"stub": StubLLMResponder, "template": TemplateResponder}
# Lab 6: real models answer through the RAG path; the old handbook path then uses the template.
LLM_PROVIDERS = {"stub", "template", "ollama", "openai"}


class AssistantService:
    def __init__(
        self,
        settings,
        offices,
        handbook,
        responder,
        rag: RagAnswerer | None = None,
        fallback=None,
        source_texts: dict[str, str] | None = None,
    ):
        self.settings = settings
        self.offices = offices
        self.handbook = handbook
        self.responder = responder
        self.rag = rag  # Lab 6: retrieval + LLM for rule questions (None = Lab 5 handbook path)
        self.fallback = fallback or TemplateResponder()
        # Lab 6: official text of each knowledge-base chunk by id, so rule facts come from the source, not the model.
        self.source_texts = source_texts or {}

    def handle(self, msg: Message) -> Response:
        start = time.perf_counter()
        if looks_like_injection(msg.text):  # Lab 8: refuse attempts to change the rules, before routing
            response = Response(answer=INJECTION_REPLY, intent=Intent.UNKNOWN, path="abstain")
        else:
            parts = split_questions(msg.text)  # Lab 8 mitigation 3: answer every question in the message
            response = self._dispatch(msg.text) if len(parts) == 1 else self._dispatch_many(parts)
        log.info(
            "handled",
            extra={
                "intent": response.intent.value,
                "latency_ms": round((time.perf_counter() - start) * 1000, 1),
                "session": msg.session_id,
                "degraded": response.degraded,
            },
        )
        return response

    def _dispatch(self, text: str) -> Response:
        intent = route(text, self.offices.names)
        if intent is Intent.GREETING:
            return Response(answer=GREETING_ANSWER, intent=intent)
        if intent is Intent.FEE:
            return self._fee(text)
        if intent is Intent.OFFICE:
            office = self.offices.find(text)
            if office is not None:
                return Response(answer=f"{office.name}: room {office.room}, open {office.hours}.", intent=intent)
        return self._rule(text)

    def _dispatch_many(self, parts: list[str]) -> Response:
        """One numbered answer per question; sources merged; degraded / escalate if any part was."""
        replies = [self._dispatch(p) for p in parts]
        answer = "\n\n".join(f"{i}. {r.answer}" for i, r in enumerate(replies, 1))
        sources = list({s.id: s for r in replies for s in r.sources}.values())
        answered = [r for r in replies if r.path != "abstain"]
        main = answered[0] if answered else replies[0]
        return Response(
            answer=answer,
            intent=next((r.intent for r in replies if r.intent is not Intent.UNKNOWN), Intent.UNKNOWN),
            sources=sources,
            degraded=any(r.degraded for r in replies),
            escalate=any(r.escalate for r in replies),
            path=main.path,
        )

    def _fee(self, text: str) -> Response:
        s = self.settings
        try:
            credits, retake = parse_credits(text)
            total = tuition(credits, retake, s.credit_rate_vnd, s.retake_multiplier, s.max_credits)
        except InvalidRequest as exc:
            return Response(answer=str(exc), intent=Intent.FEE)
        answer = f"Your tuition is {total:,} VND."
        if "breakdown" in text.lower().split():
            regular = credits * s.credit_rate_vnd
            # Derive the retake portion from the validated total: same rounding as tuition().
            answer += f" Regular: {regular:,} VND; retake: {total - regular:,} VND."
        return Response(answer=answer, intent=Intent.FEE)

    def _rule(self, text: str) -> Response:
        if self.rag is not None:  # Lab 6: guard first, then retrieval + LLM with abstain
            if is_private_request(text):
                return Response(answer=PRIVATE_REPLY, intent=Intent.UNKNOWN, path="abstain", escalate=False)
            resp = self.rag.answer(text)
            if resp.path in ("llm", "retrieval"):
                resp.answer = _with_deadline_text(resp.answer, text, self._cited_text(resp))
                resp.answer = _with_credit_gap(resp.answer, text, self._cited_text(resp))
            return resp
        rule = self.handbook.search(text)
        if rule is None:
            return Response(answer=UNKNOWN_ANSWER, intent=Intent.UNKNOWN)
        sources = [Source(id=rule.id, title=rule.title)]
        try:
            answer = self.responder.explain(text, rule)
        except ProviderError:
            log.warning("provider failed; using template fallback")
            answer = _with_deadline(self.fallback.explain(text, rule), text, rule)
            return Response(answer=answer, intent=Intent.RULE, sources=sources, degraded=True)
        return Response(answer=_with_deadline(answer, text, rule), intent=Intent.RULE, sources=sources)

    def _cited_text(self, resp: Response) -> str:
        """Official text of the cited sources. The deadline is read from here, never from the model's wording,
        because a model may paraphrase 'within 3 working days' and the exact duration would be lost."""
        return " ".join(self.source_texts.get(s.id, "") for s in resp.sources)


def _with_deadline(answer: str, text: str, rule: Rule) -> str:
    """If the rule sets 'within N working days' and the question gives a date, add the exact deadline."""
    return _with_deadline_text(answer, text, rule.text)


def _with_deadline_text(answer: str, text: str, rule_text: str) -> str:
    days = working_days_limit(rule_text)
    start = parse_date(text)
    if days is None or start is None:
        return answer
    try:
        deadline = add_working_days(start, days)
    except InvalidRequest:  # Lab 8 H1: exam on 9999-12-30 used to crash /v1/chat with 500
        return answer
    return f"{answer} Deadline: {deadline:%A %Y-%m-%d} ({days} working days after {start:%Y-%m-%d})."


def _with_credit_gap(answer: str, text: str, rule_text: str) -> str:
    """Lab 8: if the question gives the student's credits and the cited rule requires 'at least N accumulated
    credits', say how many are missing. Both numbers come from the question and the official text, not the model."""
    need = re.search(r"at least (\d+) accumulated credits", rule_text)
    have = re.search(r"\b(\d{1,3}) (?:accumulated )?credits\b", text.lower())
    if need is None or have is None:
        return answer
    missing = int(need.group(1)) - int(have.group(1))
    if missing <= 0:
        return answer
    return f"{answer} With {have.group(1)} credits you are {missing} credits short of {need.group(1)}."


def build_service(settings: Settings) -> AssistantService:
    """Wire every module together. Raises ConfigError / DataError at startup."""
    if settings.llm_provider not in LLM_PROVIDERS:
        raise ConfigError(f"LLM_PROVIDER={settings.llm_provider!r} is not supported.")
    responder_cls = RESPONDERS.get(settings.llm_provider, TemplateResponder)
    offices = OfficeDirectory.from_csv(settings.data_dir / "offices.csv")
    handbook = Handbook.from_json(settings.data_dir / "handbook.json")
    if not settings.kb_dir.exists():  # no knowledge base folder -> keep the Lab 5 handbook path
        return AssistantService(settings, offices, handbook, responder_cls())
    chunks = load_folder(settings.kb_dir)
    texts = {c.id: c.text for c in chunks}
    return AssistantService(
        settings, offices, handbook, responder_cls(), _build_rag(settings, chunks), source_texts=texts
    )


def _build_rag(settings: Settings, chunks: list[Chunk]) -> RagAnswerer:
    """Lab 6: index the knowledge-base chunks and pick the LLM."""
    s = settings
    index = make_index(s.retrieval_kind, chunks)
    llm = (
        None
        if s.llm_provider == "template"
        else make_llm(s.llm_provider, s.llm_model, s.llm_base_url, s.llm_api_key, s.llm_timeout_s)
    )

    def tool_runner(raw: str) -> str | None:
        return run_tool_call(raw, s.credit_rate_vnd, s.retake_multiplier, s.max_credits)

    return RagAnswerer(index, llm, s.retrieval_min_score, prompt_version=s.prompt_version, tool_runner=tool_runner)
