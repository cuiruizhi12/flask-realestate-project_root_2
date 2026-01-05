# app/utils/llm_loader.py (부동산 상담 전용)
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
from peft import PeftModel
import os

_generator = None


def get_realestate_llm():
    global _generator
    if _generator is None:
        print("🔥 부동산 전문 LLM 로딩 시작... (첫 요청 30~90초)")

        BASE_MODEL = "meta-llama/Meta-Llama-3-8B-Instruct"
        LORA_REPO = os.getenv("LLAMA_LORA_REPO", "cuiruizhi/llama3-jeonse-lora")

        tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)

        model = AutoModelForCausalLM.from_pretrained(
            BASE_MODEL,
            torch_dtype=torch.float16,
            load_in_4bit=True,
            device_map="auto"
        )

        model = PeftModel.from_pretrained(model, LORA_REPO)
        model.eval()

        _generator = pipeline(
            "text-generation",
            model=model,
            tokenizer=tokenizer,
            max_new_tokens=300,
            temperature=0.7,
            do_sample=True
        )

        print("✅ 부동산 전문 LLM 로딩 완료!")

    return _generator


def ask_realestate_expert(question: str) -> str:
    generator = get_realestate_llm()
    prompt = f"""너는 대한민국 부동산 전문 상담사야. 친절하고 정확하게 답변해줘.
    전세, 월세, 보증금, 실거래가 등 용어는 정확히 사용하고, 최신 시장 상황 반영.

    사용자 질문: {question}

    답변:"""
    outputs = generator(prompt)
    return outputs[0]["generated_text"]