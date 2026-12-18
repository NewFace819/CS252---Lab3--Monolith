# Lab 9 Part B — hello API in a container (Hải)

Dockerfile: `lab09/practice/hello-docker/hai/Dockerfile` (D1–D4). Docker Desktop 4.103.0, engine 29.10.2, Windows 11.

## D1–D4: build and run

```
$ cd lab09/practice/hello-docker/hai
$ docker build -t hello-api:1.0 .
#5 [1/5] FROM docker.io/library/python:3.12-slim@sha256:5b5fe805...   DONE 16.6s
#6 [2/5] WORKDIR /app                                                  DONE 0.2s
#7 [3/5] COPY requirements.txt .                                       DONE 0.1s
#8 [4/5] RUN pip install --no-cache-dir -r requirements.txt            DONE 7.9s
#9 [5/5] COPY hello_api.py .                                           DONE 0.1s
naming to docker.io/library/hello-api:1.0 done

$ docker run -d --rm --name hello-hai -p 8000:8000 hello-api:1.0
$ curl http://localhost:8000/hello/Lan
{"message":"Hello, Lan!"}
$ docker logs hello-hai
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     172.17.0.1:54740 - "GET /hello/Lan HTTP/1.1" 200 OK
```

![GET /hello/Lan from the container](img/hello-8000-hai.png)

![Swagger docs served by the container](img/hello-docs-hai.png)

## B.3 mini-exercises

**1) A second container on another port.**

```
$ docker run -d --rm --name hello-hai-8001 -p 8001:8000 hello-api:1.0
$ docker ps
NAMES            IMAGE           PORTS                        STATUS
hello-hai-8001   hello-api:1.0   0.0.0.0:8001->8000/tcp       Up 2 seconds
hello-hai        hello-api:1.0   0.0.0.0:8000->8000/tcp       Up 3 seconds
$ curl http://localhost:8001/hello/Lan
{"message":"Hello, Lan!"}
```

Both work at once: one image, two independent containers. Inside, both listen on 8000; only the host port differs.

**2) Change the greeting, rebuild as 1.1.** `/hello/{name}` now answers `Xin chào, {name}!`.

```
$ docker build -t hello-api:1.1 .
#6 [2/5] WORKDIR /app                                                  CACHED
#7 [3/5] COPY requirements.txt .                                       CACHED
#8 [4/5] RUN pip install --no-cache-dir -r requirements.txt            CACHED
#9 [5/5] COPY hello_api.py .                                           (runs again)
$ docker run -d --rm -p 8000:8000 hello-api:1.1
$ curl http://localhost:8000/hello/Lan
{"message":"Xin chào, Lan!"}
```

Only the last layer was rebuilt; `hello-api:1.0` still exists and still says "Hello", so going back is just running
the old tag.

**3) Rebuild without changing anything.** Every step says `CACHED` (`[2/5]` to `[5/5]`): no input changed, so Docker
reuses all layers and the build takes about a second.

**4) Add a comment to `requirements.txt` and rebuild.**

```
#6 [2/5] WORKDIR /app                                                  CACHED
#7 [3/5] COPY requirements.txt .                                       DONE 0.1s
#8 [4/5] RUN pip install --no-cache-dir -r requirements.txt            DONE 8.3s
#9 [5/5] COPY hello_api.py .                                           DONE 0.1s
```

`COPY requirements.txt` and every step after it run again, including the slow `pip install` (8.3 s), even though only a
comment changed: Docker compares the file's content, not its meaning, and once one layer changes all later layers must
be rebuilt. That is why the Dockerfile copies `requirements.txt` and installs packages **before** copying the code:
code changes often and then only the last, fast layer reruns (exercise 2). The comment was removed again after the test.
