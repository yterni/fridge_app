import cv2
from ultralytics import YOLO

# 載入訓練好的 YOLOv8 最佳權重檔
model = YOLO('best.pt')

def detect(image_path, conf_threshold=0.5, iou_threshold=0.45):
    """
    輸入：
        image_path (str): 使用者上傳的冰箱照片（或單一食材照片）檔案路徑
        conf_threshold (float): 信心度門檻，預設 0.5（過濾背景誤判）
        iou_threshold (float): NMS 重疊門檻，預設 0.45（避免重複框選）
    輸出：
        detected_items (list of dict): 偵測到的食材清單，每筆包含：
            - label (str): 食材英文類別名稱（對應 FOOD-INGREDIENTS 120 類）
            - confidence (float): 信心度分數（0~1）
            - bbox (list of int): 邊界框座標 [x1, y1, x2, y2]
            - crop (numpy.ndarray): 依邊界框裁切出的 BGR 格式單張食材小圖
    """
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"無法讀取圖片，請確認路徑是否正確：{image_path}")

    # 執行推論
    results = model.predict(
        source=img,
        conf=conf_threshold,
        iou=iou_threshold,
        verbose=False
    )

    detected_items = []
    h, w, _ = img.shape

    for r in results:
        for box in r.boxes:
            # 取得邊界框座標並確保不超出圖片邊界
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            x1, y1 = max(0, x1), max(0, y1)
            x2, y2 = min(w, x2), min(h, y2)

            # 避免極端異常的空框
            if x2 <= x1 or y2 <= y1:
                continue

            cls_id = int(box.cls[0])
            class_name = model.names[cls_id]
            confidence = float(box.conf[0])

            # 裁切單張食材小圖（BGR 格式）
            cropped_img = img[y1:y2, x1:x2]

            detected_items.append({
                "label": class_name,
                "confidence": round(confidence, 3),
                "bbox": [x1, y1, x2, y2],
                "crop": cropped_img
            })

    return detected_items


# ==========================================
# 本機單獨測試範例（確認環境與路徑是否正常）
# ==========================================
if __name__ == "__main__":
    test_img = "test_fridge.jpg"  # 請替換為實際測試照片路徑
    items = detect(test_img)
    print(f"共偵測到 {len(items)} 個食材：")
    for idx, item in enumerate(items):
        print(f"  [{idx+1}] 類別: {item['label']} | 信心度: {item['confidence']} | 座標: {item['bbox']} | 裁切尺寸: {item['crop'].shape}")