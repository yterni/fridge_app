from flask import Flask, jsonify
app = Flask(__name__)

@app.route("/")
def home():
    return "Hello"

@app.route("/data")
def data():
    return jsonify({"name": "milk", "freshness": None}) # 把dict轉成JSON回傳

if __name__ == "__main__":
    app.run(port=5001, debug=True)