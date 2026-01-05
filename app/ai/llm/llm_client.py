# ============================================================
# File: app/ai/llm/llm_client.py
# Description: 부동산 전문 LLM (Llama-3-8B + LoRA) 클라이언트
# 너의 설정 완벽히 반영 + 안정성 강화
# ============================================================

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
from peft import PeftModel

# ------------------------------------------------------------
# 너의 설정 그대로 유지 (완벽함!)
# ------------------------------------------------------------
BASE_MODEL = "meta-llama/Meta-Llama-3-8B"                      # 너가 선택한 베이스
LORA_MODEL = "cuiruizhi/llama3-8b-lora-realestate"            # 너의 LoRA

# ------------------------------------------------------------
# Lazy loading 전역 변수
# ------------------------------------------------------------
_generator = None
_model_loaded = False

def get_llm_generator():
    global _generator, _model_loaded
    if _model_loaded:
        return _generator

    try:
        print("[부동산 LLM] 모델 로딩 시작... (최초 1회만 실행됩니다)")

        # 토크나이저
        tokenizer = AutoTokenizer.from_pretrained(
            BASE_MODEL,
            use_fast=True,
            token=True  # HF_TOKEN 환경변수 있으면 자동 사용
        )

        # 베이스 모델 로드
        print("[부동산 LLM] 베이스 모델 로딩 중... (시간 좀 걸려요)")
        base_model = AutoModelForCausalLM.from_pretrained(
            BASE_MODEL,
            device_map="auto",
            torch_dtype=torch.float16,
            low_cpu_mem_usage=True,
            token=True
        )

        # LoRA 적용
        print("[부동산 LLM] LoRA 어댑터 적용 중...")
        model = PeftModel.from_pretrained(base_model, LORA_MODEL, token=True)
        model.eval()

        # 파이프라인 생성 (더 깔끔한 출력)
        _generator = pipeline(
            "text-generation",
            model=model,
            tokenizer=tokenizer,
            max_new_tokens=500,
            do_sample=True,
            temperature=0.7,
            top_p=0.9,
            repetition_penalty=1.1,
            return_full_text=False   # 생성된 텍스트만 반환 (중복 제거)
        )

        _model_loaded = True
        print("[부동산 LLM] 모델 로딩 완료! 이제 상담 가능합니다.")

        return _generator

    except Exception as e:
        print(f"[부동산 LLM] 로딩 실패: {e}")
        print("[부동산 LLM] → 인증 문제거나 메모리 부족일 수 있어요.")
        print("[부동산 LLM] 부동산 전문 상담 기능은 현재 비활성화됩니다.")
        _model_loaded = True
        return None


# ------------------------------------------------------------
# 외부 호출 함수 (너의 프롬프트 스타일 유지 + 안정성 강화)
# ------------------------------------------------------------
def call_llm(prompt: str) -> str:
    generator = get_llm_generator()
    if generator is None:
        return "⚠️ 현재 부동산 전문 AI 상담 기능은 점검 중입니다.\n나중에 다시 시도해 주세요."

    try:
        # 너의 기존 프롬프트 형식 유지 (기본 Llama-3도 이거 잘 먹음)
        full_prompt = f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>

너는 한국 부동산 전문 상담사이다. 친절하고 정확하게 답변해.<|eot_id|>

<|start_header_id|>user<|end_header_id|>

{prompt}<|eot_id|>

<|start_header_id|>assistant<|end_header_id|>"""

        outputs = generator(full_prompt)
        response = outputs[0]["generated_text"]

        return response.strip()

    except Exception as e:
        return f"⚠️ 응답 생성 중 오류가 발생했습니다.\n오류: {str(e)}"