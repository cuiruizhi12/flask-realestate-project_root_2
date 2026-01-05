# ============================================================
# File: app/views/generative_ai/llm_client.py
# Description:
# - Hugging Face Base LLM + LoRA Adapter 로드
# - RunPod 없이 로컬/서버에서 사용
# ============================================================

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
from peft import PeftModel

# ------------------------------------------------------------
# 1. 모델 이름 정의
# ------------------------------------------------------------

# 베이스 모델 (Meta 공식)
BASE_MODEL = "meta-llama/Meta-Llama-3-8B-Instruct"

# 내가 파인튜닝한 LoRA 모델 (Hugging Face)
LORA_MODEL = "cuiruizhi/llama3-jeonse-lora"

# ------------------------------------------------------------
# 2. 토크나이저 로드
# ------------------------------------------------------------

tokenizer = AutoTokenizer.from_pretrained(
    BASE_MODEL,
    use_fast=True
)

# ------------------------------------------------------------
# 3. 베이스 모델 로드
# ------------------------------------------------------------

base_model = AutoModelForCausalLM.from_pretrained(
    BASE_MODEL,
    device_map="auto",           # GPU 있으면 GPU, 없으면 CPU
    torch_dtype=torch.float16    # 로컬 GPU 기준 (CPU면 자동 fallback)
)

# ------------------------------------------------------------
# 4. LoRA 어댑터 적용
# ------------------------------------------------------------

model = PeftModel.from_pretrained(
    base_model,
    LORA_MODEL
)

model.eval()  # 추론 모드 고정

# ------------------------------------------------------------
# 5. 텍스트 생성 파이프라인
# ------------------------------------------------------------

generator = pipeline(
    task="text-generation",
    model=model,
    tokenizer=tokenizer,
    max_new_tokens=300,
    do_sample=True,
    temperature=0.7
)

# ------------------------------------------------------------
# 6. 외부에서 호출할 함수
# ------------------------------------------------------------

def generate_answer(prompt: str) -> str:
    """
    사용자 질문을 받아 LLM 응답 반환
    """
    outputs = generator(prompt)
    return outputs[0]["generated_text"]
