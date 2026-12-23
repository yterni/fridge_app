from pathlib import Path
from detect import detect

for path in sorted(Path("demo").iterdir()):
    if path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
        continue
    print("\n" + path.name)
    try:
        results = detect(str(path), conf_threshold=0.25)
    except ValueError as e:
        print("  讀不到圖片：", e)
        continue
    if not results:
        print("  沒偵測到")
    for r in results:
        mark = "✅" if r["confidence"] >= 0.5 else "（低於 0.5，網頁不會顯示）"
        print("  ", r["label"], round(r["confidence"], 2), mark)