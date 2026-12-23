from detect import detect

results = detect("test_pepper.jpg", conf_threshold=0.05)
print("偵測到", len(results), "個")
for r in results:
    print(r["label"], round(r["confidence"], 2))