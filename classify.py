import json
from functools import lru_cache
from pathlib import Path

import torch
from PIL import Image
from torchvision import models, transforms

BASE_DIR = Path(__file__).resolve().parent
WEIGHTS_PATH = BASE_DIR / "FreshFridge_EfficientNetB0.pth"
METADATA_PATH = BASE_DIR / "metadata.json"

# 訓練時的類別名稱 → 組員約定的名稱
TO_TEAM = {"Fresh": "Fresh", "Intermediate": "Semi-Fresh", "Spoiled": "Rotten"}

# 前處理必須和訓練時的 eval_tf 一樣
PREPROCESS = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])


@lru_cache(maxsize=1)
def load_model():
    classes = json.loads(METADATA_PATH.read_text(encoding="utf-8"))["classes"]
    if len(classes) != 3:
        raise ValueError(f"metadata.json 應該有 3 類，現在是 {classes}，可能放到舊檔案了")
    model = models.efficientnet_b0(weights=None, num_classes=3)
    model.load_state_dict(torch.load(WEIGHTS_PATH, map_location="cpu", weights_only=True))
    model.eval()
    return model, classes


@torch.inference_mode()
def classify(image: Image.Image) -> str:
    """輸入 PIL 圖片，回傳 Fresh / Semi-Fresh / Rotten"""
    model, classes = load_model()
    x = PREPROCESS(image.convert("RGB")).unsqueeze(0)
    probs = model(x).softmax(dim=1)[0].tolist()
    print("  新鮮度機率：", {TO_TEAM[c]: round(p, 2) for c, p in zip(classes, probs)})
    return TO_TEAM[classes[probs.index(max(probs))]]
