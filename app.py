import os
import uuid
import cv2
from PIL import Image
from flask import Flask, render_template, jsonify, request
from detect import detect
from labels_zh import to_zh
from recipe_setup import load_recommender
from fake_models import classify  # 暫時用假資料

app = Flask(__name__) # 讓Flask知道app.py在哪個資料夾裡
# 和這行一樣，只是沒寫就用預設 app = Flask(__name__, template_folder="templates", static_folder="static")

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
MATCH_THRESHOLD = 0.5
recommender = load_recommender()

# 不判斷新鮮度的食材（名稱要和 YOLO 類別完全一致）
NON_PRODUCE = {
    # 肉類、海鮮
    "Bacon", "Beef", "Buff Meat", "Chicken", "Chicken Gizzards", "Crab Meat",
    "Fish", "Ham", "Minced Meat", "Mutton", "Pork", "Sausage",
    # 蛋、奶、豆製品
    "Butter", "Cheese", "Egg", "Milk", "Paneer", "Tofu", "Nutrela -Soya Chunks-",
    # 穀物、麵類
    "Beaten Rice -Chiura-", "Rice -Chamal-", "Bread", "Chowmein Noodles",
    "Cornflakec", "Thukpa Noodles", "Wheat", "noodle",
    # 乾豆、堅果
    "Black Lentils", "Black beans", "Chickpeas", "Green Lentils",
    "Rahar ko Daal", "Red Beans", "Red Lentils", "Soyabean -Bhatmas-",
    "Yellow Lentils", "Masyaura", "Wallnut",
    # 調味料、其他
    "Chili Powder", "Cinnamon", "Ketchup", "Olive Oil", "Salt",
    "Soy Sauce", "Sugar", "mayonnaise", "Ice",
    # 加工蔬菜
    "Gundruk", "kimchi", "seaweed"
}

# 組員的格式改成前端的格式
FRESHNESS_MAP = {"Fresh": "fresh", "Semi-Fresh": "semi_fresh", "Rotten": "rotten"}

# 新鮮度的推薦權重
WEIGHT_MAP = {"fresh": 1, "semi_fresh": 2, "rotten": 0}


def get_freshness(label, crop):
    # 回傳 fresh / semi_fresh / rotten，非蔬果回傳 None
    if label in NON_PRODUCE:
        return None
    rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
    image = Image.fromarray(rgb)
    return FRESHNESS_MAP[classify(image)]


@app.route("/")
def home():
    return render_template("index.html") # 不用寫/templates，Flask會自己加templates/


@app.route("/api/analyze", methods=["POST"]) # 前端送照片
def analyze():
    # 1. 接收前端資料
    photos = request.files.getlist("photos") # 照片的名字
    cuisine = request.form.get("type") # 料理偏好
    print("收到", len(photos), "張，偏好：", cuisine)

    if len(photos) == 0:
        return jsonify({"error": "沒有收到照片"}), 400

    items = []      # 給前端顯示的食材
    weights = {}    # 給 recommend 的食材：{名稱: 權重}

    for photo in photos:
        # 存檔
        filename = uuid.uuid4().hex + ".jpg"
        path = os.path.join(UPLOAD_DIR, filename)
        photo.save(path)
        try:
            results = detect(path)
        finally:
            os.remove(path)

        print(photo.filename, "-> 偵測到", len(results), "個")

        # 偵測，判斷新鮮度
        for r in results:
            label = r["label"]
            freshness = get_freshness(label, r["crop"])
            print(label, round(r["confidence"], 2), freshness)
            items.append({"name": to_zh(label), "freshness": freshness})

            # 新鮮度決定權重
            if freshness == "rotten":
                continue
            weight = 1 if freshness is None else WEIGHT_MAP[freshness]
            weights[label] = max(weight, weights.get(label, 0))

    # 推薦食譜
    ingredients = []
    for label, weight in weights.items():
        ingredients.append({"label": label, "weight": weight})
    recipes = recommender.recommend(ingredients, threshold=MATCH_THRESHOLD)
        # 食譜裡的食材名稱也換成中文
    for recipe_list in recipes.values():
        for recipe in recipe_list:
            recipe["have"] = [to_zh(name) for name in recipe["have"]]
            recipe["missing"] = [to_zh(name) for name in recipe["missing"]]

    # 6. 回傳給前端
    return jsonify({"items": items, "recipes": recipes})


if __name__ == "__main__":
    app.run(port=5001, debug=True)
    # app.run(host="0.0.0.0", port=5001, debug=True)