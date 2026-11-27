import qlib
from qlib.constant import REG_CN
from qlib.utils import init_instance_by_config
from qlib.workflow import R
from qlib.workflow.record_temp import SignalRecord, SigAnaRecord, PortAnaRecord
from qcfg import PROVIDER, task, port_analysis_config
import os
qlib.init(provider_uri=PROVIDER, region=REG_CN, exp_manager={"class": "MLflowExpManager",
    "module_path": "qlib.workflow.expm", "kwargs": {"uri": "sqlite:///" + os.path.abspath("out/mlflow.db"), "default_exp_name": "Experiment"}})
model = init_instance_by_config(task["model"])
dataset = init_instance_by_config(task["dataset"])
with R.start(experiment_name="lgb_demo"):
    model.fit(dataset)
    R.save_objects(trained_model=model)
    rec = R.get_recorder()
    SignalRecord(model, dataset, rec).generate()
    SigAnaRecord(rec).generate()
    PortAnaRecord(rec, port_analysis_config).generate()
    rid = rec.id
# 3.3
rec = R.get_recorder(recorder_id=rid, experiment_name="lgb_demo")
print("objects:", rec.list_artifacts())
pred = rec.load_object("pred.pkl")
ic = rec.load_object("sig_analysis/ic.pkl")
report = rec.load_object("portfolio_analysis/report_normal_1day.pkl")
analysis = rec.load_object("portfolio_analysis/port_analysis_1day.pkl")
print(pred.head()); print("IC mean:", ic.mean()); print(analysis)
