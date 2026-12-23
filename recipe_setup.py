import json
from pathlib import Path
from recommend import get_recommender

BASE_DIR = Path(__file__).resolve().parent

# 重複的中式食譜，載入時跳過
SKIP_IDS = {"zh_0047", "zh_0072", "zh_0092", "zh_0107", "zh_0174", "zh_0176"}

# 食譜的中文食材 → YOLO 類別（沒列到的代表 YOLO 認不出來，保留中文）
ZH_TO_YOLO = {
    "番茄": "Tomato", "雞蛋": "Egg", "蔥": "Onion Leaves", "青蔥": "Onion Leaves",
    "蒜頭": "Garlic", "洋蔥": "Onion", "薑": "Ginger", "薑絲": "Ginger",
    "辣椒": "Chili Pepper -Khursani-", "青椒": "Capsicum", "甜椒": "Capsicum", "茄子": "Brinjal",
    "高麗菜": "Cabbage", "紅蘿蔔": "Carrot", "白蘿蔔": "Radish",
    "馬鈴薯": "Potato", "小黃瓜": "Cucumber", "苦瓜": "Bitter Gourd",
    "絲瓜": "Sponge Gourd -Ghiraula-", "南瓜": "Pumpkin -Farsi-",
    "花椰菜": "Broccoli", "青花菜": "Broccoli", "玉米": "Corn",
    "菠菜": "Palak -Indian Spinach-", "油菜": "Tori ko Saag",
    "蘆筍": "Asparagus -Kurilo-", "香菇": "Mushroom", "蘑菇": "Mushroom",
    "香蕉": "Banana", "檸檬": "Lemon -Nimbu-", "酪梨": "Avocado",
    "牛肉": "Beef", "豬肉": "Pork", "豬肉絲": "Pork", "五花肉": "Pork",
    "豬肋排": "Pork", "排骨": "Pork", "豬絞肉": "Minced Meat",
    "雞肉": "Chicken", "雞胸肉": "Chicken", "雞腿排": "Chicken",
    "培根": "Bacon", "火腿": "Ham",
    "魚": "Fish", "鮭魚": "Fish", "鮪魚": "Fish", "鱸魚": "Fish", "虱目魚": "Fish",
    "虱目魚肚": "Fish",
    "豆腐": "Tofu", "牛奶": "Milk", "奶油": "Butter", "起司": "Cheese",
    "白飯": "Rice -Chamal-", "白米": "Rice -Chamal-", "麵條": "noodle",
    "吐司": "Bread", "泡菜": "kimchi", "海帶芽": "seaweed", "紫菜": "seaweed",
    "美乃滋": "mayonnaise", "橄欖油": "Olive Oil",
    "米飯": "Rice -Chamal-", "蘋果": "Apple", "柳橙": "Orange",
    "白花椰菜": "Cauliflower", "雞翅": "Chicken", "香腸": "Sausage",
    "核桃": "Wallnut", "辣椒粉": "Chili Powder", "肉桂粉": "Cinnamon",
}

# 相近的 YOLO 類別視為同一種（左邊要小寫）
SAME_AS = {
    "akabare khursani": "Chili Pepper -Khursani-",
    "green brinjal": "Brinjal",
    "palungo -nepali spinach-": "Palak -Indian Spinach-",
    "chowmein noodles": "noodle",
    "thukpa noodles": "noodle",
}


def load_recipes(filename):
    """讀食譜檔，把中文食材換成 YOLO 名稱"""
    data = json.loads((BASE_DIR / filename).read_text(encoding="utf-8"))
    recipes = []
    for r in data:
        if r["id"] in SKIP_IDS:
            continue
        ingredients = [ZH_TO_YOLO.get(name, name) for name in r["ingredients_zh"]]
        recipes.append({"id": r["id"], "name": r["title_zh"], "ingredients": ingredients})
    return recipes


def load_recommender():
    recommender = get_recommender()
    recommender.recipes_by_cat["chinese"] = load_recipes("chinese_recipes_v3.json")
    recommender.recipes_by_cat["western"] = load_recipes("western_recipes_v3.json")
    recommender.label_to_canon.update(SAME_AS)
    return recommender