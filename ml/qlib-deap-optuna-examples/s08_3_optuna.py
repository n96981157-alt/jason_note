import optuna
from common import close, backtest_ma
optuna.logging.set_verbosity(optuna.logging.WARNING)

def objective(trial):
    fast = trial.suggest_int("fast", 2, 50)
    slow = trial.suggest_int("slow", 10, 200)
    if fast >= slow:
        raise optuna.TrialPruned()
    return backtest_ma(fast, slow, close)

study = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=42))
study.optimize(objective, n_trials=60, n_jobs=1)
print(study.best_params, round(study.best_value, 3))
# 8.4 suggest 寫法
def obj2(trial):
    trial.suggest_int("num_leaves", 16, 256)
    trial.suggest_int("topk", 10, 100, step=10)
    trial.suggest_float("lr", 1e-3, 0.3, log=True)
    trial.suggest_float("stop_loss", 0.01, 0.1)
    trial.suggest_categorical("loss", ["mse", "huber"])
    return 0.0
s2 = optuna.create_study(); s2.enqueue_trial({"num_leaves": 32}); s2.optimize(obj2, n_trials=3)
print("8.4 ok, enqueue 生效:", s2.trials[0].params["num_leaves"] == 32)
