from flask import Flask, render_template, jsonify, request

app = Flask(__name__) # 讓Flask知道app.py在哪個資料夾裡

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
    return render_template("/index.html") # 不用寫/templates，Flask會自己加templates/

if __name__ == "__main__":
    app.run(port=5001, debug=True)