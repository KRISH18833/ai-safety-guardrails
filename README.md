# AI Safety & Guardrails

Input moderation, prompt-injection detection, and output validation for an LLM chat app.

## Setup

```bash
pip install -r requirements.txt
```

Create a `.env` file with `OPENAI_API_KEY` and `GEMINI_API_KEY`.

## Run

```bash
uvicorn app:app --port 8000
```

## Test

```bash
python run_attacks.py
```

The server must be running.

## Results

See [REPORT.md](REPORT.md).

## Limitations

- The injection detector is keyword-based and misses rephrased attacks.
- The system prompt is the only defense for those.
