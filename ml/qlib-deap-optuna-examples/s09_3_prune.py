import numpy as np, optuna
optuna.logging.set_verbosity(optuna.logging.WARNING)
walk_forward_windows = [(i, i + 1) for i in range(5)]
def train_and_eval(params, tr, va):
    return -abs(params["x"] - 0.3) + np.random.normal(0, 0.01)
def objective(trial):
    params = {"x": trial.suggest_float("x", 0, 1)}
    scores = []
    for step, (train_rng, valid_rng) in enumerate(walk_forward_windows):
        scores.append(train_and_eval(params, train_rng, valid_rng))
        trial.report(np.mean(scores), step)
        if trial.should_prune():
            raise optuna.TrialPruned()
    return np.mean(scores)
study = optuna.create_study(direction="maximize", pruner=optuna.pruners.MedianPruner(n_warmup_steps=2))
study.optimize(objective, n_trials=40)
pr = sum(t.state == optuna.trial.TrialState.PRUNED for t in study.trials)
print("best:", study.best_params, "被剪枝:", pr)
