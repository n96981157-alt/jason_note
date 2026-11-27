import os
PROVIDER = os.path.abspath(os.path.join(os.path.dirname(__file__), ".work", "qdata", "qlib"))
handler_kwargs = {"start_time": "2014-01-01", "end_time": "2020-12-31",
                  "fit_start_time": "2014-01-01", "fit_end_time": "2017-12-31", "instruments": "all"}
segments = {"train": ("2014-01-01", "2017-12-31"), "valid": ("2018-01-01", "2018-12-31"),
            "test": ("2019-01-01", "2020-12-31")}
task = {
    "model": {"class": "LGBModel", "module_path": "qlib.contrib.model.gbdt",
              "kwargs": {"loss": "mse", "learning_rate": 0.05, "num_leaves": 64, "num_threads": 8}},
    "dataset": {"class": "DatasetH", "module_path": "qlib.data.dataset",
                "kwargs": {"handler": {"class": "Alpha158", "module_path": "qlib.contrib.data.handler",
                                       "kwargs": handler_kwargs},
                           "segments": segments}},
}
port_analysis_config = {
    "strategy": {"class": "TopkDropoutStrategy", "module_path": "qlib.contrib.strategy",
                 "kwargs": {"signal": "<PRED>", "topk": 10, "n_drop": 2}},
    "backtest": {"start_time": "2019-01-01", "end_time": "2020-12-30", "account": 100000000,
                 "benchmark": "SH600000",
                 "exchange_kwargs": {"limit_threshold": 0.095, "deal_price": "close",
                                     "open_cost": 0.0005, "close_cost": 0.0015, "min_cost": 5}},
}
EXP_MANAGER = {"class": "MLflowExpManager", "module_path": "qlib.workflow.expm",
               "kwargs": {"uri": "sqlite:///" + os.path.abspath("out/mlflow.db"), "default_exp_name": "Experiment"}}
