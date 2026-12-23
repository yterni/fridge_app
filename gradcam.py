from pathlib import Path

import cv2
import numpy as np
import torch
from PIL import Image

from classify import PREPROCESS, load_model
from detect import detect

DEMO_DIR = Path("demo")
OUTPUT_DIR = Path("gradcam_output")
PHOTOS = ["banana_fresh.jpg", "banana_semi_fresh.jpg", "banana_rotten.jpg", "test_pepper.jpg"]


def compute_gradcam(crop):
    """輸入 YOLO 裁切的小圖（BGR），回傳 模型看到的圖、熱圖、類別、機率"""
    model, classes = load_model()

    # 1. 前處理，和 classify.py 完全一樣
    image = Image.fromarray(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB))
    x = PREPROCESS(image).unsqueeze(0)

    # 2. 前向傳播，留下最後一層卷積的特徵圖 A
    features = model.features(x)
    features.retain_grad()
    pooled = model.avgpool(features).flatten(1)
    scores = model.classifier(pooled)

    # 3. 對預測類別的分數做反向傳播，得到梯度
    index = scores.argmax(dim=1).item()
    model.zero_grad()
    scores[0, index].backward()

    # 4. 梯度取平均當權重，加權相加後只留正的部分
    weights = features.grad.mean(dim=(2, 3), keepdim=True)
    cam = torch.relu((weights * features).sum(dim=1))[0]
    cam = (cam / (cam.max() + 1e-8)).detach().numpy()

    # 5. 還原模型實際看到的 224×224 圖
    mean = np.array([0.485, 0.456, 0.406])
    std = np.array([0.229, 0.224, 0.225])
    rgb = x[0].permute(1, 2, 0).numpy() * std + mean
    seen = cv2.cvtColor((rgb.clip(0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR)

    prob = torch.softmax(scores, dim=1)[0, index].item()
    return seen, cam, classes[index], prob


def draw(seen, cam):
    """左邊原圖，右邊疊上熱圖"""
    cam = cv2.resize(cam, (seen.shape[1], seen.shape[0]))
    heatmap = cv2.applyColorMap((cam * 255).astype(np.uint8), cv2.COLORMAP_JET)
    overlay = cv2.addWeighted(seen, 0.55, heatmap, 0.45, 0)
    both = np.hstack([seen, overlay])
    return cv2.resize(both, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(exist_ok=True)
    for name in PHOTOS:
        results = detect(str(DEMO_DIR / name))
        if not results:
            print(name, "沒偵測到食材")
        for i, r in enumerate(results, start=1):
            seen, cam, freshness, prob = compute_gradcam(r["crop"])
            path = OUTPUT_DIR / f"{Path(name).stem}_{i}_{freshness}.jpg"
            cv2.imwrite(str(path), draw(seen, cam))
            print(f"{name}：{r['label']} → {freshness} {prob:.2f}，存到 {path}")