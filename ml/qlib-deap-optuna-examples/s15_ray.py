from ray import tune
from ray.tune.search.optuna import OptunaSearch
import ray
from common import close, backtest_ma
def trainable(config):
    s = backtest_ma(config["fast"], config["slow"], close)
    tune.report({"sharpe": s})
ray.init(num_cpus=4, include_dashboard=False, log_to_driver=False)
tuner = tune.Tuner(trainable,
    param_space={"fast": tune.randint(2, 50), "slow": tune.randint(10, 200)},
    tune_config=tune.TuneConfig(search_alg=OptunaSearch(), metric="sharpe", mode="max", num_samples=10))
results = tuner.fit()
print(results.get_best_result().config)
