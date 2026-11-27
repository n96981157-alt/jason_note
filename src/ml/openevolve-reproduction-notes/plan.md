# OpenEvolve 文章整理計畫

## 任務目標

將知乎文章〈OpenEvolve 复现笔记〉整理為繁體中文 Markdown 筆記，保留方法、實驗設定、結果與限制等關鍵資訊，並附上原文連結。內容以重新組織及摘要為主，不逐字轉載全文。

- 原文：https://zhuanlan.zhihu.com/p/2070892500533909227
- 專案資料夾：`openevolve-reproduction-notes/`
- 首版規劃：`_doc/v0.1.md`

## 預期產出

```text
openevolve-reproduction-notes/
├── plan.md
├── open-evolve-reproduction-notes.md  # 整理後的閱讀筆記
├── _doc/
│   └── v0.1.md                        # 首版範圍與驗收快照
├── Makefile
└── test.sh
```

本任務不產生應用程式碼。單元測試與系統測試不適用，原因是產出僅為靜態文件，沒有公開函式、類別、CLI 或 API 行為。`test.sh` 改用文件檢查：確認檔案存在、來源連結、主要章節及 Markdown 結構；檢查產物置於 `tests/`（如有產生），結束後清理。

## 文件範圍

1. OpenEvolve 與 AlphaEvolve 的關係、演化循環及 evaluator 的角色。
2. 原文列出的主要模組與執行路徑。
3. Fibonacci 最小複現：初始程式、評分方式、結果及限制。
4. ICPC 題目實驗：問題、evaluator 設計、三種 seed 的 10 輪結果及作者結論。
5. 將原文中的事實、作者觀察與整理者歸納分開表述；保留原文連結，必要時連到原文提及的官方專案與論文。

## Build / debug / test 與 Makefile

- `make`：顯示 help，設定 `.DEFAULT_GOAL := help`。
- `make build`：檢查 Markdown 結構並完成靜態文件驗證；可重複執行。
- `make run`：在終端顯示筆記檔案路徑與內容（文件專案無 server 或 port）。
- `make test`：呼叫 `./test.sh`，作為本地與 CI 共用入口。
- `make clean`：刪除 `tests/` 內的暫存檢查產物；`make clean && make build` 可重複執行。
- Debug：直接執行 `bash -x ./test.sh` 追查文件檢查失敗。

## 子任務與驗收標準

1. 建立 `_doc/v0.1.md`，記錄版本目標、與前版差異（首版無前版）、新增／修改／移除項目、驗收方式、風險、相容性及回滾策略。
2. 建立文件檢查入口，先執行並回報完整失敗輸出，再撰寫筆記，最後重新執行並回報完整輸出。
3. 完成筆記，確認各章節覆蓋原文主要內容；數據與實驗結論須能在原文找到依據，不補寫原文未提供的結果。
4. 驗收時確認 Markdown 可讀、來源可追溯、連結有效，且 `make clean && make build`、`make test` 通過。

## 風險與界線

- 知乎原站可能回傳 403；目前已透過公開閱讀端點取得文章內容。若後續無法核對原文的數據或圖片，只標記無法確認，不臆測。
- 筆記是摘要與重組，不提供原文全文複製。
