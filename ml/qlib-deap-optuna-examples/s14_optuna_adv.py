import os, optuna, lightgbm as lgb
from optuna.integration import LightGBMPruningCallback
from common import make_xy
optuna.logging.set_verbosity(optuna.logging.WARNING)
X_train, y_train, X_valid, y_valid = make_xy()

# 14.3
def objective(trial):
    params = {"objective": "regression", "metric": "l2", "verbosity": -1,
              "learning_rate": trial.suggest_float("lr", 0.01, 0.2, log=True),
              "num_leaves": trial.suggest_int("num_leaves", 16, 256)}
    dtrain = lgb.Dataset(X_train, y_train); dvalid = lgb.Dataset(X_valid, y_valid)
    model = lgb.train(params, dtrain, valid_sets=[dvalid],
                      callbacks=[LightGBMPruningCallback(trial, "l2"), lgb.early_stopping(50, verbose=False)])
    return model.best_score["valid_0"]["l2"]
study = optuna.create_study(direction="minimize", pruner=optuna.pruners.MedianPruner())
study.optimize(objective, n_trials=15)
print("14.3 best l2:", round(study.best_value, 4), study.best_params)

# 14.1 各 sampler 能建立
for s in [optuna.samplers.TPESampler(multivariate=True, seed=0), optuna.samplers.RandomSampler(seed=0),
          optuna.samplers.GridSampler({"x": [0.1, 0.5]}), optuna.samplers.CmaEsSampler(seed=0),
          optuna.samplers.NSGAIISampler(seed=0), optuna.samplers.NSGAIIISampler(seed=0),
          optuna.samplers.QMCSampler(seed=0), optuna.samplers.GPSampler(seed=0)]:
    st = optuna.create_study(sampler=s, directions=["minimize"] if "NSGA" not in type(s).__name__ else ["minimize", "minimize"])
    if "NSGA" in type(s).__name__:
        st.optimize(lambda t: (t.suggest_float("x", 0, 1), 1 - t.suggest_float("y", 0, 1)), n_trials=3)
    else:
        st.optimize(lambda t: (t.suggest_float("x", 0, 1) - 0.3) ** 2, n_trials=2 if "Grid" in type(s).__name__ else 4)
print("14.1 sampler 全部 OK")
for p in [optuna.pruners.MedianPruner(), optuna.pruners.PercentilePruner(25.0),
          optuna.pruners.SuccessiveHalvingPruner(), optuna.pruners.HyperbandPruner(), optuna.pruners.NopPruner()]:
    pass
print("14.2 pruner 全部可建立")

# 14.4 條件參數
def obj_c(trial):
    m = trial.suggest_categorical("model", ["lgb", "xgb", "ridge"])
    if m == "lgb": return trial.suggest_int("lgb_num_leaves", 16, 256) / 256
    if m == "xgb": return trial.suggest_int("xgb_max_depth", 3, 10) / 10
    return trial.suggest_float("ridge_alpha", 1e-3, 100, log=True) / 100
optuna.create_study().optimize(obj_c, n_trials=10); print("14.4 條件參數 OK")

# 14.5 storage
os.makedirs("out", exist_ok=True)
os.environ["OPTUNA_STORAGE"] = "sqlite:///out/optuna.db"
s = optuna.create_study(study_name="qlib_lgb", storage=os.environ["OPTUNA_STORAGE"], load_if_exists=True, direction="maximize")
s.optimize(lambda t: -(t.suggest_float("x", 0, 1) - 0.3) ** 2, n_trials=5)
s2 = optuna.create_study(study_name="qlib_lgb", storage=os.environ["OPTUNA_STORAGE"], load_if_exists=True, direction="maximize")
print("14.5 續跑讀回 trial 數:", len(s2.trials))

# 14.6 視覺化
from optuna.visualization import (plot_optimization_history, plot_param_importances, plot_contour,
                                  plot_slice, plot_parallel_coordinate, plot_pareto_front)
plot_optimization_history(study); plot_param_importances(study)
plot_contour(study, params=["lr", "num_leaves"]); plot_slice(study); plot_parallel_coordinate(study)
mo = optuna.create_study(directions=["maximize", "minimize"])
mo.optimize(lambda t: (t.suggest_float("a", 0, 1), t.suggest_float("b", 0, 1)), n_trials=5)
plot_pareto_front(mo)
print("14.6 視覺化 OK")

# 14.7
def obj_u(trial):
    x = trial.suggest_float("x", 0, 1)
    trial.set_user_attr("valid_mdd", 0.1); trial.set_user_attr("n_trades", 3)
    return x
st = optuna.create_study(); st.optimize(obj_u, n_trials=3)
df = st.trials_dataframe(); df.to_csv("out/trials.csv")
b = st.best_trial
print("14.7", b.number, round(b.value, 3), b.params, b.user_attrs)
