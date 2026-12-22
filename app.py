import os
import uuid
from flask import Flask, render_template, jsonify, request
from detect import detect

app = Flask(__name__) # 讓Flask知道app.py在哪個資料夾裡
# 和這行一樣，只是沒寫就用預設 app = Flask(__name__, template_folder="templates", static_folder="static")

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

FAKE_RESULT = {
    "items": [
        {"name": "tomato", "freshness": "semi_fresh"},
        {"name": "milk", "freshness": None},
    ],
    "recipes": {
        "chinese": [
            {"name": "番茄炒蛋", "score": 3, "match": 0.67,
             "have": ["tomato", "egg"], "missing": ["scallion"]}
        ],
        "western": [],
    },
}

@app.route("/") # 首頁的網址
def home():
    return render_template("index.html") # 不用寫/templates，Flask會自己加templates/

@app.route("/api/analyze", methods=["POST"]) # 前端送照片
def analyze():
    photos = request.files.getlist("photos") # 照片的名字
    cuisine = request.form.get("type") # 料理偏好

    print("收到", len(photos), "張，偏好：", cuisine)

    if len(photos) == 0: # 沒照片
        return jsonify({"error": "沒有收到照片"}), 400

    # 存檔->偵測
    detections = []
    for photo in photos:
        filename = uuid.uuid4().hex + ".jpg"
        path = os.path.join(UPLOAD_DIR, filename)
        photo.save(path)

        results = detect(path)
        for r in results:
            print(r["label"], round(r["confidence"], 2))
            detections.append(r)

    print("總共偵測到", len(detections), "個")

    return jsonify(FAKE_RESULT) # 假資料

if __name__ == "__main__":
    app.run(port=5001, debug=True)
    # app.run(host="0.0.0.0", port=5001, debug=True)