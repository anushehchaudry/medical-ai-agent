from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from dotenv import load_dotenv
import os

from Utils.Agents import Cardiologist, Psychologist, Pulmonologist, MultidisciplinaryTeam


# Load API key from apikey.env once at import time.
load_dotenv(dotenv_path="apikey.env")


RESULTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "Results"))
RESULT_FILE = os.path.join(RESULTS_DIR, "final_diagnosis.txt")


def _run_agent(agent_name: str, agent) -> tuple[str, str | None]:
    response = agent.run()
    return agent_name, response


def run_analysis(medical_report: str) -> dict:
    if not medical_report or not medical_report.strip():
        raise ValueError("Medical report is empty.")

    medical_report = medical_report.strip()

    agents = {
        "Cardiologist": Cardiologist(medical_report),
        "Psychologist": Psychologist(medical_report),
        "Pulmonologist": Pulmonologist(medical_report),
    }

    responses: dict[str, str | None] = {}
    with ThreadPoolExecutor() as executor:
        futures = {
            executor.submit(_run_agent, name, agent): name for name, agent in agents.items()
        }
        for future in as_completed(futures):
            agent_name, response = future.result()
            responses[agent_name] = response

    if any(response is None for response in responses.values()):
        raise RuntimeError("One or more agents failed to return a response.")

    team_agent = MultidisciplinaryTeam(
        cardiologist_report=responses["Cardiologist"],
        psychologist_report=responses["Psychologist"],
        pulmonologist_report=responses["Pulmonologist"],
    )

    final_diagnosis = team_agent.run()
    if final_diagnosis is None:
        raise RuntimeError("Multidisciplinary team failed to return a response.")

    final_diagnosis_text = "### Final Diagnosis:\n\n" + final_diagnosis

    os.makedirs(RESULTS_DIR, exist_ok=True)
    with open(RESULT_FILE, "w") as txt_file:
        txt_file.write(final_diagnosis_text)

    return {
        "final_diagnosis": final_diagnosis_text,
        "agent_reports": {
            "Cardiologist": responses["Cardiologist"],
            "Psychologist": responses["Psychologist"],
            "Pulmonologist": responses["Pulmonologist"],
        },
    }
