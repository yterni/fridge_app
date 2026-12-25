# FreshFridge 冰箱食材辨識與食譜推薦

上傳冰箱照片，辨識食材與新鮮度，並推薦中式或西式食譜。

## 流程

照片 → YOLOv8 偵測食材 → EfficientNet-B0 判斷新鮮度 → 食譜推薦

## 執行方式

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

開啟 http://127.0.0.1:5001

## Grad-CAM

左邊是原圖，右邊是熱力圖，越紅代表對判斷越重要。框內才是模型看到的範圍。

快爛香蕉：紅色集中在果身褐斑

![快爛香蕉](gradcam_output/banana_semi_fresh_gradcam.jpg)

爛掉香蕉：部分紅色落在標籤與黑色背景，是模型的限制

![爛掉香蕉](gradcam_output/banana_rotten_gradcam.jpg)

中間的框信心度為 0.38，低於網站的 0.5 門檻，網站上不會出現。

## 新鮮度模型訓練

- 程式：[train_freshness.ipynb](training/freshness/train_freshness.ipynb)（在 Google Colab 執行）
- 模型：EfficientNet-B0，分成新鮮、快爛、爛掉三類
- 資料集：AgriFreshNET（Mendeley Data，42m5tb7yv9）、FruQ-DB（Zenodo，7224690）
- 測試結果：941 張，準確率 0.811，Macro F1 0.798

## 圖片來源

| 照片 | 來源 |
|---|---|
| banana_fresh | [life.tw](<https://life.tw/article/香蕉不是越黃越好-農糧署揭7色級挑選法-這2階段最香甜-3126524>) |
| banana_semi_fresh | [Facebook 貼文](<https://www.facebook.com/photo/?fbid=1228330401985066&set=a.240850550733061>) |
| banana_rotten（經旋轉、裁切） | [Facebook 社團貼文](<https://www.facebook.com/groups/2457165584551249/posts/4212988022302321/>) |
| test_pepper | [7-11-seafood.com.tw](<https://www.7-11-seafood.com.tw/img/Product/old/10781779_s.jpg>) |