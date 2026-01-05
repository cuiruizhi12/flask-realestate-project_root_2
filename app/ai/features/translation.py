# ============================================================
# File: app/generative_ai/translation.py
# Description:
# - 다국어 번역 (MBart)
# - 한국어 ↔ 영어 / 한국어 ↔ 중국어 지원
# ============================================================

from transformers import pipeline

# MBart 다국어 번역 모델
translator = pipeline(
    "translation",
    model="facebook/mbart-large-50-many-to-many-mmt"
)

LANG_CODE_MAP = {
    "ko": "ko_KR",
    "en": "en_XX",
    "zh": "zh_CN"
}

def translate_text(text: str, source_lang: str, target_lang: str) -> str:
    # 1️⃣ 입력값 검사
    if not text or not text.strip():
        return "⚠️ 번역할 문장을 입력해 주세요."

    if source_lang not in LANG_CODE_MAP or target_lang not in LANG_CODE_MAP:
        return "⚠️ 지원하지 않는 언어입니다."

    # 2️⃣ 한국어 기준 번역만 허용
    if source_lang != "ko" and target_lang != "ko":
        return "⚠️ 한국어를 기준으로만 번역할 수 있습니다."

    # 3️⃣ 언어 코드 설정
    src_code = LANG_CODE_MAP[source_lang]
    tgt_code = LANG_CODE_MAP[target_lang]

    # 4️⃣ 번역 실행
    result = translator(
        text,
        src_lang=src_code,
        tgt_lang=tgt_code
    )

    return result[0]["translation_text"]
