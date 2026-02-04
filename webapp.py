from __future__ import annotations

import os
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from Utils.pipeline import run_analysis


load_dotenv(dotenv_path="apikey.env")

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
WEB_DIR = os.path.join(BASE_DIR, "web")
STATIC_DIR = os.path.join(WEB_DIR, "static")
INDEX_FILE = os.path.join(WEB_DIR, "index.html")

app = FastAPI(title="Medical AI Agent")

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def serve_index():
    return FileResponse(INDEX_FILE)


@app.post("/api/analyze")
async def analyze_report(
    report_text: Optional[str] = Form(None),
    report_file: Optional[UploadFile] = File(None),
):
    if report_file is not None:
        raw = await report_file.read()
        report_text = raw.decode("utf-8", errors="ignore")

    if not report_text or not report_text.strip():
        return JSONResponse(
            {"status": "error", "message": "Please upload a file or paste a report."},
            status_code=400,
        )

    if not os.getenv("OPENAI_API_KEY"):
        return JSONResponse(
            {
                "status": "error",
                "message": "Missing OPENAI_API_KEY. Add it to apikey.env and restart the server.",
            },
            status_code=400,
        )

    try:
        result = run_analysis(report_text)
    except Exception as exc:  # pragma: no cover - surface error to UI
        return JSONResponse(
            {"status": "error", "message": f"Analysis failed: {exc}"},
            status_code=500,
        )

    return JSONResponse(
        {
            "status": "success",
            "final_diagnosis": result["final_diagnosis"],
            "agent_reports": result["agent_reports"],
        }
    )
