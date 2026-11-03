# Medical AI Agent

**A team of specialist LLM agents that reads a medical report and drafts a multidisciplinary assessment.**

A cardiologist, a psychologist, and a pulmonologist agent each review the same report in parallel. A "multidisciplinary team" agent then combines their findings into the three most likely explanations, each with its reasoning and a suggested next step. A small web app lets you paste or upload a report and read every specialist's notes next to the final summary.

> **For research and education only. This is not a diagnostic tool and must not be used for clinical decisions.**

## How it works

```
                 ┌─► Cardiologist agent ──┐
medical report ──┼─► Psychologist agent ──┼─► Multidisciplinary team agent ─► top-3 assessment
                 └─► Pulmonologist agent ─┘
                    (run concurrently)
```

- **Specialist agents** (`Utils/Agents.py`). Each has its own role prompt: what to look for and what kind of follow-up to recommend.
- **Pipeline** (`Utils/pipeline.py`). `run_analysis(report)` runs the specialists concurrently with a thread pool, checks that every agent responded, then calls the team agent and writes `Results/final_diagnosis.txt`.
- **Web app** (`webapp.py`, `web/`). A FastAPI server with a `/api/analyze` endpoint that accepts pasted text or an uploaded file, plus a static frontend that shows each agent's notes and the combined result. Missing API keys and failed agent calls return clear error messages.

## Additions in this version

This project builds on the open-source *AI-Agents-for-Medical-Diagnostics* project (MIT). This version adds:

- A **FastAPI web interface** for pasting or uploading a report and reviewing the results.
- A **reusable `run_analysis` pipeline** that both the CLI and the web app use.
- **Input validation and error handling** for empty reports, missing credentials, and agent failures.

## Running it

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
echo "OPENAI_API_KEY=your_key_here" > apikey.env
```

**Web app**
```bash
python -m uvicorn webapp:app --reload     # open http://localhost:8000
```

**Command line** (runs on a sample report in `Medical Reports/`)
```bash
python main.py
```

## Repository layout

```
Medical Reports/   synthetic sample reports
Utils/             agent definitions and the analysis pipeline
web/               frontend (index.html + static assets)
webapp.py          FastAPI server
main.py            command-line entry point
```

## Ideas for next steps

- More specialists (neurology, endocrinology) and agents that ask each other follow-up questions.
- Structured JSON output with schema validation.
- An evaluation set of synthetic cases with known answers, so prompt changes can be measured.

## Credits and license

Based on *AI-Agents-for-Medical-Diagnostics* by its original authors. Licensed under the MIT License; see [LICENSE](LICENSE). All sample reports are synthetic.
