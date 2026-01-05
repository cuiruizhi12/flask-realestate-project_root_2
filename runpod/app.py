# ============================================================
# File: runpod/app.py
# Description:
# - LoRA adapter 기반 LLaMA3 추론 Flask 서버
# ============================================================

from flask import Flask, request, jsonify
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

app = Flask(__name__)

# ------------------------------------------------------------
# 모델 정보 (⚠ 반드시 본인 HF repo로 수정)
# ------------------------------------------------------------
BASE_MODEL = "meta-llama/Meta-Llama-3-8B"
ADAPTER_REPO = "본인아이디/llama3-8b-lora-realestate"

# ------------------------------------------------------------
# 모델 로딩 (컨테이너 시작 시 1회)
# ------------------------------------------------------------
tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, use_fast=False)
tokenizer.pad_token = tokenizer.eos_token

base_model = AutoModelForCausalLM.from_pretrained(
    BASE_MODEL,
    load_in_4bit=True,          # 현재는 유지 (경고만 뜸)
    device_map="auto",
    torch_dtype=torch.float16
)

model = PeftModel.from_pretrained(base_model, ADAPTER_REPO)
model.eval()

# ------------------------------------------------------------
# API
# ------------------------------------------------------------
@app.route("/api/generate", methods=["POST"])
def generate():
    data = request.get_json()
    instruction = data.get("instruction", "")

    prompt = f"""### Instruction:
{instruction}

### Response:
"""

    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=256,
            temperature=0.7,
            do_sample=True
        )

    result = tokenizer.decode(outputs[0], skip_special_tokens=True)
    return jsonify({"result": result})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
