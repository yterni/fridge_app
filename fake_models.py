import random

THRESHOLD = 0.5   # 配對率門檻，暫定值

RECIPES = [
    {"name": "番茄炒蛋", "type": "chinese", "ingredients": ["Tomato", "Egg"]},
    {"name": "辣椒炒蛋", "type": "chinese", "ingredients": ["Chili Pepper -Khursani-", "Egg"]},
    {"name": "青椒炒肉絲", "type": "chinese", "ingredients": ["Capsicum", "Pork"]},
    {"name": "起司歐姆蛋", "type": "western", "ingredients": ["Egg", "Milk", "Cheese"]},
    {"name": "番茄起司吐司", "type": "western", "ingredients": ["Tomato", "Cheese", "Bread"]},
]


def classify(image):
    """假的：隨機回傳一種新鮮度"""
    return random.choice(["Fresh", "Semi-Fresh", "Rotten"])


def recommend(ingredients):
    """假的：輸入 [{"label", "weight"}]，回傳中式和西式食譜"""
    weights = {}
    for item in ingredients:
        weights[item["label"]] = item["weight"]

    output = {"chinese": [], "western": []}
    for recipe in RECIPES:
        have = []
        missing = []
        score = 0
        for name in recipe["ingredients"]:
            if name in weights:
                have.append(name)
                score += weights[name]
            else:
                missing.append(name)

        match = len(have) / len(recipe["ingredients"])
        if match >= THRESHOLD:
            output[recipe["type"]].append({
                "name": recipe["name"],
                "score": score,
                "match": round(match, 2),
                "have": have,
                "missing": missing
            })

    for cuisine in output:
        output[cuisine].sort(key=lambda r: r["score"], reverse=True)
    return output