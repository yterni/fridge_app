import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

HANDOVER_DIR = Path("/content/drive/MyDrive/FreshFridge_Handover")
CN_PATH = HANDOVER_DIR / "chinese_recipes_v3.json"
WE_PATH = HANDOVER_DIR / "western_recipes_v3.json"
MAP_PATH = HANDOVER_DIR / "id_mapping_v2_to_v3.json"

if not CN_PATH.exists():
    CN_PATH = HANDOVER_DIR / "chinese_recipes_v2.json"
if not WE_PATH.exists():
    WE_PATH = HANDOVER_DIR / "western_recipes_v2.json"

cn = json.loads(CN_PATH.read_text(encoding="utf-8"))
we = json.loads(WE_PATH.read_text(encoding="utf-8"))

def sha12(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:12]

print("=== 1. FILE & SHA-12 ===")
for p in [
    HANDOVER_DIR / "chinese_recipes_v2.json",
    HANDOVER_DIR / "western_recipes_v2.json",
    HANDOVER_DIR / "chinese_recipes_v3.json",
    HANDOVER_DIR / "western_recipes_v3.json",
    MAP_PATH,
    HANDOVER_DIR / "recommend.py",
    HANDOVER_DIR / "yolo_120_label_map.json",
]:
    print(f"{p.name}: {sha12(p) if p.exists() else 'MISSING'}")

print("\n=== 2. P2 TITLE_EN SPOT CHECK (auto-patched samples) ===")
patched_samples = [r for r in cn if r.get("source") == "freshfridge_audit_p2"][:15]
for r in patched_samples:
    print(f"  {r.get('id')} | {r.get('title_zh')} -> {r.get('title_en')}")

print("\n=== 3. P3 DUPLICATE / OVERLAP REPORT (READ-ONLY) ===")
norm = lambda s: re.sub(r"[\s·、/（）()]+", "", (s or "").lower())
by_title = defaultdict(list)
for tag, rows in [("cn", cn), ("we", we)]:
    for r in rows:
        by_title[norm(r.get("title_zh"))].append((tag, r.get("id"), r.get("title_zh"), r.get("ingredients_en", [])))

dup_titles = {k: v for k, v in by_title.items() if len(v) > 1}
print(f"Exact normalized title_zh collisions: {len(dup_titles)}")
for k, items in list(dup_titles.items())[:20]:
    print(" ", [(t, rid, tz) for t, rid, tz, _ in items])

# 食材 Jaccard >= 0.8 的近似重複對
all_items = [("cn", r) for r in cn] + [("we", r) for r in we]
near_dups = []
for i in range(len(all_items)):
    t1, r1 = all_items[i]
    s1 = set(x.lower() for x in (r1.get("ingredients_en") or []))
    if not s1:
        continue
    for j in range(i + 1, len(all_items)):
        t2, r2 = all_items[j]
        s2 = set(x.lower() for x in (r2.get("ingredients_en") or []))
        if not s2:
            continue
        jacc = len(s1 & s2) / len(s1 | s2)
        if jacc >= 0.8 and norm(r1.get("title_zh")) != norm(r2.get("title_zh")):
            near_dups.append((round(jacc, 2), f"{t1}:{r1.get('id')}", r1.get("title_zh"), f"{t2}:{r2.get('id')}", r2.get("title_zh")))

print(f"Near-duplicate ingredient pairs (Jaccard >= 0.8): {len(near_dups)}")
for row in sorted(near_dups, reverse=True)[:15]:
    print(" ", row)

print("\n=== 4. THRESHOLD 0.5 MATCHING SMOKE TEST ===")
THRESHOLD = 0.5
test_cases = [
    {"garlic", "egg", "tomato"},
    {"chicken", "soy sauce", "ginger", "sesame oil"},
    {"beef", "green onion", "garlic"},
    {"salmon", "lemon", "butter"},
    {"pork", "kimchi", "tofu"},
]
for detected in test_cases:
    hits = []
    for tag, r in all_items:
        req = {x.lower() for x in (r.get("ingredients_en") or [])}
        if not req:
            continue
        score = len(req & detected) / len(req)
        if score >= THRESHOLD:
            hits.append((round(score, 2), f"{tag}:{r.get('id')}", r.get("title_zh")))
    hits.sort(reverse=True)
    print(f"Detected={sorted(detected)} -> hits={len(hits)}, top3={hits[:3]}")
