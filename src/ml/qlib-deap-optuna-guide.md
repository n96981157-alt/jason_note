# Qlib × DEAP × Optuna 實戰白話指南

> 一句話總結：
> - **Qlib**：微軟開源的「量化研究工廠」，負責 **資料 → 因子 → 模型 → 回測 → 分析** 整條流水線。
> - **DEAP**：「演化演算法工具箱」，適合 **自動挖掘因子公式**，也能做策略參數搜尋（像生物演化，一代代淘汰找出好的）。
> - **Optuna**：「智慧型調參器」，適合 **調模型超參數／策略參數**，比亂猜和網格搜尋省時間很多。
>
> 三者組合起來：**DEAP 找因子 → Qlib 訓練與回測 → Optuna 調參數**。

> ⚠️ 本文是技術教學，不是投資建議。策略實際上線（尤其虛擬資產相關）須依台灣法規並諮詢法遵。

---

## 目錄

1. [三個工具的分工](#1-三個工具的分工)
2. [Qlib：安裝、資料、核心概念](#2-qlib安裝資料核心概念)
3. [Qlib 實際用法（YAML 一鍵跑 & Python 寫法）](#3-qlib-實際用法)
4. [Qlib 自訂因子（表達式引擎）](#4-qlib-自訂因子表達式引擎)
5. [Qlib 匯入自己的資料（台股／加密貨幣）](#5-qlib-匯入自己的資料台股加密貨幣)
6. [DEAP：演化演算法白話解說](#6-deap演化演算法白話解說)
7. [DEAP 實戰：遺傳規劃自動挖因子](#7-deap-實戰遺傳規劃gp自動挖因子)
8. [Optuna：智慧調參白話解說](#8-optuna智慧調參白話解說)
9. [Optuna 實戰：調 Qlib LightGBM 與策略參數](#9-optuna-實戰)
10. [三者串接的完整流程](#10-三者串接的完整流程)
11. [防過擬合：最容易踩的坑](#11-防過擬合最容易踩的坑)
12. [DEAP vs Optuna 怎麼選](#12-deap-vs-optuna-怎麼選)
13. [DEAP 進階：演算法、多目標、Checkpoint](#13-deap-進階)
14. [Optuna 進階：Sampler 選擇、整合、平行](#14-optuna-進階)
15. [其他相關工具（調參／演化／挖因子／回測／分析）](#15-其他相關工具)
16. [工具總表：什麼情境用什麼](#16-工具總表)

---

## 1. 三個工具的分工

| 工具 | 白話比喻 | 擅長 | 不擅長 |
|---|---|---|---|
| **Qlib** | 量化研究工廠 | 資料管理、內建上百個因子、ML 模型、回測、績效報告 | 自動找新因子、自動調參 |
| **DEAP** | 生物演化模擬器 | 搜尋「結構」：因子公式、規則組合；離散/不連續問題 | 樣本效率低，要評估很多次 |
| **Optuna** | 會學習的調參師傅 | 搜尋「數值」：學習率、樹深、持股數、停損比例 | 搜尋公式這種樹狀結構 |

![三工具分工與串接](qlib-deap-optuna-diagrams/qlib-pipeline.png)

> 原始檔（可縮放）：[qlib-pipeline.html](qlib-deap-optuna-diagrams/qlib-pipeline.html)

---

## 2. Qlib：安裝、資料、核心概念

### 2.1 安裝

```bash
# 建議 Python 3.8 ~ 3.12，使用虛擬環境
python -m venv .venv && source .venv/bin/activate
pip install pyqlib            # 官方 PyPI 套件名是 pyqlib（不是 qlib）
pip install lightgbm optuna optuna-integration deap cmaes plotly
```

> 實測環境（2026-11）：Python 3.11、pyqlib 0.9.7、mlflow 3.18、deap 1.4.4、optuna 5.1.0、lightgbm 4.7.0、pandas 3.1.1、numpy 2.4.6。

### 2.1.1 ⚠️ 新版 MLflow 必改設定（不改會直接報錯）

Qlib 預設把實驗紀錄寫到 `./mlruns` 資料夾，但 **MLflow 3.x 新版預設拒絕這種檔案儲存**，會出現：

```
MlflowException: The filesystem tracking backend (e.g., './mlruns') is in maintenance mode ...
```

而且**不只 `R.start()`，連 `LGBModel.fit()` 內部也會寫紀錄**，所以每次 `qlib.init` 都要指定 SQLite：

```python
import os
EXP_MANAGER = {
    "class": "MLflowExpManager",
    "module_path": "qlib.workflow.expm",
    "kwargs": {"uri": "sqlite:///" + os.path.abspath("mlflow.db"),
               "default_exp_name": "Experiment"},
}
qlib.init(provider_uri="~/.qlib/qlib_data/cn_data", region=REG_CN, exp_manager=EXP_MANAGER)
```

> 替代方案：設環境變數 `MLFLOW_ALLOW_FILE_STORE=true` 沿用舊的檔案儲存，但 MLflow 已不再維護該後端，不建議。

> 注意套件名：官方是 `pyqlib`（發行者 Microsoft）。PyPI 上名稱相近的其他套件不要裝。

### 2.2 下載範例資料

```bash
# 官方指令（中國 A 股日線）
python -m qlib.run.get_data qlib_data --target_dir ~/.qlib/qlib_data/cn_data --region cn
```

> 官方資料源曾因資料授權問題暫停，若下載失敗，官方 README 會指向社群維護的資料集（如 GitHub `chenditc/investment_data` 的 release）。下載前先看 Qlib README 的最新說明；非官方資料使用前要自行驗證品質。

### 2.3 核心概念（白話）

![Qlib 工作流七步驟](qlib-deap-optuna-diagrams/qlib-workflow.png)

| 概念 | 白話解釋 |
|---|---|
| `provider_uri` | 資料放哪個資料夾 |
| `instruments` | 股票池，例如 `csi300`（滬深 300）、`all` |
| **Expression（表達式）** | 用字串寫因子，例如 `$close/Ref($close,5)-1` = 5 日報酬 |
| **DataHandler** | 「因子工廠」：把原始價量變成特徵 X 和標籤 Y，內建 `Alpha158`、`Alpha360` |
| **Dataset** | 把資料切成 train / valid / test 三段時間 |
| **Model** | 預測模型：LightGBM、XGBoost、LSTM、GRU、Transformer、TRA… |
| **Strategy** | 拿模型分數決定買賣，例如 `TopkDropoutStrategy`（買分數前 K 名，每次換掉 N 支） |
| **Executor / Backtest** | 模擬撮合、手續費、漲跌停 |
| **Recorder (R)** | 實驗紀錄（底層是 MLflow），自動存模型、預測值、回測報告 |

### 2.4 最小可跑：讀資料

```python
import qlib
from qlib.constant import REG_CN
from qlib.data import D

qlib.init(provider_uri="~/.qlib/qlib_data/cn_data", region=REG_CN)

# 取交易日曆
print(D.calendar(start_time="2020-01-01", end_time="2020-01-31"))

# 取股票池
instruments = D.instruments("csi300")

# 取特徵（用表達式）
df = D.features(
    instruments,
    fields=["$close", "$volume", "$close/Ref($close,1)-1", "Mean($close,20)"],
    start_time="2020-01-01",
    end_time="2020-12-31",
)
print(df.head())   # MultiIndex: (instrument, datetime)
```

---

## 3. Qlib 實際用法

### 3.1 方法 A：YAML 一鍵跑（qrun）— 最快上手

建立 `workflow_lgb.yaml`：

```yaml
qlib_init:
    provider_uri: "~/.qlib/qlib_data/cn_data"
    region: cn
    exp_manager:                      # 新版 MLflow 必加，見 2.1.1
        class: MLflowExpManager
        module_path: qlib.workflow.expm
        kwargs:
            uri: "sqlite:///mlflow.db"
            default_exp_name: Experiment

market: &market csi300
benchmark: &benchmark SH000300

data_handler_config: &data_handler_config
    start_time: 2008-01-01
    end_time: 2020-08-01
    fit_start_time: 2008-01-01
    fit_end_time: 2014-12-31
    instruments: *market

port_analysis_config: &port_analysis_config
    strategy:
        class: TopkDropoutStrategy
        module_path: qlib.contrib.strategy
        kwargs:
            signal: <PRED>
            topk: 50          # 持有分數最高 50 支
            n_drop: 5         # 每天最多換掉 5 支
    backtest:
        start_time: 2017-01-01
        end_time: 2020-08-01
        account: 100000000
        benchmark: *benchmark
        exchange_kwargs:
            limit_threshold: 0.095   # 漲跌停
            deal_price: close
            open_cost: 0.0005
            close_cost: 0.0015
            min_cost: 5

task:
    model:
        class: LGBModel
        module_path: qlib.contrib.model.gbdt
        kwargs:
            loss: mse
            learning_rate: 0.2
            num_leaves: 210
            max_depth: 8
            colsample_bytree: 0.8879
            subsample: 0.8789
            lambda_l1: 205.6999
            lambda_l2: 580.9768
            num_threads: 20
    dataset:
        class: DatasetH
        module_path: qlib.data.dataset
        kwargs:
            handler:
                class: Alpha158
                module_path: qlib.contrib.data.handler
                kwargs: *data_handler_config
            segments:
                train: [2008-01-01, 2014-12-31]
                valid: [2015-01-01, 2016-12-31]
                test:  [2017-01-01, 2020-08-01]
    record:
        - class: SignalRecord
          module_path: qlib.workflow.record_temp
          kwargs: {model: <MODEL>, dataset: <DATASET>}
        - class: SigAnaRecord          # 算 IC / ICIR
          module_path: qlib.workflow.record_temp
          kwargs: {ana_long_short: False, ann_scaler: 252}
        - class: PortAnaRecord         # 回測 + 報酬分析
          module_path: qlib.workflow.record_temp
          kwargs: {config: *port_analysis_config}
```

執行：

```bash
qrun workflow_lgb.yaml
# 結果在 mlflow.db，可用 mlflow ui 查看
mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5000
```

> ⚠️ **回測結束日不能等於資料最後一天**：Qlib 回測每一步都要看「下一個交易日」，`backtest.end_time` 設成資料最後一天會報 `IndexError: index N is out of bounds`。結束日至少要比資料最後一天早一個交易日（test segment 的結尾也一樣處理）。

> 官方 repo 的 `examples/benchmarks/` 下有各模型（LightGBM、GRU、Transformer…）的現成 YAML，直接改日期和股票池最省事。

### 3.2 方法 B：Python 程式寫法 — 想客製化時用

```python
import qlib
from qlib.constant import REG_CN
from qlib.utils import init_instance_by_config
from qlib.workflow import R
from qlib.workflow.record_temp import SignalRecord, SigAnaRecord, PortAnaRecord

qlib.init(provider_uri="~/.qlib/qlib_data/cn_data", region=REG_CN,
          exp_manager=EXP_MANAGER)          # 見 2.1.1

# 回測設定：同上面 YAML 的 port_analysis_config（改寫成 dict）
port_analysis_config = {
    "strategy": {"class": "TopkDropoutStrategy", "module_path": "qlib.contrib.strategy",
                 "kwargs": {"signal": "<PRED>", "topk": 50, "n_drop": 5}},
    "backtest": {"start_time": "2017-01-01", "end_time": "2020-07-31",
                 "account": 100000000, "benchmark": "SH000300",
                 "exchange_kwargs": {"limit_threshold": 0.095, "deal_price": "close",
                                     "open_cost": 0.0005, "close_cost": 0.0015, "min_cost": 5}},
}

# 直接沿用上面 YAML 的 task 區塊（改寫成 dict）
task = {
    "model": {
        "class": "LGBModel",
        "module_path": "qlib.contrib.model.gbdt",
        "kwargs": {"loss": "mse", "learning_rate": 0.05, "num_leaves": 64},
    },
    "dataset": {
        "class": "DatasetH",
        "module_path": "qlib.data.dataset",
        "kwargs": {
            "handler": {
                "class": "Alpha158",
                "module_path": "qlib.contrib.data.handler",
                "kwargs": {
                    "start_time": "2008-01-01", "end_time": "2020-08-01",
                    "fit_start_time": "2008-01-01", "fit_end_time": "2014-12-31",
                    "instruments": "csi300",
                },
            },
            "segments": {
                "train": ("2008-01-01", "2014-12-31"),
                "valid": ("2015-01-01", "2016-12-31"),
                "test":  ("2017-01-01", "2020-08-01"),
            },
        },
    },
}

model = init_instance_by_config(task["model"])
dataset = init_instance_by_config(task["dataset"])

with R.start(experiment_name="lgb_demo"):
    model.fit(dataset)
    R.save_objects(trained_model=model)
    rec = R.get_recorder()

    SignalRecord(model, dataset, rec).generate()          # 存預測值 pred.pkl
    SigAnaRecord(rec).generate()                           # IC 分析
    PortAnaRecord(rec, port_analysis_config).generate()    # 回測
    rid = rec.id                                           # 記下 recorder id
```

### 3.3 讀結果

```python
rec = R.get_recorder(recorder_id=rid, experiment_name="lgb_demo")
print(rec.list_artifacts())   # ['label.pkl', 'portfolio_analysis', 'pred.pkl', 'sig_analysis', 'trained_model']
pred = rec.load_object("pred.pkl")    # 每日每檔股票的分數，index 是 (datetime, instrument)
ic   = rec.load_object("sig_analysis/ic.pkl")                        # 每日 IC
report = rec.load_object("portfolio_analysis/report_normal_1day.pkl")  # 每日淨值
analysis = rec.load_object("portfolio_analysis/port_analysis_1day.pkl") # 年化報酬、MDD、IR
print(analysis)
```

| 指標 | 白話 | 參考值 |
|---|---|---|
| **IC** | 預測分數跟隔天真實報酬的相關係數 | 日頻 > 0.03 就算有用 |
| **ICIR** | IC 平均 / IC 標準差，越高代表越穩 | > 0.3 不錯 |
| **Rank IC** | 用排名算的 IC，較不受極端值影響 | 同上 |
| **annualized_return** | 年化超額報酬 | — |
| **information_ratio** | 超額報酬 / 波動 | > 1 不錯 |
| **max_drawdown** | 最大回撤 | 越小越好 |

---

## 4. Qlib 自訂因子（表達式引擎）

### 4.1 常用運算子

| 類別 | 運算子 | 範例 | 意思 |
|---|---|---|---|
| 欄位 | `$open $high $low $close $volume $vwap $factor` | `$close` | 收盤價 |
| 時間位移 | `Ref(x, n)` | `Ref($close, 5)` | 5 天前收盤 |
| 滾動統計 | `Mean Std Sum Max Min Med` | `Mean($close, 20)` | 20 日均線 |
| 排名/位置 | `Rank IdxMax IdxMin Quantile` | `Rank($close, 20)` | 在過去 20 天的排名百分位 |
| 關係 | `Corr Cov` | `Corr($close, $volume, 10)` | 價量 10 日相關 |
| 回歸 | `Slope Rsquare Resi` | `Slope($close, 20)` | 20 日斜率 |
| 平滑 | `EMA WMA` | `EMA($close, 12)` | 指數均線 |
| 數學 | `Abs Log Sign Power` | `Log($volume+1)` | — |
| 條件 | `If Gt Lt Greater Less` | `If($close>$open, 1, 0)` | 收紅 = 1 |

### 4.2 自訂 Handler

```python
from qlib.contrib.data.handler import Alpha158

class MyAlpha(Alpha158):
    def get_feature_config(self):
        fields, names = super().get_feature_config()   # 保留 158 個內建因子
        fields += [
            "($close-Mean($close,20))/Std($close,20)",     # 20 日 z-score
            "Corr($close/Ref($close,1), Log($volume+1), 10)",  # 價量相關
            "($high-$low)/$open",                           # 日內振幅
        ]
        names += ["ZSCORE20", "PV_CORR10", "AMP"]
        return fields, names

    def get_label_config(self):
        # 標籤：T+1 買、T+2 賣的報酬（避免偷看未來）
        return ["Ref($close, -2)/Ref($close, -1) - 1"], ["LABEL0"]
```

> `Ref(x, -2)` 的負數 = 看未來，**只能用在 label**，特徵裡出現負數就是資料洩漏。

---

## 5. Qlib 匯入自己的資料（台股／加密貨幣）

Qlib 內建只有中國、美國資料，其他市場要自己轉成 Qlib 的二進位格式。

### 5.1 準備 CSV（每檔一個檔）

```
my_csv/
├── 2330.csv
├── 2317.csv
└── BTCUSDT.csv
```

CSV 欄位：

```csv
date,open,high,low,close,volume,factor
2024-01-02,593,593,589,593,13252000,1.0
```

> `factor` 是還原權值因子，沒有除權息（如加密貨幣）就填 `1.0`。

### 5.2 轉檔

```bash
# dump_bin.py 在 qlib 原始碼 repo 的 scripts/ 目錄
git clone https://github.com/microsoft/qlib.git
python qlib/scripts/dump_bin.py dump_all \
    --data_path ./my_csv \
    --qlib_dir ~/.qlib/qlib_data/my_data \
    --include_fields open,high,low,close,volume,factor \
    --date_field_name date
```

### 5.3 注意事項

| 市場 | 要調的地方 |
|---|---|
| 台股 | 漲跌停 `limit_threshold: 0.1`；手續費約 0.1425%（買賣各）+ 證交稅 0.3%（賣）；`region` 可用 `REG_CN` 的設定再覆寫參數；最小交易單位 `trade_unit` |
| 加密貨幣 | 24/7 交易，日曆要包含週末；沒有漲跌停 → `limit_threshold: None`；可小數交易 → `trade_unit: None`；benchmark 可用 BTC |
| 高頻（分鐘） | `freq="1min"`，資料量大，需改用 `--freq 1min` 轉檔 |

---

## 6. DEAP：演化演算法白話解說

### 6.1 用養狗比喻

1. **族群（Population）**：先隨機生 100 隻狗（100 組解）。
2. **適應度（Fitness）**：讓每隻狗去比賽，打分數（例如因子的 IC）。
3. **選擇（Selection）**：分數高的比較有機會當爸媽（錦標賽選擇：隨機抽 3 隻挑最強）。
4. **交配（Crossover）**：兩隻爸媽混合基因生小孩。
5. **突變（Mutation）**：小孩隨機改一點基因，避免大家長太像。
6. **重複 N 代**：一代代變強，最後挑最強的。

![DEAP 演化迴圈](qlib-deap-optuna-diagrams/deap-loop.png)

> 中間的 `HallOfFame`（名人堂）會在每一代更新，保留歷代最好的個體；就算某一代的好個體在交配突變中被破壞，名人堂裡的紀錄也不會消失。

### 6.2 DEAP 的四個核心元件

| 元件 | 用途 | 程式 |
|---|---|---|
| `creator` | 定義「分數」和「個體」長什麼樣 | `creator.create("FitnessMax", base.Fitness, weights=(1.0,))` |
| `toolbox` | 註冊操作：怎麼生個體、怎麼交配、突變、選擇、評分 | `toolbox.register("mate", tools.cxTwoPoint)` |
| `tools` | 現成運算子：交配、突變、選擇、統計、名人堂 | `tools.selTournament`, `tools.HallOfFame` |
| `algorithms` | 現成演化迴圈 | `algorithms.eaSimple`, `eaMuPlusLambda` |

`weights=(1.0,)` = 越大越好；`(-1.0,)` = 越小越好；`(1.0, -1.0)` = 多目標（報酬最大、回撤最小）。

### 6.3 範例一：遺傳演算法（GA）找均線交叉參數

```python
import random
import numpy as np
import pandas as pd
from deap import base, creator, tools, algorithms

# ---- 假資料：實務上換成你的收盤價 ----
np.random.seed(0)
close = pd.Series(100 * np.exp(np.cumsum(np.random.randn(2000) * 0.01)))

def backtest_ma(fast, slow, close):
    """簡易均線策略：快線 > 慢線就持有，回傳 Sharpe"""
    if fast >= slow:
        return -10.0                      # 不合理參數直接給低分
    ma_f = close.rolling(fast).mean()
    ma_s = close.rolling(slow).mean()
    pos = (ma_f > ma_s).astype(int).shift(1).fillna(0)   # shift(1) 避免偷看未來
    ret = close.pct_change().fillna(0) * pos
    ret -= pos.diff().abs().fillna(0) * 0.001             # 手續費
    if ret.std() == 0:
        return -10.0
    return ret.mean() / ret.std() * np.sqrt(252)

# ---- 1. 定義 ----
creator.create("FitnessMax", base.Fitness, weights=(1.0,))
creator.create("Individual", list, fitness=creator.FitnessMax)

toolbox = base.Toolbox()
toolbox.register("fast", random.randint, 2, 50)
toolbox.register("slow", random.randint, 10, 200)
toolbox.register("individual", tools.initCycle, creator.Individual,
                 (toolbox.fast, toolbox.slow), n=1)
toolbox.register("population", tools.initRepeat, list, toolbox.individual)

# ---- 2. 評分（注意回傳 tuple）----
def evaluate(ind):
    return (backtest_ma(ind[0], ind[1], close),)

toolbox.register("evaluate", evaluate)
toolbox.register("mate", tools.cxUniform, indpb=0.5)
toolbox.register("mutate", tools.mutUniformInt, low=[2, 10], up=[50, 200], indpb=0.3)
toolbox.register("select", tools.selTournament, tournsize=3)

# ---- 3. 演化 ----
pop = toolbox.population(n=60)
hof = tools.HallOfFame(5)                       # 保留歷代最好的 5 個
stats = tools.Statistics(lambda ind: ind.fitness.values[0])
stats.register("avg", np.mean)
stats.register("max", np.max)

pop, log = algorithms.eaSimple(
    pop, toolbox,
    cxpb=0.6,     # 交配機率
    mutpb=0.3,    # 突變機率
    ngen=30,      # 代數
    stats=stats, halloffame=hof, verbose=True,
)
print("最佳參數:", hof[0], "Sharpe:", hof[0].fitness.values[0])
```

### 6.4 常用參數怎麼調

| 參數 | 白話 | 建議起點 |
|---|---|---|
| `n`（族群大小） | 一代有幾個候選 | 50~300 |
| `ngen` | 演化幾代 | 20~100 |
| `cxpb` | 交配機率 | 0.5~0.8 |
| `mutpb` | 突變機率 | 0.1~0.3 |
| `tournsize` | 錦標賽每次抽幾個 | 3（太大 → 太快收斂、多樣性不足） |

### 6.5 平行加速

```python
from multiprocessing import Pool
pool = Pool()
toolbox.register("map", pool.map)   # DEAP 會自動用 toolbox.map 平行評分
```

---

## 7. DEAP 實戰：遺傳規劃（GP）自動挖因子

**GP 跟 GA 的差別**：GA 演化的是「一串數字」，GP 演化的是「一棵公式樹」。

```
        div
       /   \
    sub     std_10
   /   \       |
close  ma_5  volume
=> (close - ma_5(close)) / std_10(volume)
```

### 7.1 完整範例：挖出 IC 最高的公式

```python
import operator, random
import numpy as np
import pandas as pd
from deap import base, creator, tools, gp, algorithms

# ---- 資料：面板資料 (日期 x 股票)，實務上從 Qlib D.features 取 ----
# 這裡用 Qlib 取資料示範
import qlib
from qlib.constant import REG_CN
from qlib.data import D
qlib.init(provider_uri="~/.qlib/qlib_data/cn_data", region=REG_CN)

raw = D.features(D.instruments("csi300"),
                 ["$open", "$high", "$low", "$close", "$volume",
                  "Ref($close,-2)/Ref($close,-1)-1"],          # 未來報酬當 label
                 start_time="2015-01-01", end_time="2018-12-31")
raw.columns = ["open", "high", "low", "close", "volume", "label"]
panel = {c: raw[c].unstack(level=0) for c in raw.columns}   # 每個欄位變成 日期 x 股票

# ---- 1. 定義運算子（全部吃 DataFrame、吐 DataFrame）----
def protected_div(a, b):
    return a / b.replace(0, np.nan)

def ts_mean(x, n):  return x.rolling(n, min_periods=n).mean()
def ts_std(x, n):   return x.rolling(n, min_periods=n).std()
def ts_delta(x, n): return x - x.shift(n)
def ts_rank(x, n):  return x.rolling(n, min_periods=n).rank(pct=True)
def cs_rank(x):     return x.rank(axis=1, pct=True)   # 橫截面排名

pset = gp.PrimitiveSetTyped("MAIN",
                            [pd.DataFrame] * 5, pd.DataFrame)
pset.renameArguments(ARG0="open", ARG1="high", ARG2="low", ARG3="close", ARG4="volume")

pset.addPrimitive(operator.add, [pd.DataFrame, pd.DataFrame], pd.DataFrame)
pset.addPrimitive(operator.sub, [pd.DataFrame, pd.DataFrame], pd.DataFrame)
pset.addPrimitive(operator.mul, [pd.DataFrame, pd.DataFrame], pd.DataFrame)
pset.addPrimitive(protected_div, [pd.DataFrame, pd.DataFrame], pd.DataFrame)
pset.addPrimitive(cs_rank, [pd.DataFrame], pd.DataFrame)
for fn in (ts_mean, ts_std, ts_delta, ts_rank):
    pset.addPrimitive(fn, [pd.DataFrame, int], pd.DataFrame)

# 視窗長度當「常數」，限定幾個合理值
for w in (3, 5, 10, 20):
    pset.addTerminal(w, int)

# 強型別 GP 必備：int 型別也要有一個運算子，否則生成樹時會報
# IndexError: The gp.generate function tried to add a primitive of type '<class 'int'>'
def id_int(n): return n
pset.addPrimitive(id_int, [int], int)

# ---- 2. 評分：平均 Rank IC，再懲罰太長的公式 ----
def rank_ic(factor, label):
    f = factor.rank(axis=1)
    l = label.rank(axis=1)
    return f.corrwith(l, axis=1).mean()

creator.create("FitnessMax", base.Fitness, weights=(1.0,))
creator.create("Individual", gp.PrimitiveTree, fitness=creator.FitnessMax)

toolbox = base.Toolbox()
toolbox.register("expr", gp.genHalfAndHalf, pset=pset, min_=1, max_=3)
toolbox.register("individual", tools.initIterate, creator.Individual, toolbox.expr)
toolbox.register("population", tools.initRepeat, list, toolbox.individual)
toolbox.register("compile", gp.compile, pset=pset)

def evaluate(ind):
    try:
        func = toolbox.compile(expr=ind)
        fac = func(panel["open"], panel["high"], panel["low"],
                   panel["close"], panel["volume"])
        fac = fac.replace([np.inf, -np.inf], np.nan)
        ic = rank_ic(fac, panel["label"])
        if np.isnan(ic):
            return (-1.0,)
        return (abs(ic) - 0.001 * len(ind),)    # 長度懲罰：防止公式越長越過擬合
    except Exception:
        return (-1.0,)

toolbox.register("evaluate", evaluate)
toolbox.register("select", tools.selTournament, tournsize=3)
toolbox.register("mate", gp.cxOnePoint)
toolbox.register("expr_mut", gp.genFull, min_=0, max_=2)
toolbox.register("mutate", gp.mutUniform, expr=toolbox.expr_mut, pset=pset)

# 限制樹高，避免公式爆炸（bloat）
toolbox.decorate("mate",   gp.staticLimit(key=operator.attrgetter("height"), max_value=6))
toolbox.decorate("mutate", gp.staticLimit(key=operator.attrgetter("height"), max_value=6))

# ---- 3. 演化 ----
pop = toolbox.population(n=200)
hof = tools.HallOfFame(20)
algorithms.eaSimple(pop, toolbox, cxpb=0.5, mutpb=0.2, ngen=20,
                    halloffame=hof, verbose=True)

for ind in hof[:10]:
    print(round(ind.fitness.values[0], 4), str(ind))
```

### 7.2 把 DEAP 挖到的公式丟回 Qlib

DEAP 印出的是 `ts_mean(sub(close, open), 5)` 這類字串，需要轉成 Qlib 表達式：

| DEAP | Qlib |
|---|---|
| `add(a,b)` / `sub` / `mul` / `protected_div` | `(a+b)` / `(a-b)` / `(a*b)` / `(a/b)` |
| `ts_mean(x,n)` | `Mean(x,n)` |
| `ts_std(x,n)` | `Std(x,n)` |
| `ts_delta(x,n)` | `(x-Ref(x,n))` |
| `ts_rank(x,n)` | `Rank(x,n)` |
| `cs_rank(x)` | Qlib 表達式無橫截面運算 → 交給 processor `CSRankNorm` 處理 |
| `close` | `$close` |

用字串取代會漏掉 `add/sub/mul`，正確做法是**遞迴走訪公式樹**（已實測，轉出的字串都能直接丟進 `D.features` 計算）：

```python
from deap import gp

BIN = {"add": "+", "sub": "-", "mul": "*", "protected_div": "/"}
TS  = {"ts_mean": "Mean", "ts_std": "Std", "ts_rank": "Rank"}

def to_qlib(tree):
    """DEAP PrimitiveTree → Qlib 表達式；含 cs_rank 的回傳 None（交給 processor 處理）"""
    def walk(i):
        node = tree[i]
        if isinstance(node, gp.Terminal):
            v = node.value
            return (f"${v}" if isinstance(v, str) else str(v)), i + 1
        args, j = [], i + 1
        for _ in range(node.arity):
            a, j = walk(j)
            args.append(a)
        n = node.name
        if n in BIN:        return f"({args[0]}{BIN[n]}{args[1]})", j
        if n in TS:         return f"{TS[n]}({args[0]},{args[1]})", j
        if n == "ts_delta": return f"({args[0]}-Ref({args[0]},{args[1]}))", j
        if n == "id_int":   return args[0], j
        raise ValueError(n)          # cs_rank 或未知運算子
    try:
        return walk(0)[0]
    except ValueError:
        return None

for ind in hof:
    print(str(ind), "->", to_qlib(ind))
# ts_std(volume, 10) -> Std($volume,10)
# cs_rank(low)       -> None
```

然後放進第 4 節的 `MyAlpha.get_feature_config()`，用 Qlib 的模型和回測驗證。

### 7.3 挖因子實務守則

- **只用 train 期間評分**，valid 期間挑選，test 期間只看一次。
- **去相關**：新因子跟 Alpha158 / 已選因子的相關係數 > 0.7 就丟掉。
- **加長度懲罰 + 限樹高**，否則會長出 30 層、看不懂又過擬合的公式。
- **多跑幾個亂數種子**，穩定出現的公式才可信。

---

## 8. Optuna：智慧調參白話解說

### 8.1 比喻

- **網格搜尋**：把所有組合都試一次 → 參數一多就爆炸。
- **隨機搜尋**：亂丟飛鏢 → 比網格好，但不會學習。
- **Optuna（TPE）**：每試一次就記住「哪一區分數高」，下次往好區域多試 → 像有經驗的師傅。

### 8.2 三個核心概念

| 概念 | 白話 | 程式 |
|---|---|---|
| **Study** | 一整場調參任務 | `optuna.create_study(direction="maximize")` |
| **Trial** | 試一次參數 | `def objective(trial): ...` |
| **suggest** | 讓 Optuna 出參數 | `trial.suggest_float / suggest_int / suggest_categorical` |

### 8.3 最小範例（用 6.3 的均線策略）

```python
import optuna

def objective(trial):
    fast = trial.suggest_int("fast", 2, 50)
    slow = trial.suggest_int("slow", 10, 200)
    if fast >= slow:
        raise optuna.TrialPruned()        # 不合理組合直接跳過
    return backtest_ma(fast, slow, close)

study = optuna.create_study(direction="maximize",
                            sampler=optuna.samplers.TPESampler(seed=42))
study.optimize(objective, n_trials=200, n_jobs=1)

print(study.best_params, study.best_value)
```

### 8.4 suggest 用法對照

```python
trial.suggest_int("num_leaves", 16, 256)                 # 整數
trial.suggest_int("topk", 10, 100, step=10)              # 整數，間隔 10
trial.suggest_float("lr", 1e-3, 0.3, log=True)           # 跨數量級 → log=True
trial.suggest_float("stop_loss", 0.01, 0.1)              # 一般浮點
trial.suggest_categorical("loss", ["mse", "huber"])      # 類別
```

### 8.5 進階功能

| 功能 | 用途 | 寫法 |
|---|---|---|
| **剪枝 Pruning** | 訓練到一半發現很爛就提早停 | `trial.report(val, step)` + `if trial.should_prune(): raise optuna.TrialPruned()` |
| **持久化** | 中斷可續跑、多機一起跑 | `create_study(storage="sqlite:///tests/optuna.db", study_name="lgb", load_if_exists=True)` |
| **多目標** | 同時要高報酬、低回撤 | `create_study(directions=["maximize","minimize"])` → 看 `study.best_trials`（Pareto 前緣） |
| **視覺化** | 看哪個參數最重要 | `optuna.visualization.plot_param_importances(study)` |
| **Dashboard** | 網頁看即時進度 | `pip install optuna-dashboard && optuna-dashboard sqlite:///tests/optuna.db` |
| **固定起點** | 先試已知好參數 | `study.enqueue_trial({"fast": 10, "slow": 60})` |

---

## 9. Optuna 實戰

### 9.1 調 Qlib 的 LightGBM 超參數（目標：valid 期 IC）

```python
import optuna
import pandas as pd
import qlib
from qlib.constant import REG_CN
from qlib.utils import init_instance_by_config
from qlib.contrib.model.gbdt import LGBModel
from qlib.data.dataset.handler import DataHandlerLP

qlib.init(provider_uri="~/.qlib/qlib_data/cn_data", region=REG_CN,
          exp_manager=EXP_MANAGER)   # 必加：LGBModel.fit 內部會寫 MLflow，見 2.1.1

# 資料只建一次（很花時間），不要放進 objective 裡
dataset = init_instance_by_config(task["dataset"])   # 沿用 3.2 的 task
valid_label = dataset.prepare("valid", col_set="label",
                              data_key=DataHandlerLP.DK_L)["LABEL0"]

def daily_ic(pred, label):
    df = pd.DataFrame({"pred": pred, "label": label}).dropna()
    return df.groupby(level="datetime").apply(
        lambda x: x["pred"].corr(x["label"], method="spearman")).mean()

def objective(trial):
    params = dict(
        loss="mse",
        learning_rate=trial.suggest_float("learning_rate", 0.01, 0.2, log=True),
        num_leaves=trial.suggest_int("num_leaves", 16, 256),
        max_depth=trial.suggest_int("max_depth", 4, 10),
        colsample_bytree=trial.suggest_float("colsample_bytree", 0.5, 1.0),
        subsample=trial.suggest_float("subsample", 0.5, 1.0),
        lambda_l1=trial.suggest_float("lambda_l1", 1e-3, 1000, log=True),
        lambda_l2=trial.suggest_float("lambda_l2", 1e-3, 1000, log=True),
        num_threads=8,
    )
    model = LGBModel(**params)
    model.fit(dataset)                         # 內部用 valid 做 early stopping
    pred = model.predict(dataset, segment="valid")
    return daily_ic(pred, valid_label)

study = optuna.create_study(
    direction="maximize",
    study_name="qlib_lgb",
    storage="sqlite:///tests/optuna_qlib.db",
    load_if_exists=True,
    sampler=optuna.samplers.TPESampler(seed=42),
)
study.optimize(objective, n_trials=100)
print(study.best_params)
```

> 重點：**目標用 valid，不用 test**。test 留到最後只跑一次，否則等於拿考卷答案調參。

### 9.2 調策略參數（多目標：報酬 vs 回撤）

```python
from qlib.backtest import backtest
from qlib.contrib.strategy import TopkDropoutStrategy
from qlib.contrib.evaluate import risk_analysis

pred_valid = model.predict(dataset, segment="valid")   # 用最佳模型的預測

def objective(trial):
    topk   = trial.suggest_int("topk", 10, 100, step=10)
    n_drop = trial.suggest_int("n_drop", 1, max(1, topk // 5))

    strategy = TopkDropoutStrategy(signal=pred_valid, topk=topk, n_drop=n_drop)
    portfolio_metric, _ = backtest(
        start_time="2015-01-01", end_time="2016-12-31",
        strategy=strategy,
        executor={"class": "SimulatorExecutor",
                  "module_path": "qlib.backtest.executor",
                  "kwargs": {"time_per_step": "day", "generate_portfolio_metrics": True}},
        benchmark="SH000300", account=1e8,
        exchange_kwargs={"limit_threshold": 0.095, "deal_price": "close",
                         "open_cost": 0.0005, "close_cost": 0.0015, "min_cost": 5},
    )
    report, _ = portfolio_metric["1day"]
    excess = report["return"] - report["bench"] - report["cost"]
    r = risk_analysis(excess)["risk"]
    return r["annualized_return"], abs(r["max_drawdown"])

study = optuna.create_study(directions=["maximize", "minimize"],
                            sampler=optuna.samplers.NSGAIISampler(seed=42))
study.optimize(objective, n_trials=60)

for t in study.best_trials:        # Pareto 前緣：沒有誰全面贏誰
    print(t.params, t.values)
```

### 9.3 剪枝範例：Walk-forward 每一段都報告

```python
def objective(trial):
    params = {...}
    scores = []
    for step, (train_rng, valid_rng) in enumerate(walk_forward_windows):
        score = train_and_eval(params, train_rng, valid_rng)
        scores.append(score)
        trial.report(np.mean(scores), step)     # 每段回報一次
        if trial.should_prune():                # 比過去 trial 的中位數差 → 砍
            raise optuna.TrialPruned()
    return np.mean(scores)

study = optuna.create_study(direction="maximize",
                            pruner=optuna.pruners.MedianPruner(n_warmup_steps=2))
```

---

## 10. 三者串接的完整流程

```
Step 1  Qlib 匯入資料，切 train / valid / test（test 封存不碰）
Step 2  DEAP GP 在 train 期挖因子（目標：Rank IC − 長度懲罰）
Step 3  在 valid 期檢查 IC、去掉與現有因子高相關者 → 留 10~30 個
Step 4  寫進 Qlib 自訂 Handler（Alpha158 + 新因子）
Step 5  Optuna 在 valid 期調 LightGBM 超參數（目標：valid Rank IC）
Step 6  Optuna 多目標調 topk / n_drop（目標：報酬↑、回撤↓）
Step 7  用最終設定在 test 期跑「一次」Qlib 回測 → 這才是真實成績
Step 8  滾動重訓（Qlib 的 RollingGen / 自己寫 walk-forward）模擬實盤
```

建議的專案結構：

```
quant-factor-research/
├── configs/            # Qlib YAML
├── src/
│   ├── data_loader.py  # Qlib 初始化、資料準備
│   ├── gp_miner.py     # DEAP 挖因子
│   ├── handler.py      # 自訂 Handler
│   ├── tune_model.py   # Optuna 調模型
│   └── tune_strategy.py
├── tests/              # 測試與 optuna.db 等產物
└── Makefile
```

---

## 11. 防過擬合：最容易踩的坑

![資料切分：哪段時間做哪件事](qlib-deap-optuna-diagrams/data-split.png)

| 坑 | 症狀 | 解法 |
|---|---|---|
| **偷看未來** | 回測年化 200% | 特徵不能有 `Ref(x, 負數)`；訊號要 `shift(1)`；財報用公布日不用期末日 |
| **用 test 調參** | 回測漂亮、上線就爛 | train 挖、valid 調、test 只跑一次 |
| **試太多次** | 跑 10000 次總有一個運氣好 | 記錄試驗次數；用 Deflated Sharpe Ratio 打折；多段 walk-forward 都要好 |
| **GP 公式過長** | 公式 20 層、IC 很高但 valid 歸零 | 長度懲罰、限樹高、只留簡單可解釋的 |
| **忽略成本** | 高換手策略看起來很賺 | 回測一定要放手續費、滑價、稅 |
| **倖存者偏差** | 股票池只有現在還活著的 | 用當時的成分股（Qlib 的 `instruments` 有時間區間） |
| **參數在懸崖上** | 最佳參數 ±1 績效就崩 | 看 Optuna `plot_contour`，挑「高原」不挑「尖峰」 |

---

## 12. DEAP vs Optuna 怎麼選

| 情境 | 選 | 理由 |
|---|---|---|
| 找因子公式（樹狀結構） | **DEAP GP** | Optuna 不能表達公式樹 |
| 調 ML 超參數（學習率、樹深） | **Optuna** | 樣本效率高，有剪枝 |
| 調策略數值參數（持股數、停損） | **Optuna** | 同上，評估少次就收斂 |
| 規則組合（選 5 個條件做 AND/OR） | **DEAP GA** | 離散組合，適合演化 |
| 多目標（報酬 vs 回撤） | 都可以 | Optuna `NSGAIISampler`；DEAP `selNSGA2` |
| 評估一次很貴（一次回測 10 分鐘） | **Optuna** | DEAP 一代就要評估幾百次 |

---

## 13. DEAP 進階

### 13.1 三種內建演化迴圈

| 函式 | 白話 | 適合 |
|---|---|---|
| `eaSimple` | 每代全部換成小孩 | 入門、問題簡單 |
| `eaMuPlusLambda(mu, lambda_)` | 爸媽 μ 個 + 小孩 λ 個**一起比**，挑最好 μ 個留下 | 最常用，好的解不會被淘汰（菁英保留） |
| `eaMuCommaLambda(mu, lambda_)` | 只從小孩裡挑，爸媽全退休 | 想保持多樣性、避免卡在局部最佳 |

```python
pop, log = algorithms.eaMuPlusLambda(
    pop, toolbox,
    mu=100,        # 每代保留幾個
    lambda_=200,   # 每代生幾個小孩
    cxpb=0.6, mutpb=0.3, ngen=40,
    stats=stats, halloffame=hof, verbose=True,
)
```

> 注意：`eaMuPlusLambda` 要求 `cxpb + mutpb <= 1`。

### 13.2 常用運算子速查

| 類型 | 運算子 | 用在 |
|---|---|---|
| 交配 | `cxOnePoint` / `cxTwoPoint` | 一串數字，切一刀/兩刀交換 |
| 交配 | `cxUniform(indpb)` | 每個基因丟硬幣決定來自誰 |
| 交配 | `cxBlend(alpha)` / `cxSimulatedBinaryBounded` | 浮點數參數 |
| 突變 | `mutGaussian(mu, sigma, indpb)` | 浮點數加高斯雜訊 |
| 突變 | `mutUniformInt(low, up, indpb)` | 整數隨機換值 |
| 突變 | `mutFlipBit(indpb)` | 0/1 開關（選哪些因子） |
| 突變 | `mutPolynomialBounded` | 浮點數、有上下界（NSGA-II 常用） |
| 選擇 | `selTournament(tournsize)` | 單目標最常用 |
| 選擇 | `selNSGA2` / `selNSGA3` | 多目標 |
| 選擇 | `selBest` / `selRoulette` | 直接挑前幾名 / 依分數比例抽 |
| GP 交配 | `gp.cxOnePoint` | 交換兩棵樹的子樹 |
| GP 突變 | `gp.mutUniform` / `gp.mutNodeReplacement` / `gp.mutShrink` | 換子樹 / 換節點 / 砍短 |
| GP 防膨脹 | `gp.staticLimit` / `tools.selDoubleTournament` | 限樹高 / 選擇時偏好短的 |

### 13.3 多目標：用 NSGA-II 同時要「Sharpe 高、回撤小」

```python
creator.create("FitnessMulti", base.Fitness, weights=(1.0, -1.0))  # Sharpe↑、MDD↓
creator.create("IndMulti", list, fitness=creator.FitnessMulti)

toolbox.register("individual", tools.initCycle, creator.IndMulti,
                 (toolbox.fast, toolbox.slow), n=1)
toolbox.register("evaluate", lambda ind: (sharpe(ind), max_dd(ind)))
toolbox.register("select", tools.selNSGA2)

pop = toolbox.population(n=100)
pareto = tools.ParetoFront()            # 自動收集「沒有被別人全面打敗」的解
algorithms.eaMuPlusLambda(pop, toolbox, mu=100, lambda_=100,
                          cxpb=0.6, mutpb=0.3, ngen=50, halloffame=pareto)
for ind in pareto:
    print(ind, ind.fitness.values)
```

白話「Pareto 前緣」：A 報酬 20% 回撤 15%，B 報酬 15% 回撤 8%，兩個都不比對方全面好 → 都留下來，讓人自己挑。

### 13.4 GA 做因子篩選（0/1 開關）

```python
N_FACTORS = 158                                       # Alpha158
toolbox.register("bit", random.randint, 0, 1)
toolbox.register("individual", tools.initRepeat, creator.Individual, toolbox.bit, N_FACTORS)
toolbox.register("mutate", tools.mutFlipBit, indpb=0.02)

def evaluate(ind):
    cols = [c for c, on in zip(all_factor_names, ind) if on]
    if len(cols) < 5:
        return (-1.0,)
    ic = train_lgb_and_get_valid_ic(cols)              # 用選中的因子訓練
    return (ic - 0.0005 * len(cols),)                  # 因子越多扣越多分
```

### 13.5 Checkpoint：跑到一半斷掉可續跑

DEAP 內建迴圈不支援存檔，自己寫迴圈用 `pickle`：

```python
import pickle
for gen in range(start_gen, NGEN):
    offspring = algorithms.varAnd(pop, toolbox, cxpb=0.5, mutpb=0.2)
    invalid = [ind for ind in offspring if not ind.fitness.valid]
    for ind, fit in zip(invalid, toolbox.map(toolbox.evaluate, invalid)):
        ind.fitness.values = fit
    pop = toolbox.select(offspring + pop, k=len(pop))
    hof.update(pop)
    if gen % 5 == 0:
        with open("tests/ckpt.pkl", "wb") as f:
            pickle.dump(dict(pop=pop, gen=gen, hof=hof, rnd=random.getstate()), f)
```

> `pickle` 只載入自己產生的檔案，不要載入來路不明的 pkl（可執行任意程式碼）。

### 13.6 DEAP 常見問題

| 問題 | 原因 | 解法 |
|---|---|---|
| `RuntimeWarning: A class named 'FitnessMax' has already been created` | Jupyter 重跑 cell | 先 `if not hasattr(creator, "FitnessMax")` 判斷 |
| evaluate 報錯 | 回傳不是 tuple | 一定要 `return (score,)`，逗號不能少 |
| 很快全部長一樣 | 多樣性不足 | 加大突變率、降 `tournsize`、改 `eaMuCommaLambda` |
| 多進程卡住 | lambda / 區域函式不能 pickle | evaluate 寫成模組層級函式 |
| GP 跑超慢 | 每次都重算 DataFrame | 快取相同公式字串的結果（`dict[str(ind)]`） |

---

## 14. Optuna 進階

### 14.1 Sampler（出題方式）怎麼選

| Sampler | 白話 | 適合 |
|---|---|---|
| `TPESampler`（預設） | 把試過的分成「好組/壞組」，往好組像的地方試 | 大多數情況，首選 |
| `TPESampler(multivariate=True)` | 同上，但考慮參數彼此關係 | 參數有交互作用（學習率 vs 樹數） |
| `RandomSampler` | 純亂試 | 當對照組、前期探索 |
| `GridSampler(search_space)` | 窮舉 | 參數很少、想全部看 |
| `CmaEsSampler` | 演化策略，連續參數很強 | 全是連續浮點數、trial 數多（>100）；需另裝 `pip install cmaes` |
| `NSGAIISampler` / `NSGAIIISampler` | 遺傳演算法多目標 | 報酬 vs 回撤 |
| `QMCSampler` | 均勻撒點 | 前期探索比隨機更均勻 |
| `GPSampler` | 高斯過程貝氏優化 | trial 很少（每次回測很貴）；需另裝 `torch`、`scipy`（前幾個 trial 是隨機抽樣，到第 11 個左右才會用到 torch，沒裝時那時才報錯） |

### 14.2 Pruner（提早停損）怎麼選

| Pruner | 白話 |
|---|---|
| `MedianPruner` | 中途成績低於歷史中位數就砍（最常用） |
| `PercentilePruner(25.0)` | 低於前 25% 才砍，比較嚴格 |
| `SuccessiveHalvingPruner` / `HyperbandPruner` | 先給大家少量資源，只讓前段班繼續跑 |
| `NopPruner` | 不砍 |

### 14.3 與 LightGBM 整合（自動剪枝）

```python
import lightgbm as lgb
from optuna.integration import LightGBMPruningCallback   # 需 pip install optuna-integration

def objective(trial):
    params = {
        "objective": "regression", "metric": "l2", "verbosity": -1,
        "learning_rate": trial.suggest_float("lr", 0.01, 0.2, log=True),
        "num_leaves": trial.suggest_int("num_leaves", 16, 256),
    }
    dtrain = lgb.Dataset(X_train, y_train)
    dvalid = lgb.Dataset(X_valid, y_valid)
    model = lgb.train(params, dtrain, valid_sets=[dvalid],
                      callbacks=[LightGBMPruningCallback(trial, "l2"),
                                 lgb.early_stopping(50)])
    return model.best_score["valid_0"]["l2"]

study = optuna.create_study(direction="minimize")
```

> 另有 `optuna.integration.lightgbm.LightGBMTunerCV`：一行自動依序調 LightGBM 重要參數，懶人包。

### 14.4 條件參數（不同模型不同參數）

```python
def objective(trial):
    model_type = trial.suggest_categorical("model", ["lgb", "xgb", "ridge"])
    if model_type == "lgb":
        nl = trial.suggest_int("lgb_num_leaves", 16, 256)
        ...
    elif model_type == "xgb":
        md = trial.suggest_int("xgb_max_depth", 3, 10)
        ...
    else:
        alpha = trial.suggest_float("ridge_alpha", 1e-3, 100, log=True)
```

### 14.5 多機／多進程平行

```bash
# 1. 建一個共用資料庫（正式多機用 PostgreSQL/MySQL；連線字串放環境變數）
export OPTUNA_STORAGE="sqlite:///tests/optuna.db"

# 2. 開 4 個終端機各跑同一支程式，會自動分工
python tune_model.py &
python tune_model.py &
python tune_model.py &
python tune_model.py &
```

```python
import os
study = optuna.create_study(study_name="qlib_lgb",
                            storage=os.environ["OPTUNA_STORAGE"],
                            load_if_exists=True, direction="maximize")
```

> 資料庫密碼不要寫進程式或指令，用環境變數。SQLite 不適合太多進程同時寫，超過 4~8 個改用 PostgreSQL。

### 14.6 視覺化全套

```python
from optuna.visualization import (plot_optimization_history, plot_param_importances,
                                  plot_contour, plot_slice, plot_parallel_coordinate,
                                  plot_pareto_front)
plot_optimization_history(study).show()      # 分數隨 trial 進步曲線
plot_param_importances(study).show()         # 哪個參數最重要
plot_contour(study, params=["topk", "n_drop"]).show()   # 看是「高原」還是「尖峰」
plot_slice(study).show()                     # 每個參數 vs 分數
plot_pareto_front(study).show()              # 多目標專用
```

### 14.7 拿結果

```python
df = study.trials_dataframe()      # 所有 trial 變成 DataFrame，好分析
df.to_csv("tests/trials.csv")
best = study.best_trial
print(best.number, best.value, best.params, best.user_attrs)

# 在 objective 裡可以多記東西
trial.set_user_attr("valid_mdd", mdd)
trial.set_user_attr("n_trades", n)
```

---

## 15. 其他相關工具

> 安裝前確認是官方 PyPI 套件、維護狀態正常；下表「維護狀態」為撰寫時概況，使用前請自行到 GitHub 確認。

### 15.1 超參數 / 策略參數優化（Optuna 的替代或互補）

#### Hyperopt — 老牌 TPE

白話：Optuna 的前輩，同樣用 TPE，但寫法是「先定義搜尋空間字典」。

```python
from hyperopt import fmin, tpe, hp, Trials, STATUS_OK

space = {
    "fast": hp.quniform("fast", 2, 50, 1),
    "slow": hp.quniform("slow", 10, 200, 1),
}
def objective(p):
    s = backtest_ma(int(p["fast"]), int(p["slow"]), close)
    return {"loss": -s, "status": STATUS_OK}      # hyperopt 只會「最小化」

trials = Trials()
best = fmin(objective, space, algo=tpe.suggest, max_evals=200, trials=trials)
```

| 對比 Optuna | Hyperopt |
|---|---|
| 搜尋空間 | 事先定義（不能 if/else 動態） |
| 剪枝、Dashboard | 沒有 |
| 維護 | 更新較少 |
| 結論 | 新專案用 Optuna；舊專案已用 Hyperopt 不必硬換 |

#### scikit-optimize (skopt) — 高斯過程貝氏優化

白話：用一條「平滑曲線」猜分數長相，適合**每次評估很貴、只能試 30~50 次**。

```python
from skopt import gp_minimize
from skopt.space import Integer

res = gp_minimize(lambda x: -backtest_ma(x[0], x[1], close),
                  [Integer(2, 50), Integer(10, 200)],
                  n_calls=50, random_state=0)
print(res.x, -res.fun)
```

> 近年維護不活躍，新版 numpy 可能相容性有問題；Optuna 的 `GPSampler` 可替代。

#### Ray Tune — 大規模分散式調參

白話：一堆機器/GPU 一起調參的「調度中心」，底層可以掛 Optuna、HyperOpt 當出題者。

```python
from ray import tune
from ray.tune.search.optuna import OptunaSearch

def trainable(config):
    s = backtest_ma(config["fast"], config["slow"], close)
    tune.report({"sharpe": s})

tuner = tune.Tuner(
    trainable,
    param_space={"fast": tune.randint(2, 50), "slow": tune.randint(10, 200)},
    tune_config=tune.TuneConfig(search_alg=OptunaSearch(), metric="sharpe",
                                mode="max", num_samples=200),
)
results = tuner.fit()
print(results.get_best_result().config)
```

適合：深度學習模型（Qlib 的 GRU/Transformer）多 GPU 調參；單機調 LightGBM 用 Optuna 就夠。

#### Nevergrad（Meta）— 無梯度優化大全

白話：裡面有幾十種「不用微分」的優化法（CMA-ES、差分演化、PSO…），還有 `NGOpt` 會自動幫你挑演算法。

```python
import nevergrad as ng

param = ng.p.Instrumentation(fast=ng.p.Scalar(lower=2, upper=50).set_integer_casting(),
                             slow=ng.p.Scalar(lower=10, upper=200).set_integer_casting())
opt = ng.optimizers.NGOpt(parametrization=param, budget=200)
rec = opt.minimize(lambda fast, slow: -backtest_ma(fast, slow, close))
print(rec.kwargs)
```

#### FLAML（Microsoft）— 省錢的 AutoML

白話：給它時間預算（例如 60 秒），它自己挑模型+調參，偏好先試便宜的組合。

```python
from flaml import AutoML
automl = AutoML()
automl.fit(X_train, y_train, task="regression", time_budget=120,
           estimator_list=["lgbm", "xgboost"])
print(automl.best_config)
```

### 15.2 演化計算（DEAP 的替代或互補）

#### pymoo — 多目標優化專門

白話：專攻「同時要好幾個目標」，NSGA-II/III、MOEA/D 都有，寫法比 DEAP 結構化，內建畫 Pareto 圖。

```python
import numpy as np
from pymoo.core.problem import ElementwiseProblem
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.optimize import minimize

class MAProblem(ElementwiseProblem):
    def __init__(self):
        super().__init__(n_var=2, n_obj=2, xl=[2, 10], xu=[50, 200])
    def _evaluate(self, x, out, *args, **kwargs):
        f, s = int(x[0]), int(x[1])
        out["F"] = [-sharpe(f, s), max_dd(f, s)]   # pymoo 全部「最小化」

res = minimize(MAProblem(), NSGA2(pop_size=60), ("n_gen", 40), seed=1, verbose=True)
print(res.X, res.F)           # Pareto 解與對應目標值
```

| | DEAP | pymoo |
|---|---|---|
| 彈性 | 極高（積木自己拼） | 中（框架固定） |
| 多目標 | 有 | 更完整、更多指標（HV、IGD） |
| GP 公式 | 有 | 沒有 |
| 上手 | 較難 | 較易 |

#### PyGAD — 最簡單的遺傳演算法

白話：GA 的「傻瓜相機」，幾行設定就跑，適合快速試。

```python
import pygad

def fitness(ga, solution, idx):
    return backtest_ma(int(solution[0]), int(solution[1]), close)

ga = pygad.GA(num_generations=30, num_parents_mating=10, sol_per_pop=50,
              num_genes=2, fitness_func=fitness, gene_type=int,
              gene_space=[range(2, 51), range(10, 201)])
ga.run()
print(ga.best_solution())
```

#### EvoTorch / evosax — GPU 加速演化

白話：族群評估放 GPU，大量平行；適合神經網路權重演化或超大族群。量化日常研究通常用不到。

### 15.3 自動挖因子（DEAP GP 的替代或互補）

#### gplearn — sklearn 風格的符號回歸

白話：DEAP GP 的「懶人版」，`fit` 一下就吐公式；可自訂 fitness 改成 IC。

```python
from gplearn.genetic import SymbolicTransformer

st = SymbolicTransformer(
    generations=20, population_size=1000, hall_of_fame=100, n_components=10,
    function_set=["add", "sub", "mul", "div", "sqrt", "log", "abs", "neg"],
    metric="spearman",          # 直接用 Rank 相關當目標
    parsimony_coefficient=0.0005,  # 長度懲罰
    random_state=0,
)
st.fit(X_train, y_train)        # X: 每列一個 (日期,股票)，欄是基礎特徵
for prog in st._best_programs:
    print(prog)
```

> 限制：內建函數都是「同一列」運算，沒有時間序列（rolling、Ref），要時序運算需自己先把特徵算好放進 X，或用 `make_function` 自訂；這也是很多人改用 DEAP 的原因。維護較不活躍。

#### PySR — 高效能符號回歸

白話：後端用 Julia，速度快、找到的公式通常較簡潔，會給「複雜度 vs 誤差」的一整排公式讓你挑。

```python
from pysr import PySRRegressor
m = PySRRegressor(niterations=40, binary_operators=["+", "-", "*", "/"],
                  unary_operators=["log", "abs"], maxsize=20)
m.fit(X_train, y_train)
print(m.equations_)              # 各複雜度的最佳公式
```

> 第一次執行會自動下載安裝 Julia 執行環境，公司環境請先確認允許。

#### Qlib RD-Agent（Microsoft）— 用 LLM 自動提因子

白話：讓大型語言模型讀論文/想點子 → 自動寫因子程式 → 丟 Qlib 回測 → 根據結果再改，循環迭代。和 GP 的「隨機拼公式」不同，產出的因子較有經濟意義。需要 LLM API key（用環境變數設定）且會把資料描述送到 LLM 服務，公司內使用前要確認資料外送政策。

### 15.4 因子分析與回測

| 工具 | 白話 | 什麼時候用 |
|---|---|---|
| **Alphalens**（建議用社群維護的 `alphalens-reloaded`） | 單因子體檢報告：IC、分層報酬、換手率 | DEAP 挖到因子後，快速看是不是真的有用 |
| **vectorbt** | 向量化回測，幾萬組參數一次算完 | 簡單策略參數掃描；可當 Optuna/DEAP 的評分函式（極快） |
| **Backtrader** | 事件驅動回測，逐 bar 模擬 | 複雜下單邏輯、停損停利；速度慢 |
| **Qlib backtest** | 組合層級回測（多股票、TopK 輪動） | 截面選股模型 |
| **QuantStats** | 把報酬序列變成漂亮績效報告（HTML） | 回測完產報告給別人看 |
| **MLflow** | 實驗紀錄（Qlib 內建就是它） | 管理成百上千次實驗 |

Alphalens 範例：

```python
import alphalens as al   # pip install alphalens-reloaded

factor_data = al.utils.get_clean_factor_and_forward_returns(
    factor=my_factor_series,     # MultiIndex (date, asset)
    prices=price_df,             # index=date, columns=asset
    quantiles=5, periods=(1, 5, 10),
)
al.tears.create_full_tear_sheet(factor_data)
```

vectorbt 範例（一次掃完所有均線組合）：

```python
import numpy as np
import vectorbt as vbt
fast_ma, slow_ma = vbt.MA.run_combs(close, window=np.arange(2, 101), r=2,   # 要 ndarray，不能傳 range
                                    short_names=["fast", "slow"])
entries = fast_ma.ma_crossed_above(slow_ma)
exits   = fast_ma.ma_crossed_below(slow_ma)
pf = vbt.Portfolio.from_signals(close, entries, exits, fees=0.001,
                                freq="1D")   # index 是營業日(B)或沒 freq 時必加，否則算 Sharpe 報錯
print(pf.sharpe_ratio().sort_values(ascending=False).head(10))
```

> 實測：4,851 組均線組合 × 2,000 天，約 11 秒跑完。

QuantStats 範例：

```python
import quantstats as qs
qs.reports.html(strategy_returns, benchmark=bench_returns, output="tests/report.html")
# Linux 沒裝 Arial 會一直印 "findfont: Font family 'Arial' not found"，不影響報告產出
```

---

## 16. 工具總表

| 你想做的事 | 首選 | 備選 |
|---|---|---|
| 資料管理 + 因子 + ML 模型 + 選股回測一條龍 | **Qlib** | — |
| 調 ML 超參數 | **Optuna** | FLAML、Hyperopt |
| 調策略參數（評估便宜） | **Optuna** / vectorbt 暴力掃 | Nevergrad |
| 調參數（評估很貴，只能試幾十次） | Optuna `GPSampler` | scikit-optimize |
| 多 GPU / 多機大規模調參 | **Ray Tune** + Optuna | Optuna + PostgreSQL |
| 多目標（報酬 vs 回撤） | **Optuna NSGA-II** / **pymoo** | DEAP `selNSGA2` |
| 挖因子公式（要時序運算子） | **DEAP GP** | PySR、自訂 gplearn |
| 挖因子（快速試、截面特徵） | gplearn | PySR |
| LLM 輔助產生因子 | RD-Agent | — |
| 因子篩選（從 158 個挑子集） | **DEAP GA**（0/1 開關） | Optuna `suggest_categorical` 逐一開關 |
| 單因子有效性檢查 | **Alphalens** | Qlib `SigAnaRecord` |
| 複雜下單邏輯回測 | Backtrader | Qlib 自訂 Strategy |
| 產績效報告 | QuantStats | Qlib `report_graph` |
| 實驗紀錄 | MLflow（Qlib 內建） | Optuna Dashboard |

### 最推薦的入門組合

```
Qlib（主框架）
 ├─ DEAP GP        → 挖因子
 ├─ Alphalens      → 檢查因子
 ├─ Optuna         → 調模型 & 策略參數
 └─ QuantStats     → 出報告
```

---

## 參考資源

- Qlib：https://github.com/microsoft/qlib ／ 文件 https://qlib.readthedocs.io
- DEAP：https://github.com/DEAP/deap ／ 文件 https://deap.readthedocs.io
- Optuna：https://github.com/optuna/optuna ／ 文件 https://optuna.readthedocs.io
- Qlib 內建模型 benchmark YAML：`qlib/examples/benchmarks/`
- RD-Agent：https://github.com/microsoft/RD-Agent
- pymoo：https://pymoo.org ／ PyGAD：https://pygad.readthedocs.io
- gplearn：https://gplearn.readthedocs.io ／ PySR：https://github.com/MilesCranmer/PySR
- Ray Tune：https://docs.ray.io/en/latest/tune ／ Nevergrad：https://github.com/facebookresearch/nevergrad
- Alphalens-reloaded：https://github.com/stefan-jansen/alphalens-reloaded
- vectorbt：https://github.com/polakowski/vectorbt ／ QuantStats：https://github.com/ranaroussi/quantstats
