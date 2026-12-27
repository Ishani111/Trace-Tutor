# Trace Tutor

A prototype AI tutor that teaches programming through hints and practice instead of handing out answers. It runs on a free local model (Ollama), so no API key is needed.

## Features

- Explanations of binary search and recursion, adjusted to your progress
- Step-by-step binary search visualization
- Python exercises checked against test cases
- Three levels of hints
- Mistake tracking, mastery scores and review dates

## Tech stack

FastAPI, PostgreSQL, Ollama (`qwen2.5:3b`), Judge0, React, Docker.

## Run it

You need Docker, about 8 GB of RAM, 15 GB of free disk space and an internet connection.

```bash
docker compose up -d --build
docker compose exec ollama ollama pull qwen2.5:3b
```

Open http://localhost:8000. Stop it with `docker compose down`.

To sample the tutor's quality:

```bash
docker compose exec api python eval.py
```

## How it works

1. The tutor explains a concept using stored notes, your score and your common mistakes.
2. You get an unsolved exercise near your level.
3. Judge0 runs your code against the tests.
4. If it fails, the model labels the mistake.
5. Your score and next review date are updated.

| File | Purpose |
|---|---|
| `main.py` | API and adaptation logic |
| `llm.py` | Calls to the model |
| `runner.py` | Code execution |
| `db.py` | Database tables |
| `content.py` | Concepts and exercises |
| `static/index.html` | Web interface |
| `eval.py` | Quality checks |

## Limitations

- Two concepts and five exercises, Python only
- No login, so it isn't safe to host publicly
- Each question is answered without conversation history
- The model can be wrong or reveal too much
- Submitted code is sent to the public Judge0 server

## Planned

RAG with pgvector, generated exercises and quizzes, login, more topics.

## Add it to GitHub

Install Git and create an empty repository named `trace-tutor` on GitHub. Then, in the project folder:

```bash
git init
git add .
git commit -m "First version of Trace Tutor"
git branch -M main
git remote add origin https://github.com/Ishani111/trace-tutor.git
git push -u origin main
```

If `origin` already exists, use `git remote set-url origin <url>` instead of `git remote add`.

To upload later changes:

```bash
git add .
git commit -m "Describe your change"
git push
```
