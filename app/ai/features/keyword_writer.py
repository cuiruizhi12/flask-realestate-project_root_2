# ============================================================
# File: app/generative_ai/keyword_writer.py
# Description:
# - 사용자가 입력한 키워드를 기반으로
#   자연스러운 한국어 문단을 생성
# ============================================================

from transformers import pipeline
from typing import List

# ------------------------------------------------------------
# 🔹 Text Generation 모델 (lazy loading)
# ------------------------------------------------------------
_generator = None


def get_generator():
    """
    문장 생성 모델을 최초 1회만 로드한다.
    """
    global _generator

    if _generator is None:
        _generator = pipeline(
            task="text-generation",
            model="skt/kogpt2-base-v2"
        )

    return _generator


# ------------------------------------------------------------
# 🔹 키워드 기반 글 생성
# ------------------------------------------------------------
def write_article_from_keywords(keywords: List[str]) -> str:
    """
    키워드 리스트를 받아 하나의 문단 글을 생성한다.
    """

    # 1️⃣ 입력값 검사
    if not keywords:
        return "⚠️ 키워드를 하나 이상 입력해 주세요."

    keyword_text = ", ".join(keywords)

    # 2️⃣ 프롬프트 구성
    prompt = f"""
다음 키워드를 모두 활용하여
자연스럽고 이해하기 쉬운 한국어 문단을 작성하시오.

키워드:
{keyword_text}

글:
""".strip()

    generator = get_generator()

    # 3️⃣ 문장 생성
    result = generator(
        prompt,
        max_length=200,
        do_sample=True,
        temperature=0.8,
        top_p=0.9,
        repetition_penalty=1.2
    )

    # 4️⃣ 생성된 텍스트 반환
    return result[0]["generated_text"].replace(prompt, "").strip()
