# Qlib × DEAP × Optuna 範例實測報告

> 對象：`qlib-deap-optuna-guide.md` 內所有範例程式
> 日期：2026-11-27
> 結論：**23 項全部 PASS**（PySR、RD-Agent 未測，原因見第 4 節）。實測過程中發現 **8 個文件錯誤／缺漏，已全數修正回指南**。

---

## 1. 測試環境

| 項目 | 版本 |
|---|---|
| OS | Linux 7.0（28 核、62 GB RAM） |
| Python | 3.11.11（uv venv） |
| pyqlib | 0.9.7 |
| mlflow | 3.18.0 |
| deap | 1.4.4 |
| optuna / optuna-integration | 5.1.0 / 5.1.0 |
| lightgbm | 4.7.0 |
| pandas / numpy | 3.1.1 / 2.4.6 |
| scikit-learn | 1.9.1 |
| hyperopt / scikit-optimize | 0.3.0 / 0.10.2 |
| nevergrad / flaml | 1.0.12 / 2.8.0 |
| pymoo / pygad / gplearn | 0.6.2 / 3.9.2 / 0.4.3 |
| alphalens-reloaded / vectorbt / quantstats | 已安裝 / 1.2.1 / 0.0.86 |
| ray[tune] | 2.60.1 |

**測試資料**（不使用真實行情）：

| 用途 | 資料 |
|---|---|
| 單一商品策略（均線） | 隨機漫步收盤價 2,000 個交易日 |
| 截面因子（GP、Alphalens） | 50 檔 × 500 天隨機價量面板 |
| ML 調參 | 3,000 筆合成回歸資料（10 個特徵） |
| Qlib | 40 檔 × 2014–2020 假股票 CSV，經官方 `scripts/dump_bin.py` 轉成 Qlib 格式（同時驗證了第 5 節的匯入流程） |

> 假資料只用來驗證「程式能不能跑」，回測績效數字沒有參考意義。

---

## 2. 測試結果總表

| # | 指南章節 | 測試腳本 | 結果 | 備註 |
|---|---|---|---|---|
| 1 | 2.4 讀資料 + 4.1 運算子 | `q02_4_read.py` | ✅ PASS | 19 個運算子全部可用 |
| 2 | 3.1 qrun YAML | `workflow_lgb.yaml` | ✅ PASS | 修正後（加 `exp_manager`、改回測結束日） |
| 3 | 3.2 + 3.3 Python 寫法、讀結果 | `q03_2_python.py` | ✅ PASS | 修正後 |
| 4 | 4.2 自訂 Handler | `q04_2_handler.py` | ✅ PASS | 158 + 3 = 161 個特徵 |
| 5 | 5 匯入自己的資料（dump_bin） | `gen_qlib_data.py` + `dump_bin.py` | ✅ PASS | 指令與文件一致 |
| 6 | 6.3 GA 均線 + 6.5 平行 | `s06_3_ga_ma.py` | ✅ PASS | `Pool(4)` 平行正常 |
| 7 | 7.1 GP 挖因子 | `s07_1_gp_factor.py` | ✅ PASS | **修正後**（原版報錯） |
| 8 | 7.2 公式轉 Qlib | `s07_2_to_qlib.py` | ✅ PASS | **改寫成走訪公式樹的版本**；轉出的 8 條公式 Qlib 都能計算 |
| 9 | 8.3 + 8.4 Optuna 基礎 | `s08_3_optuna.py` | ✅ PASS | `enqueue_trial` 生效 |
| 10 | 9.1 Optuna 調 Qlib LightGBM | `q09_optuna_qlib.py` | ✅ PASS | 修正後（加 `exp_manager`） |
| 11 | 9.2 Optuna 多目標調策略 | `q09_optuna_qlib.py` | ✅ PASS | NSGA-II + Qlib backtest |
| 12 | 9.3 Walk-forward 剪枝 | `s09_3_prune.py` | ✅ PASS | 40 個 trial 中剪掉 26 個 |
| 13 | 13.1 / 13.3 / 13.4 / 13.5 DEAP 進階 | `s13_deap_adv.py` | ✅ PASS | eaMuPlusLambda、NSGA-II、0/1 因子篩選、checkpoint 存讀 |
| 14 | 14.1–14.7 Optuna 進階 | `s14_optuna_adv.py` | ✅ PASS | 修正後（CmaEs 要裝 `cmaes`） |
| 15 | 15.1 Hyperopt | `s15_hyperopt.py` | ✅ PASS | |
| 16 | 15.1 scikit-optimize | `s15_skopt.py` | ✅ PASS | 0.10.2 與 numpy 2.4 相容 |
| 17 | 15.1 Ray Tune + OptunaSearch | `s15_ray.py` | ✅ PASS | |
| 18 | 15.1 Nevergrad | `s15_nevergrad.py` | ✅ PASS | |
| 19 | 15.1 FLAML | `s15_flaml.py` | ✅ PASS | |
| 20 | 15.2 pymoo | `s15_pymoo.py` | ✅ PASS | |
| 21 | 15.2 PyGAD | `s15_pygad.py` | ✅ PASS | |
| 22 | 15.3 gplearn | `s15_gplearn.py` | ✅ PASS | |
| 23 | 15.4 Alphalens / vectorbt / QuantStats | `s15_alphalens.py` 等 3 支 | ✅ PASS | vectorbt **修正後** |

完整跑一輪 `run_all.sh`：**約 3 分鐘**，exit code 0。

---

## 3. 發現的問題與修正（已寫回指南）

| # | 章節 | 問題（實際錯誤訊息） | 原因 | 修正 |
|---|---|---|---|---|
| 1 | 2、3、9（所有 Qlib） | `MlflowException: The filesystem tracking backend (e.g., './mlruns') is in maintenance mode` | MLflow 3.x 預設拒絕 Qlib 慣用的 `./mlruns` 檔案儲存；**`LGBModel.fit()` 內部也會寫紀錄**，不是只有 `R.start()` 才會出錯 | 新增 2.1.1 節：`qlib.init(..., exp_manager=...)` 改用 `sqlite:///mlflow.db`；YAML 也加上 `exp_manager`；`mlflow ui` 指令同步修改 |
| 2 | 3.1、3.2 | `IndexError: index 1827 is out of bounds for axis 0 with size 1827` | 回測 `end_time` 等於資料最後一天，而 Qlib 每一步都要讀下一個交易日 | 文件加警告：回測結束日至少要比資料最後一天早一個交易日 |
| 3 | 3.2 | `port_analysis_config` 沒有定義 | 文件只寫「config 同 YAML」 | 補上完整的 dict 定義 |
| 4 | 3.3 | `recorder_id=...` 是佔位符，照抄會跑不動 | — | 改成在 `with R.start()` 內先存 `rid = rec.id` |
| 5 | 7.1 | `IndexError: The gp.generate function tried to add a primitive of type '<class 'int'>', but there is none available.` | 強型別 GP（`PrimitiveSetTyped`）中 `int` 型別只有常數，沒有運算子，`genFull` 長到中間層時找不到運算子可用 | 加 `id_int` 這個「原樣傳回」的運算子：`pset.addPrimitive(id_int, [int], int)` |
| 6 | 7.2 | `to_qlib` 用字串取代，`sub/add/mul` 不會被轉換 | 例：`ts_mean(sub(close, open), 5)` → `Mean(sub($close, $open), 5)`，Qlib 無法計算 | 改寫成遞迴走訪 `PrimitiveTree` 的版本，實測轉出的公式都能直接丟進 `D.features` 計算 |
| 7 | 14.1 | `ModuleNotFoundError: No module named 'cmaes'`；GPSampler 在第 11 個 trial 左右才報 `No module named 'torch'` | 兩者是 Optuna 的選配依賴 | 表格註明要另外安裝；安裝指令加上 `cmaes` |
| 8 | 15.4 vectorbt | ① numba `Cannot type list element type <class 'range'>`；② `ValueError: <BusinessDay> is a non-fixed frequency` | ① `window` 不能傳 `range`；② 算 Sharpe 需要固定的時間頻率 | ① 改用 `np.arange(2, 101)`；② `from_signals(..., freq="1D")` |

其他觀察（不影響執行，已註記在指南）：

- **QuantStats**：Linux 沒裝 Arial 字型時會一直印 `findfont: Font family 'Arial' not found`，報告照樣會產出。
- **Qlib**：在非 git 目錄執行時，Qlib 想記錄 git 資訊，會印出一整段 `git diff` 的說明文字，不影響結果。
- **`D.features` 與 `pred.pkl` 的 index 順序不同**：`D.features` 是 `(instrument, datetime)`，`pred.pkl` 是 `(datetime, instrument)`，合併資料時要留意。

---

## 4. 未測項目

| 項目 | 原因 | 建議 |
|---|---|---|
| PySR | 第一次執行會自動下載 Julia 執行環境，需先確認公司環境允許 | 確認後可補測 |
| RD-Agent | 需要 LLM API key，且會把資料描述送到外部 LLM 服務 | 先確認資料外送規定 |
| Optuna `GPSampler`（真正進入 GP 階段） | 需要 `torch`（CPU 版約數百 MB），本次沒有安裝 | 要用時再 `pip install torch` |
| Qlib 官方資料下載（`get_data`） | 改用假資料加上 `dump_bin` 驗證流程，沒有實際下載 | 實際使用前確認資料來源 |
| Qlib 深度學習模型（GRU、Transformer） | 指南只提到名稱，沒有給範例 | — |
| 14.5 多機平行 | 只驗證 SQLite storage 能續跑，沒有實際開多個進程 | — |

---

## 5. 如何重跑

腳本放在與本報告同層的 `qlib-deap-optuna-examples/`：

```
qlib-deap-optuna-examples/
├── run_all.sh          # 一鍵跑全部，結尾以 PASS/FAIL 列出，失敗 exit 1
├── common.py           # 假資料與均線回測函式
├── qcfg.py             # Qlib 路徑、task、回測設定、EXP_MANAGER
├── gen_qlib_data.py    # 產生假股票 CSV
├── workflow_lgb.yaml   # qrun 用（路徑由 run_all.sh 自動填入）
├── s06_* ~ s15_*.py    # DEAP / Optuna / 第三方工具
└── q02_* ~ q09_*.py    # Qlib 相關
```

```bash
cd src/ml
uv venv qlib-deap-optuna-examples/.work/.venv --python 3.11 && source qlib-deap-optuna-examples/.work/.venv/bin/activate
uv pip install pyqlib deap optuna optuna-integration cmaes lightgbm plotly \
  hyperopt scikit-optimize nevergrad "flaml[automl]" pymoo pygad gplearn \
  alphalens-reloaded vectorbt quantstats "ray[tune]"
./qlib-deap-optuna-examples/run_all.sh
```

- 第一次執行會自動產生假資料、clone 官方 `microsoft/qlib` 取得 `dump_bin.py`，並轉檔到 `qlib-deap-optuna-examples/.work/qdata/qlib`（已列入 `.gitignore`）。
- 各腳本的輸出 log 會寫到 `qlib-deap-optuna-examples/out/`。
