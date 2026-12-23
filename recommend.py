from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

DEFAULT_SYNONYM_TO_CANON: dict[str, str] = {
    "tomato": "Tomato",
    "tomatoes": "Tomato",
    "cherry tomatoes": "Tomato",
    "roma tomatoes": "Tomato",
    "egg": "Egg",
    "eggs": "Egg",
    "garlic": "Garlic",
    "onion": "Onion",
    "onions": "Onion",
    "potato": "Potato",
    "potatoes": "Potato",
    "carrot": "Carrot",
    "carrots": "Carrot",
    "broccoli": "Broccoli",
    "cucumber": "Cucumber",
    "chicken": "Chicken",
    "chicken breast": "Chicken",
    "beef": "Beef",
    "pork": "Pork",
    "mushroom": "Mushroom",
    "mushrooms": "Mushroom",
    "butter": "Butter",
    "milk": "Milk",
    "cheese": "Cheese",
    "rice": "Rice",
    "noodles": "Noodles",
    "bell pepper": "Bell Pepper",
    "spinach": "Spinach",
    "cabbage": "Cabbage",
    "lemon": "Lemon",
    "apple": "Apple",
    "banana": "Banana",
    "sugar": "Sugar",
    "corn": "Corn",
    "salt": "Salt",
}

_ENGINE_CACHE: dict[tuple[str, str, str], "RecipeRecommender"] = {}


def _normalize_label(label: str) -> str:
    return re.sub(r"\s+", " ", (label or "").strip().lower())


def _extract_recipe_list(raw: Any) -> list[dict[str, Any]]:
    if isinstance(raw, list):
        return [r for r in raw if isinstance(r, dict)]
    if isinstance(raw, dict):
        for key in ("recipes", "items", "data"):
            if isinstance(raw.get(key), list):
                return [r for r in raw[key] if isinstance(r, dict)]
    return []


def _load_label_map(label_map_path: Path | None) -> dict[str, str]:
    if not label_map_path or not label_map_path.exists():
        return {}
    data = json.loads(label_map_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return {}
    mapping: dict[str, str] = {}
    for k, v in data.items():
        canon = str(k).strip()
        if not canon:
            continue
        mapping[canon.lower()] = canon
        if isinstance(v, dict):
            zh = str(v.get("zh") or "").strip()
            if zh:
                mapping[zh.lower()] = canon
                mapping[zh] = canon
            for alias in v.get("aliases") or []:
                a = str(alias).strip()
                if a:
                    mapping[a.lower()] = canon
        elif isinstance(v, str):
            val = v.strip()
            if val and not val.startswith("{"):
                mapping[canon.lower()] = val
                mapping[val.lower()] = val
    return mapping
def _extract_ingredients(recipe: dict[str, Any], label_to_canon: dict[str, str]) -> list[str]:
    raw_ings = (
        recipe.get("ingredients_en")
        or recipe.get("ingredient_labels")
        or recipe.get("NER")
        or recipe.get("ingredients")
        or []
    )
    if isinstance(raw_ings, str):
        raw_ings = [x.strip() for x in re.split(r"[,;/|]", raw_ings) if x.strip()]

    found: list[str] = []
    seen: set[str] = set()
    sorted_keys = sorted(label_to_canon.keys(), key=len, reverse=True)

    for item in raw_ings:
        text = item.get("label", "") if isinstance(item, dict) else str(item)
        norm = _normalize_label(text)
        if not norm:
            continue

        canon = label_to_canon.get(norm)
        if not canon:
            for k in sorted_keys:
                if len(k) >= 3 and re.search(rf"\b{re.escape(k)}s?\b", norm):
                    canon = label_to_canon[k]
                    break

        if canon and canon not in seen:
            seen.add(canon)
            found.append(canon)
    return found


def _default_fallback_recipes() -> dict[str, list[dict[str, Any]]]:
    return {
        "chinese": [
            {"name": "番茄炒蛋", "ingredients": ["Tomato", "Egg"]},
            {"name": "蒜炒青花菜", "ingredients": ["Broccoli", "Garlic"]},
            {"name": "洋蔥炒牛肉", "ingredients": ["Beef", "Onion"]},
        ],
        "western": [
            {"name": "地中海番茄沙拉", "ingredients": ["Tomato", "Cucumber", "Onion"]},
            {"name": "奶油蘑菇炒蛋", "ingredients": ["Egg", "Mushroom", "Butter"]},
            {"name": "蒜香烤雞胸", "ingredients": ["Chicken", "Garlic"]},
        ],
    }


class RecipeRecommender:
    def __init__(
        self,
        western_path: str | Path | None = None,
        chinese_path: str | Path | None = None,
        label_map_path: str | Path | None = None,
    ) -> None:
        self.label_to_canon = _load_label_map(Path(label_map_path) if label_map_path else None)
        self.recipes_by_cat = self._load_catalog(
            Path(western_path) if western_path else None,
            Path(chinese_path) if chinese_path else None,
        )

    def _load_catalog(
        self, western_path: Path | None, chinese_path: Path | None
    ) -> dict[str, list[dict[str, Any]]]:
        fallback = _default_fallback_recipes()
        catalog: dict[str, list[dict[str, Any]]] = {"chinese": [], "western": []}

        for cat, path in (("western", western_path), ("chinese", chinese_path)):
            if path and path.exists():
                raw = json.loads(path.read_text(encoding="utf-8"))
                for r in _extract_recipe_list(raw):
                    name = (r.get("title_zh") or r.get("name_zh") or r.get("name") or r.get("title_en") or "").strip()
                    ings = _extract_ingredients(r, self.label_to_canon)
                    if name and ings:
                        catalog[cat].append({"id": r.get("id"), "name": name, "ingredients": ings})

        if not catalog["western"]:
            catalog["western"] = fallback["western"]
        if not catalog["chinese"]:
            catalog["chinese"] = fallback["chinese"]
        return catalog

    def recommend(
        self,
        available_items: list[dict[str, Any]],
        threshold: float = 0.5,
        top_k: int = 10,
    ) -> dict[str, list[dict[str, Any]]]:
        weight_map: dict[str, float] = {}
        for item in available_items or []:
            if not isinstance(item, dict):
                continue
            raw_label = str(item.get("label") or "").strip()
            if not raw_label:
                continue
            norm = _normalize_label(raw_label)
            canon = self.label_to_canon.get(norm, raw_label)
            w = float(item.get("weight", 1.0))
            if w <= 0:
                continue
            weight_map[canon] = max(weight_map.get(canon, 0.0), w)

        available_set = set(weight_map.keys())
        result: dict[str, list[dict[str, Any]]] = {}

        for category in ("chinese", "western"):
            scored: list[dict[str, Any]] = []
            for recipe in self.recipes_by_cat.get(category, []):
                req = list(dict.fromkeys(recipe["ingredients"]))
                if not req:
                    continue
                have = [ing for ing in req if ing in available_set]
                missing = [ing for ing in req if ing not in available_set]
                match_ratio = len(have) / len(req)
                match_ratio = len(have) / len(req)
                if match_ratio < threshold:
                    continue
                score = round(sum(weight_map.get(ing, 1.0) for ing in have), 4)
                match = round(match_ratio, 4)
                scored.append({
                    "id": recipe.get("id"),
                    "name": recipe["name"],
                    "score": score,
                    "match": match,
                    "match_ratio": match,
                    "have": have,
                    "missing": missing,
                })
            scored.sort(key=lambda x: (-x["score"], -x["match_ratio"], len(x["missing"])))
            result[category] = scored[:top_k]

        return result

_ENGINE_CACHE = {}

def get_recommender(western_path=None, chinese_path=None, label_map_path=None):
    key = (str(western_path or ""), str(chinese_path or ""), str(label_map_path or ""))
    if key not in _ENGINE_CACHE:
        _ENGINE_CACHE[key] = RecipeRecommender(
            western_path=western_path,
            chinese_path=chinese_path,
            label_map_path=label_map_path,
        )
    return _ENGINE_CACHE[key]


def _safe_recommend_wrapper(self, available_items, threshold=0.5, top_k=10):
    res = _ORIG_RECOMMEND(self, available_items, threshold=threshold, top_k=top_k)
    return res if isinstance(res, dict) else {"chinese": [], "western": []}

if not getattr(RecipeRecommender, "_patched", False):
    _ORIG_RECOMMEND = RecipeRecommender.recommend
    RecipeRecommender.recommend = _safe_recommend_wrapper
    RecipeRecommender._patched = True
