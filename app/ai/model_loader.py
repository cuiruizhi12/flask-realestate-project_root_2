# ============================================================
# File: app/ai/model_loader.py
# Description:
# - HuggingFace 모델 Lazy Loading 전용 모듈
# - CPU / GPU / RunPod 공용
# ============================================================

import torch

_model = None

def get_model():
    """
    모델을 최초 1회만 로딩하고 이후에는 재사용
    """
    global _model

    if _model is None:
        from transformers import pipeline

        device = 0 if torch.cuda.is_available() else -1  # GPU 있으면 0, 없으면 CPU

        _model = pipeline(
            "text-classification",
            model="모델명",
            device=device
        )

    return _model
