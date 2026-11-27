import optuna
import pandas as pd
import qlib
from qlib.constant import REG_CN
from qlib.utils import init_instance_by_config
from qlib.contrib.model.gbdt import LGBModel
from qlib.data.dataset.handler import DataHandlerLP
from qlib.backtest import backtest
from qlib.contrib.strategy import TopkDropoutStrategy
from qlib.contrib.evaluate import risk_analysis
from qcfg import PROVIDER, task, EXP_MANAGER
optuna.logging.set_verbosity(optuna.logging.WARNING)
qlib.init(provider_uri=PROVIDER, region=REG_CN, exp_manager=EXP_MANAGER)

dataset = init_instance_by_config(task["dataset"])
valid_label = dataset.prepare("valid", col_set="label", data_key=DataHandlerLP.DK_L)["LABEL0"]

def daily_ic(pred, label):
    df = pd.DataFrame({"pred": pred, "label": label}).dropna()
    return df.groupby(level="datetime").apply(lambda x: x["pred"].corr(x["label"], method="spearman")).mean()

def objective(trial):
    params = dict(loss="mse",
        learning_rate=trial.suggest_float("learning_rate", 0.01, 0.2, log=True),
        num_leaves=trial.suggest_int("num_leaves", 16, 256),
        max_depth=trial.suggest_int("max_depth", 4, 10),
        colsample_bytree=trial.suggest_float("colsample_bytree", 0.5, 1.0),
        subsample=trial.suggest_float("subsample", 0.5, 1.0),
        lambda_l1=trial.suggest_float("lambda_l1", 1e-3, 1000, log=True),
        lambda_l2=trial.suggest_float("lambda_l2", 1e-3, 1000, log=True),
        num_threads=8)
    model = LGBModel(**params)
    model.fit(dataset)
    pred = model.predict(dataset, segment="valid")
    return daily_ic(pred, valid_label)

study = optuna.create_study(direction="maximize", study_name="qlib_lgb",
    storage="sqlite:///out/optuna_qlib.db", load_if_exists=True, sampler=optuna.samplers.TPESampler(seed=42))
study.optimize(objective, n_trials=4)
print("9.1 best:", round(study.best_value, 4), study.best_params)

model = LGBModel(loss="mse", num_threads=8, **{k: v for k, v in study.best_params.items()})
model.fit(dataset)
pred_valid = model.predict(dataset, segment="valid")

def objective2(trial):
    topk = trial.suggest_int("topk", 5, 20, step=5)
    n_drop = trial.suggest_int("n_drop", 1, max(1, topk // 5))
    strategy = TopkDropoutStrategy(signal=pred_valid, topk=topk, n_drop=n_drop)
    portfolio_metric, _ = backtest(
        start_time="2018-01-01", end_time="2018-12-28", strategy=strategy,
        executor={"class": "SimulatorExecutor", "module_path": "qlib.backtest.executor",
                  "kwargs": {"time_per_step": "day", "generate_portfolio_metrics": True}},
        benchmark="SH600000", account=1e8,
        exchange_kwargs={"limit_threshold": 0.095, "deal_price": "close",
                         "open_cost": 0.0005, "close_cost": 0.0015, "min_cost": 5})
    report, _ = portfolio_metric["1day"]
    excess = report["return"] - report["bench"] - report["cost"]
    r = risk_analysis(excess)["risk"]
    return r["annualized_return"], abs(r["max_drawdown"])

s2 = optuna.create_study(directions=["maximize", "minimize"], sampler=optuna.samplers.NSGAIISampler(seed=42))
s2.optimize(objective2, n_trials=4)
for t in s2.best_trials:
    print("9.2", t.params, [round(v, 4) for v in t.values])
