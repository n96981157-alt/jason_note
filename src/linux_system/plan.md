# 任務計畫：整理 bpftrace Markdown 筆記

## 任務目標

將 `test.md` 整理成正式筆記文章：

- 替 `test.md` 取一個符合內容且與現有檔名風格一致的新檔名。
- 修正 Markdown 語法，移除不適合 GitBook/一般 Markdown 的殘留 HTML 與錨點格式。
- 將簡體中文改成繁體中文，並採用台灣常用技術術語。
- 下載文章內遠端圖片到 `images/`，並把圖片路徑改成本地相對路徑。
- 將新文章連結加入 `../SUMMARY.md` 的合適位置。

## 專案資料夾名稱

`bpftrace-practical-guide`

此名稱反映本次工作主題是把 bpftrace 學習與實作筆記整理成可收錄的正式指南。

## 建議檔名

`bpftrace-practical-guide.md`

理由：

- 目前 `linux_system/` 已有 `bpftrace-introduction.md`，新檔名應避免與「入門介紹」混淆。
- 本文內容包含基本用法、常見 probe、統計範例、tools 與語法整理，較適合命名為 practical guide。
- 使用 kebab-case，符合目前目錄多數英文檔名風格。

## 預期產出

```text
linux_system/
├── bpftrace-practical-guide.md
├── images/
│   ├── bpftrace-learn-record.png
│   ├── bpftrace-internals-2018.png
│   └── bpftrace-probes-2018.png
├── test.md                     # 完成後可刪除或保留，需由使用者確認
└── plan.md

src/
└── SUMMARY.md                  # 加入 linux_system/bpftrace-practical-guide.md 連結

linux_system/tests/
└── markdown_bpftrace_practical_guide.sh
```

## Build / Debug / Test 指令與 Makefile 規範

本次是文件整理任務，不建立可執行程式。若需要 Makefile，建議後續另開子任務建立文件檢查用 Makefile，目標如下：

```makefile
.DEFAULT_GOAL := help

.PHONY: help build run test clean

help:  ## 顯示說明
	@echo "可用目標："
	@echo "  make build   - 檢查文件必要檔案"
	@echo "  make run     - 顯示文件路徑"
	@echo "  make test    - 執行 Markdown 檢查"
	@echo "  make clean   - 清理測試暫存檔"

build:  ## 文件任務無需編譯
	@test -f bpftrace-practical-guide.md

run:  ## 顯示文件路徑
	@echo "linux_system/bpftrace-practical-guide.md"

test:  ## 執行測試
	@bash tests/markdown_bpftrace_practical_guide.sh

clean:  ## 清理
	@find tests -type f -name '*.tmp' -delete
```

本次若不新增 Makefile，驗證指令如下：

```bash
bash tests/markdown_bpftrace_practical_guide.sh
```

## 驗收標準

- `bpftrace-practical-guide.md` 存在，且標題、段落與術語已整理為繁體中文與台灣常用技術用語。
- Markdown 標題不含 `[](#...)` 這類殘留錨點，不使用 HTML table 包裝程式碼輸出。
- 程式碼與終端輸出使用 fenced code block，並盡量標示 `bash`、`text` 或 `bpftrace`。
- 文章內圖片皆使用 `images/...` 本地相對路徑，不再引用 `https://xiaodongq.github.io/images/...`。
- `images/` 中存在文章需要的 3 張圖片。
- `../SUMMARY.md` 的 `Linux System` 區塊加入新文章，位置建議放在 `bpftrace-introduction.md` 之後、`libbpf-explained.md` 之前。
- 測試腳本實際執行並通過，且回報完整 terminal 輸出。
- 測試暫存檔集中在 `tests/`，完成後保持目錄整潔。

## 子任務拆解

1. 建立測試腳本 `tests/markdown_bpftrace_practical_guide.sh`，檢查檔名、SUMMARY 連結、圖片本地化與常見 Markdown 殘留格式。
2. 執行測試，預期因尚未整理文件而失敗，完整回報輸出。
3. 下載 3 張圖片到 `images/`。
4. 將 `test.md` 整理/改名為 `bpftrace-practical-guide.md`：
   - 簡體轉繁體與台灣技術術語修正。
   - 修正標題格式。
   - 清理 HTML table/code block 殘留。
   - 將圖片連結改為本地相對路徑。
5. 更新 `../SUMMARY.md`，把新文章放到 Linux System 的 bpftrace/eBPF 相關位置。
6. 再次執行測試並回報完整輸出。
7. 總結完成內容，提出是否刪除原 `test.md` 的建議；刪除需使用者確認。

## 待確認事項

- 是否同意使用檔名 `bpftrace-practical-guide.md`？
- 是否保留原始 `test.md`，或完成改名後移除 `test.md`？
- 是否同意本次只新增文件測試腳本，不新增 Makefile？
