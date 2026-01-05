# ============================================================
# File: app/generative_ai/llm_client.py
# Description:
# - Clean prompt version for RunPod LLaMA
# ============================================================

import requests

RUNPOD_LLM_URL = "https://z5mx0dqbn9ioxf-8000.proxy.runpod.net/generate"


def call_llm(prompt: str) -> str:
    if not prompt or not prompt.strip():
        return "No input provided."

    clean_prompt = f"""
Translate the following text into natural Korean.
Return only the translated sentence.

Text:
{prompt}
""".strip()

    payload = {
        "prompt": clean_prompt,
        "max_length": 80
    }

    try:
        response = requests.post(
            RUNPOD_LLM_URL,
            json=payload,
            timeout=60
        )
        response.raise_for_status()
        return response.json().get("result", "").strip()

    except requests.exceptions.RequestException as e:
        return f"LLM error: {e}"
