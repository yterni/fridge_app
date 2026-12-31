import hashlib
import json
import re
import shutil
from datetime import datetime
from pathlib import Path

DRY_RUN = False
WRITE_V3_COPY = True

W1_DIR = Path("/content/drive/MyDrive/FreshFridge_W1/processed/final_v1")
HANDOVER_DIR = Path("/content/drive/MyDrive/FreshFridge_Handover")
BACKUP_DIR = HANDOVER_DIR / f"_bak_p2_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

CN_W1_PATH = W1_DIR / "chinese_recipes_v2.json"
CN_HO_PATH = HANDOVER_DIR / "chinese_recipes_v2.json"
WE_W1_PATH = W1_DIR / "western_recipes_v2.json"
WE_HO_PATH = HANDOVER_DIR / "western_recipes_v2.json"

PLACEHOLDER_STEP = "備齊食材並切妥。／依食材耐熟度下鍋拌炒或燉煮至熟，調味後起鍋。"

CUSTOM_STEPS_BY_ID = {
    "zh_0044": "嫩豆腐切塊與蔥花備妥；淋上醬油、香油與少許蒜末即可上桌，無須加熱。",
    "zh_0047": "馬鈴薯蒸熟壓泥放涼，拌入蛋丁、蔬菜丁與美乃滋調味後冷藏定型即可。",
    "zh_0048": "蛋液打勻加入起司與配料，倒入平底鍋或烤皿以中小火煎烤至凝固金黃即可。",
}

EN_WORD_MAP = {
    "白飯": "Rice",
    "米飯": "Rice",
    "雞肉": "Chicken",
    "雞胸": "Chicken Breast",
    "雞翅": "Chicken Wings",
    "雞腿": "Chicken Thigh",
    "雞腿排": "Chicken Thigh",
    "豬肉": "Pork",
    "豬絞肉": "Ground Pork",
    "豬肉絲": "Pork Strips",
    "五花肉": "Pork Belly",
    "排骨": "Pork Ribs",
    "豬肋排": "Pork Ribs",
    "牛肉": "Beef",
    "牛腩": "Beef Brisket",
    "蝦": "Shrimp",
    "蝦仁": "Shrimp",
    "蝦米": "Dried Shrimp",
    "櫻花蝦": "Sakura Shrimp",
    "鮭魚": "Salmon",
    "鮪魚": "Tuna",
    "虱目魚": "Milkfish",
    "虱目魚肚": "Milkfish Belly",
    "蛤蜊": "Clams",
    "花枝": "Squid",
    "干貝": "Scallops",
    "蛋": "Egg",
    "雞蛋": "Egg",
    "鹹蛋": "Salted Egg",
    "皮蛋": "Century Egg",
    "豆腐": "Tofu",
    "味噌": "Miso",
    "高麗菜": "Cabbage",
    "白菜": "Napa Cabbage",
    "大白菜": "Napa Cabbage",
    "空心菜": "Water Spinach",
    "地瓜葉": "Sweet Potato Leaves",
    "青江菜": "Bok Choy",
    "菠菜": "Spinach",
    "花椰菜": "Broccoli",
    "青花菜": "Broccoli",
    "四季豆": "Green Beans",
    "豆芽菜": "Bean Sprouts",
    "韭菜": "Garlic Chives",
    "韭黃": "Yellow Chives",
    "芹菜": "Celery",
    "油菜": "Rapeseed Greens",
    "龍鬚菜": "Chayote Shoots",
    "山蘇": "Bird's-Nest Fern",
    "芥蘭": "Chinese Broccoli",
    "水蓮": "Water Snowflake",
    "南瓜": "Pumpkin",
    "櫛瓜": "Zucchini",
    "苦瓜": "Bitter Melon",
    "絲瓜": "Loofah",
    "蘆筍": "Asparagus",
    "番茄": "Tomato",
    "洋蔥": "Onion",
    "蒜": "Garlic",
    "蒜頭": "Garlic",
    "蒜香": "Garlic",
    "蔥": "Scallion",
    "蔥爆": "Scallion",
    "紅蔥頭": "Shallot",
    "薑": "Ginger",
    "薑絲": "Ginger",
    "辣椒": "Chili",
    "剝皮辣椒": "Peeled Chili",
    "香菇": "Shiitake",
    "蘑菇": "Mushroom",
    "金針菇": "Enoki",
    "杏鮑菇": "King Oyster Mushroom",
    "鴻喜菇": "Shimeji",
    "九層塔": "Thai Basil",
    "塔香": "Thai Basil",
    "奶油": "Butter",
    "起司": "Cheese",
    "培根": "Bacon",
    "火腿": "Ham",
    "吐司": "Toast",
    "三明治": "Sandwich",
    "義大利麵": "Pasta",
    "炒飯": "Fried Rice",
    "蓋飯": "Rice Bowl",
    "丼": "Donburi",
    "粥": "Congee",
    "湯": "Soup",
    "濃湯": "Cream Soup",
    "鍋": "Hot Pot",
    "煎": "Pan-Seared",
    "炒": "Stir-Fried",
    "燉": "Braised",
    "滷": "Braised",
    "烤": "Roasted",
    "蒸": "Steamed",
    "涼拌": "Cold",
    "沙拉": "Salad",
    "咖哩": "Curry",
    "沙茶": "Shacha",
    "照燒": "Teriyaki",
    "麻油": "Sesame Oil",
    "泡菜": "Kimchi",
    "梅干": "Preserved Mustard",
    "榨菜": "Pickled Mustard",
    "雪菜": "Pickled Greens",
    "豆豉": "Fermented Black Bean",
    "破布子": "Pickled Cordia",
    "粉絲": "Glass Noodles",
    "年糕": "Rice Cake",
}


def sha12(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def guess_title_en(title_zh: str) -> str:
    s = (title_zh or "").strip()
    if not s:
        return "Chinese Dish"
    parts = []
    # 依長度由長到短比對，避免短詞先搶走
    keys = sorted(EN_WORD_MAP.keys(), key=len, reverse=True)
    i = 0
    while i < len(s):
        matched = None
        for k in keys:
            if s.startswith(k, i):
                matched = k
                break
        if matched:
            val = EN_WORD_MAP[matched]
            if not parts or parts[-1].lower() != val.lower():
                parts.append(val)
            i += len(matched)
        else:
            i += 1
    return " ".join(parts) if parts else "Chinese Dish"


def build_steps_zh(row: dict) -> str:
    rid = str(row.get("id", ""))
    if rid in CUSTOM_STEPS_BY_ID:
        return CUSTOM_STEPS_BY_ID[rid]
    title = str(row.get("title_zh", "")).strip()
    ings = [str(x).strip() for x in (row.get("ingredients_zh") or []) if str(x).strip()]
    ing_text = "、".join(ings[:5]) if ings else "主食材"
    if "湯" in title or "鍋" in title or "粥" in title:
        return f"將{ing_text}洗淨切妥；加水或高湯煮滾後放入食材燉煮至熟透，依口味調味後起鍋。"
    if "沙拉" in title or "涼拌" in title:
        return f"將{ing_text}洗淨處理並瀝乾；拌入醬料與辛香料拌勻即可上桌。"
    return f"將{ing_text}洗淨切妥；熱鍋下油爆香辛香料後加入主食材拌炒至熟，調味後起鍋。"


def patch_chinese_p2(rows: list) -> tuple[list, dict]:
    stats = {
        "title_en_added": 0,
        "steps_zh_added_or_fixed": 0,
        "source_added": 0,
        "tier_added": 0,
    }
    for row in rows:
        rid = str(row.get("id", ""))
        title_zh = str(row.get("title_zh", "")).strip()

        if not str(row.get("title_en") or "").strip():
            row["title_en"] = guess_title_en(title_zh)
            stats["title_en_added"] += 1

        cur_steps = str(row.get("steps_zh") or "").strip()
        if rid in CUSTOM_STEPS_BY_ID or not cur_steps or cur_steps == PLACEHOLDER_STEP:
            row["steps_zh"] = build_steps_zh(row)
            stats["steps_zh_added_or_fixed"] += 1

        if not str(row.get("source") or "").strip():
            row["source"] = "freshfridge_audit_p2"
            stats["source_added"] += 1

        if not str(row.get("tier") or "").strip():
            row["tier"] = "core_v3"
            stats["tier_added"] += 1

    return rows, stats


def audit_dataset(cn_rows: list, we_rows: list):
    cjk_re = re.compile(r"[\u4e00-\u9fff]")
    cn_cjk_en = []
    cn_missing_fields = []
    seen_cn_ids = set()
    dup_cn_ids = []

    for r in cn_rows:
        rid = r.get("id")
        if rid in seen_cn_ids:
            dup_cn_ids.append(rid)
        seen_cn_ids.add(rid)

        en_list = r.get("ingredients_en") or []
        zh_list = r.get("ingredients_zh") or []
        if any(cjk_re.search(str(x)) for x in en_list):
            cn_cjk_en.append((rid, r.get("title_zh"), en_list))
        if not zh_list or not en_list or not r.get("title_en") or not r.get("steps_zh"):
            cn_missing_fields.append(rid)

    we_cjk_en = []
    for r in we_rows:
        en_list = r.get("ingredients_en") or []
        if any(cjk_re.search(str(x)) for x in en_list):
            we_cjk_en.append((r.get("id"), r.get("title_zh"), en_list))

    print("=== AUDIT REPORT ===")
    print(f"Chinese total={len(cn_rows)}, dup_ids={len(dup_cn_ids)}, cjk_in_en={len(cn_cjk_en)}, missing_fields={len(cn_missing_fields)}")
    print(f"Western total={len(we_rows)}, cjk_in_en={len(we_cjk_en)}")
    if cn_cjk_en:
        print("Sample CN CJK in ingredients_en:", cn_cjk_en[:5])
    if cn_missing_fields:
        print("Sample CN missing fields:", cn_missing_fields[:10])


src_cn = CN_HO_PATH if CN_HO_PATH.exists() else CN_W1_PATH
src_we = WE_HO_PATH if WE_HO_PATH.exists() else WE_W1_PATH

cn_rows = json.loads(src_cn.read_text(encoding="utf-8"))
we_rows = json.loads(src_we.read_text(encoding="utf-8"))

cn_rows, p2_stats = patch_chinese_p2(cn_rows)
print("DRY_RUN =", DRY_RUN)
print("P2 stats =", p2_stats)
audit_dataset(cn_rows, we_rows)

if not DRY_RUN:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    for p in [CN_W1_PATH, CN_HO_PATH, WE_W1_PATH, WE_HO_PATH]:
        if p.exists():
            shutil.copy2(p, BACKUP_DIR / p.name)

    for target in [CN_W1_PATH, CN_HO_PATH]:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(cn_rows, ensure_ascii=False, indent=2), encoding="utf-8")

    if WRITE_V3_COPY:
        (HANDOVER_DIR / "chinese_recipes_v3.json").write_text(
            json.dumps(cn_rows, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        (HANDOVER_DIR / "western_recipes_v3.json").write_text(
            json.dumps(we_rows, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    print("Backup dir:", BACKUP_DIR)
    print("chinese_recipes_v2.json SHA-12 (Handover):", sha12(CN_HO_PATH))
    print("western_recipes_v2.json SHA-12 (Handover):", sha12(WE_HO_PATH))
    if WRITE_V3_COPY:
        print("chinese_recipes_v3.json SHA-12 (Handover):", sha12(HANDOVER_DIR / "chinese_recipes_v3.json"))
        print("western_recipes_v3.json SHA-12 (Handover):", sha12(HANDOVER_DIR / "western_recipes_v3.json"))
