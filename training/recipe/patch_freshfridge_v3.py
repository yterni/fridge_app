import hashlib
import json
import shutil
from datetime import datetime
from pathlib import Path

DRY_RUN = False
WRITE_V3_COPY = True

W1_DIR = Path("/content/drive/MyDrive/FreshFridge_W1/processed/final_v1")
HANDOVER_DIR = Path("/content/drive/MyDrive/FreshFridge_Handover")
BACKUP_DIR = HANDOVER_DIR / f"_bak_audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

CN_W1_PATH = W1_DIR / "chinese_recipes_v2.json"
CN_HO_PATH = HANDOVER_DIR / "chinese_recipes_v2.json"
WE_W1_PATH = W1_DIR / "western_recipes_v2.json"
WE_HO_PATH = HANDOVER_DIR / "western_recipes_v2.json"
MAP_OUT_PATH = HANDOVER_DIR / "id_mapping_v2_to_v3.json"

ZH_TO_EN_GLOSSARY = {
    "花椰菜": "broccoli",
    "青花菜": "broccoli",
    "地瓜葉": "sweet potato leaves",
    "白菜": "napa cabbage",
    "大白菜": "napa cabbage",
    "四季豆": "green bean",
    "豆芽菜": "bean sprouts",
    "韭菜": "garlic chives",
    "韭黃": "yellow chives",
    "芹菜": "celery",
    "油菜": "rapeseed greens",
    "龍鬚菜": "chayote shoots",
    "山蘇": "bird's-nest fern",
    "芥蘭": "chinese broccoli",
    "水蓮": "water snowflake",
    "南瓜": "pumpkin",
    "櫛瓜": "zucchini",
    "苦瓜": "bitter melon",
    "絲瓜": "loofah",
    "蘆筍": "asparagus",
    "青椒": "green bell pepper",
    "香菇": "shiitake mushroom",
    "金針菇": "enoki mushroom",
    "杏鮑菇": "king oyster mushroom",
    "鴻喜菇": "shimeji mushroom",
    "九層塔": "thai basil",
    "檸檬": "lemon",
    "豬絞肉": "ground pork",
    "培根": "bacon",
    "排骨": "pork ribs",
    "豬肋排": "pork ribs",
    "火腿": "ham",
    "雞腿排": "chicken thigh",
    "花枝": "cuttlefish",
    "蛤蜊": "clam",
    "泡菜": "kimchi",
    "白米": "rice",
    "吐司": "bread",
    "粉絲": "glass noodles",
    "年糕": "rice cake",
    "麻油": "sesame oil",
    "米酒": "rice wine",
}

CN_ZH_PATCH = {
    "zh_0004": lambda xs: ["菜脯" if x == "白蘿蔔" else x for x in xs],
    "zh_0013": lambda xs: ["鹹蛋" if x == "雞蛋" else x for x in xs],
    "zh_0020": lambda xs: ["豬絞肉" if x == "豬肉" else x for x in xs if x != "小黃瓜"],
    "zh_0024": lambda xs: xs + (["白飯"] if "白飯" not in xs else []),
    "zh_0027": lambda xs: ["皮蛋" if x == "雞蛋" else x for x in xs],
    "zh_0029": lambda xs: ["蝦仁" if x == "蝦子" else x for x in xs],
    "zh_0039": lambda xs: ["蝦仁" if x == "蝦子" else x for x in xs] + (["白飯"] if "白飯" not in xs else []),
    "zh_0040": lambda xs: ["蘑菇" if x == "香菇" else x for x in xs],
    "zh_0045": lambda xs: ["培根" if x == "豬肉" else x for x in xs],
    "zh_0070": lambda xs: xs + (["味噌"] if "味噌" not in xs else []),
    "zh_0079": lambda xs: xs + (["白飯"] if "白飯" not in xs else []),
    "zh_0083": lambda xs: xs + (["白飯"] if "白飯" not in xs else []),
    "zh_098": lambda xs: xs + (["白飯"] if "白飯" not in xs else []),
    "zh_108": lambda xs: xs + (["蝦米"] if "蝦米" not in xs else []),
    "zh_109": lambda xs: ["大白菜" if x == "白菜" else x for x in xs],
    "zh_112": lambda xs: xs + (["沙茶醬"] if "沙茶醬" not in xs else []),
    "zh_118": lambda xs: xs + (["白飯"] if "白飯" not in xs else []),
    "zh_119": lambda xs: xs + (["白飯"] if "白飯" not in xs else []),
    "zh_120": lambda xs: xs + (["白飯"] if "白飯" not in xs else []),
    "zh_134": lambda xs: xs + (["破布子"] if "破布子" not in xs else []),
    "zh_138": lambda xs: xs + (["白飯"] if "白飯" not in xs else []),
    "zh_147": lambda xs: ["豬肉絲" if x == "豬肉" else x for x in xs],
    "zh_148": lambda xs: ["豬肉絲" if x == "豬肉" else x for x in xs],
    "zh_150": lambda xs: xs + (["白飯"] if "白飯" not in xs else []),
    "zh_158": lambda xs: xs + (["沙茶醬"] if "沙茶醬" not in xs else []),
    "zh_191": lambda xs: ["蘑菇" if x == "香菇" else x for x in xs],
    "zh_197": lambda xs: xs + (["義大利麵"] if "義大利麵" not in xs else []),
    "zh_198": lambda xs: xs + (["義大利麵"] if "義大利麵" not in xs else []),
}

CN_EN_EXTRA = {
    "zh_0020": ["pickled cucumber"],
    "zh_0024": ["rice"],
    "zh_0070": ["miso"],
    "zh_0079": ["rice"],
    "zh_0083": ["rice"],
    "zh_062": ["sakura shrimp"],
    "zh_098": ["rice"],
    "zh_108": ["dried shrimp"],
    "zh_109": ["scallop", "napa cabbage"],
    "zh_112": ["shacha sauce"],
    "zh_118": ["rice"],
    "zh_119": ["rice"],
    "zh_120": ["rice"],
    "zh_134": ["pickled cordia"],
    "zh_138": ["rice"],
    "zh_147": ["pickled mustard greens"],
    "zh_148": ["pickled mustard tuber"],
    "zh_150": ["rice"],
    "zh_158": ["shacha sauce"],
    "zh_194": ["milkfish belly"],
    "zh_197": ["pasta"],
    "zh_198": ["pasta"],
}

TITLE_EN_PATCH = {
    "zh_0048": "Cheese Frittata",
    "zh_0078": "Garlic Onion Omelette",
    "zh_062": "Stir-Fried Cabbage with Sakura Shrimp",
    "zh_081": "Taiwanese Braised Pork Sauce",
    "zh_089": "Stir-Fried Pork with Kimchi",
    "zh_091": "Beef and Water Spinach Stir-Fry",
    "zh_109": "Napa Cabbage and Scallop Soup",
    "zh_119": "Oyakodon (Chicken and Egg Rice Bowl)",
    "zh_194": "Soy-Braised Milkfish Belly",
    "zh_203": "Sesame Oil Chicken Soup",
    "zh_206": "Century Egg and Pork Congee",
    "zh_214": "Thai Basil Pork Rice Bowl",
}


def sha12(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def dedup_keep_order(items):
    seen = set()
    out = []
    for x in items or []:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


def normalize_en_list(en_list, title_zh="", legacy_id=""):
    out = []
    for item in en_list or []:
        s = str(item).strip()
        if not s:
            continue
        if s in ZH_TO_EN_GLOSSARY:
            s = ZH_TO_EN_GLOSSARY[s]
        low = s.lower()

        if legacy_id == "zh_0062" and low == "dried shrimp":
            continue
        if legacy_id == "zh_0020" and low in {"cucumber", "preserved cucumber"}:
            continue

        if legacy_id == "zh_081" and low in {"scallion", "green onion"}:
            s = "shallot"
        elif low == "spinach" and ("空心菜" in title_zh or legacy_id in {"zh_091", "zh_092", "zh_112", "zh_158"}):
            s = "water spinach"
        elif low in {"scallion", "green onion"} and legacy_id == "zh_208":
            s = "scallion pancake"
        elif low == "scallion":
            s = "green onion"
        elif low == "fish" and legacy_id in {"zh_086", "zh_087", "zh_150", "zh_193"}:
            s = "salmon"
        elif low == "fish" and legacy_id in {"zh_097", "zh_098", "zh_197", "zh_210"}:
            s = "tuna"
        elif low == "fish" and legacy_id == "zh_207":
            s = "milkfish"
        elif low == "chili" and legacy_id == "zh_205":
            s = "peeled chili pepper"
        elif low == "egg" and legacy_id == "zh_0013":
            s = "salted egg"
        elif low == "egg" and legacy_id == "zh_0027":
            s = "century egg"
        elif low == "egg" and legacy_id == "zh_168":
            s = "salted egg"
        elif low == "egg" and legacy_id == "zh_206":
            s = "century egg"
        elif low == "preserved cucumber":
            s = "pickled cucumber"
        else:
            s = low

        out.append(s)
    return dedup_keep_order(out)


def patch_western(we_path: Path):
    data = json.loads(we_path.read_text(encoding="utf-8"))
    changes = 0
    for row in data:
        rid = row.get("id")
        if rid == "en_0010" and row.get("title_zh") != "香煎牛排佐蒜香奶油":
            row["title_zh"] = "香煎牛排佐蒜香奶油"
            changes += 1
        elif rid == "en_0003":
            zh = dedup_keep_order(row.get("ingredients_zh"))
            en = dedup_keep_order([str(x).lower() for x in (row.get("ingredients_en") or [])])
            if "橄欖油" not in zh:
                zh.append("橄欖油")
                changes += 1
            if "olive oil" not in en:
                en.append("olive oil")
                changes += 1
            row["ingredients_zh"] = zh
            row["ingredients_en"] = en
    return data, changes


def patch_and_reindex_chinese(cn_path: Path):
    raw = json.loads(cn_path.read_text(encoding="utf-8"))

    def sort_key(r):
        rid = str(r.get("id", ""))
        digits = "".join(ch for ch in rid if ch.isdigit())
        num = int(digits) if digits else 999999
        is_four_digit_style = 0 if len(rid) == 7 else 1
        return (num, is_four_digit_style, rid)

    rows = sorted(raw, key=sort_key)
    mapping = []
    patched = []
    out_rows = []

    for idx, row in enumerate(rows, start=1):
        legacy_id = str(row.get("legacy_id") or row.get("id") or "")
        new_id = f"zh_{idx:04d}"
        title_zh = str(row.get("title_zh", ""))

        zh_ing = dedup_keep_order(row.get("ingredients_zh"))
        if legacy_id in CN_ZH_PATCH:
            zh_ing = dedup_keep_order(CN_ZH_PATCH[legacy_id](zh_ing))

        en_ing = normalize_en_list(row.get("ingredients_en"), title_zh=title_zh, legacy_id=legacy_id)
        en_ing = dedup_keep_order(en_ing + CN_EN_EXTRA.get(legacy_id, []))

        if legacy_id in TITLE_EN_PATCH and not row.get("title_en"):
            row["title_en"] = TITLE_EN_PATCH[legacy_id]

        row["legacy_id"] = legacy_id
        row["id"] = new_id
        row["ingredients_zh"] = zh_ing
        row["ingredients_en"] = en_ing

        out_rows.append(row)
        mapping.append({"new_id": new_id, "legacy_id": legacy_id, "title_zh": title_zh})
        if legacy_id != new_id or legacy_id in CN_ZH_PATCH or legacy_id in CN_EN_EXTRA or legacy_id in TITLE_EN_PATCH:
            patched.append((legacy_id, new_id, title_zh))

    return out_rows, mapping, patched


src_cn = CN_HO_PATH if CN_HO_PATH.exists() else CN_W1_PATH
src_we = WE_HO_PATH if WE_HO_PATH.exists() else WE_W1_PATH

if not src_cn.exists():
    raise FileNotFoundError(f"找不到中式食譜檔：{CN_HO_PATH} / {CN_W1_PATH}")
if not src_we.exists():
    raise FileNotFoundError(f"找不到西式食譜檔：{WE_HO_PATH} / {WE_W1_PATH}")

we_data, we_changes = patch_western(src_we)
cn_data, id_map, cn_patched = patch_and_reindex_chinese(src_cn)

print(f"DRY_RUN={DRY_RUN}")
print(f"Western changes: {we_changes} (total={len(we_data)})")
print(f"Chinese total: {len(cn_data)}, touched={len(cn_patched)}")

if not DRY_RUN:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    for f in [CN_W1_PATH, CN_HO_PATH, WE_W1_PATH, WE_HO_PATH]:
        if f.exists():
            shutil.copy2(f, BACKUP_DIR / f.name)

    for target in [CN_W1_PATH, CN_HO_PATH]:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(cn_data, ensure_ascii=False, indent=2), encoding="utf-8")

    for target in [WE_W1_PATH, WE_HO_PATH]:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(we_data, ensure_ascii=False, indent=2), encoding="utf-8")

    MAP_OUT_PATH.write_text(json.dumps(id_map, ensure_ascii=False, indent=2), encoding="utf-8")

    if WRITE_V3_COPY:
        (HANDOVER_DIR / "chinese_recipes_v3.json").write_text(
            json.dumps(cn_data, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        (HANDOVER_DIR / "western_recipes_v3.json").write_text(
            json.dumps(we_data, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    print("Backup dir:", BACKUP_DIR)
    print("chinese_recipes_v2.json SHA-12 (Handover):", sha12(CN_HO_PATH))
    print("western_recipes_v2.json SHA-12 (Handover):", sha12(WE_HO_PATH))
    for name in ["recommend.py", "yolo_120_label_map.json"]:
        fp = HANDOVER_DIR / name
        if fp.exists():
            print(f"{name} SHA-12 (Handover):", sha12(fp))
