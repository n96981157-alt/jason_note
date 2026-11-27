from hyperopt import fmin, tpe, hp, Trials, STATUS_OK
from common import close, backtest_ma
space = {"fast": hp.quniform("fast", 2, 50, 1), "slow": hp.quniform("slow", 10, 200, 1)}
def objective(p):
    s = backtest_ma(int(p["fast"]), int(p["slow"]), close)
    return {"loss": -s, "status": STATUS_OK}
trials = Trials()
best = fmin(objective, space, algo=tpe.suggest, max_evals=40, trials=trials, show_progressbar=False)
print(best)
