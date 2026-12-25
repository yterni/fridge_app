from pathlib import Path

import cv2
import numpy as np
import torch
from PIL import Image

from classify import PREPROCESS, load_model
from detect import detect

BASE_DIR = Path(__file__).resolve().parent
PHOTO_DIR = BASE_DIR / "demo" / "for_demo"
OUTPUT_DIR = BASE_DIR / "gradcam_output"
PHOTOS = ["banana_fresh.jpg", "banana_semi_fresh.jpg", "banana_rotten.jpg", "test_pepper.jpg"]

CONF = 0.35          # 比網站的 0.5 低，才能框到 banana_rotten 中間的爛香蕉
IMAGE_HEIGHT = 900   # 輸出圖片的高度
BOX_COLOR = (200, 0, 200)   # 框的顏色（BGR，紫色）


def compute_gradcam(crop):
    """輸入 YOLO 裁切的小圖（BGR），回傳 和小圖一樣大的熱圖（0~1）、類別、機率"""
    model, classes = load_model()

    # 1. 前處理，和 classify.py 完全一樣
    image = Image.fromarray(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB))
    x = PREPROCESS(image).unsqueeze(0)

    # 2. 前向傳播，留下最後一層卷積的特徵圖
    features = model.features(x)
    features.retain_grad()
    scores = model.classifier(model.avgpool(features).flatten(1))

    # 3. 對預測類別的分數做反向傳播，得到梯度
    index = scores.argmax(dim=1).item()
    model.zero_grad()
    scores[0, index].backward()

    # 4. 梯度取平均當權重，加權相加後只留正的部分
    weights = features.grad.mean(dim=(2, 3), keepdim=True)
    cam = torch.relu((weights * features).sum(dim=1))[0]
    cam = (cam / (cam.max() + 1e-8)).detach().numpy()

    # 5. 放回小圖的位置：前處理先縮成 256 再取中間 224，所以四邊各有 16/256 模型沒看到
    h, w = crop.shape[:2]
    top, left = round(h * 16 / 256), round(w * 16 / 256)
    full = np.zeros((h, w), dtype=np.float32)
    full[top:h - top, left:w - left] = cv2.resize(cam, (w - 2 * left, h - 2 * top))

    prob = torch.softmax(scores, dim=1)[0, index].item()
    return full, classes[index], prob


def add_heatmap(photo, heat):
    """熱度越高顏色越明顯，熱度低的地方保留原圖"""
    color = cv2.applyColorMap((heat * 255).astype(np.uint8), cv2.COLORMAP_JET)
    alpha = (0.65 * heat)[..., None]
    return (photo * (1 - alpha) + color * alpha).astype(np.uint8)


def draw_box(image, box, text):
    """畫出 YOLO 的框和判斷結果"""
    x1, y1, x2, y2 = box
    (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
    tx = max(0, min(x1, image.shape[1] - tw - 10))
    ty = max(0, y1 - th - 12)
    cv2.rectangle(image, (x1, y1), (x2, y2), BOX_COLOR, 3)
    cv2.rectangle(image, (tx, ty), (tx + tw + 10, ty + th + 12), BOX_COLOR, -1)
    cv2.putText(image, text, (tx + 5, ty + th + 5), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)


def analyze(path):
    """分析一張照片，回傳 左邊原圖、右邊熱圖 的完整圖片"""
    photo = cv2.imread(str(path))
    heat = np.zeros(photo.shape[:2], dtype=np.float32)
    boxes = []

    for r in detect(str(path), conf_threshold=CONF):
        x1, y1, x2, y2 = r["bbox"]
        cam, freshness, prob = compute_gradcam(r["crop"])
        heat[y1:y2, x1:x2] = np.maximum(heat[y1:y2, x1:x2], cam)   # 框重疊時取較大的
        boxes.append((r["bbox"], f"{freshness} {prob:.2f}"))
        print(f"{path.name}：{r['label']} {r['confidence']:.2f} → {freshness} {prob:.2f}")

    if not boxes:
        print(f"{path.name}：沒偵測到食材")

    # 縮放到同樣高度再畫框，字的大小才會一致
    scale = IMAGE_HEIGHT / photo.shape[0]
    size = (round(photo.shape[1] * scale), IMAGE_HEIGHT)
    photo = cv2.resize(photo, size)
    result = add_heatmap(photo, cv2.resize(heat, size))
    for box, text in boxes:
        draw_box(result, [round(v * scale) for v in box], text)
    return np.hstack([photo, result])


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(exist_ok=True)
    for name in PHOTOS:
        path = PHOTO_DIR / name
        if not path.exists():
            print(f"{name}：找不到照片，請放到 {PHOTO_DIR}")
            continue
        cv2.imwrite(str(OUTPUT_DIR / f"{path.stem}_gradcam.jpg"), analyze(path))