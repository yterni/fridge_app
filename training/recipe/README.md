# 食譜資料與推薦

負責人：鄒科豐

## 資料來源
- 中式：組員自行整理，後續搭配修補與稽核腳本維護
- 西式：RecipeNLG（原始資料集過大未上傳）

## 檔案說明
| 檔案 | 用途 |
|---|---|
| `README.md` | 整理說明與交接紀錄 |
| `yolo_120_label_map.json` | 120 類食材對照表 |
| `patch_freshfridge_v3.py` | 中式食譜 v2→v3 修補與備份 |
| `patch_freshfridge_p2_audit.py` | 補充中式食譜欄位與稽核 |
| `verify_v3_and_p3_report.py` | 稽核雜湊、重複與煙霧測試 |
| `recipes1M-transform.ipynb` | 西式食譜轉換筆記本（保留輸出） |
| `recipes1M-stats.ipynb` | 西式食譜統計筆記本（保留輸出） |
| `recipes1M-issues.ipynb` | 西式食譜問題盤點筆記本（保留輸出） |

## 處理步驟
1. 整理並確認既有處理腳本、對照表與保留輸出的筆記本。
2. 排除快取、備份與大型原始檔後放入 `training/recipe/`。
3. 交由組員於 PR 確認路徑與網站相容性。

## 執行方式
- 需要安裝的套件：Python 3 標準庫；ipynb 依原環境
- 執行順序：依檔案說明由資料整理至稽核驗證

## 模型訓練（沒有就寫「無」）
- 模型與參數：無
- 結果：無
