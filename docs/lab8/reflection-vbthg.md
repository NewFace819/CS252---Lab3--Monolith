# Lab 8 — H2 (Thông)

Trước đây mình chủ yếu nghĩ về chỉ dẫn trực tiếp trong câu hỏi, còn [OWASP LLM01](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) giúp mình để ý rằng chỉ dẫn cũng có thể nằm trong tài liệu hệ thống truy xuất.
Guard ở đầu vào chỉ kiểm tra câu hỏi, nên với học phí, lớp mình có thể kiểm tra bằng [pytest](https://docs.pytest.org/en/stable/getting-started.html) là hàm tính theo cấu hình và kết quả tool đã được kiểm tra kiểu dữ liệu, giới hạn số tín chỉ.
