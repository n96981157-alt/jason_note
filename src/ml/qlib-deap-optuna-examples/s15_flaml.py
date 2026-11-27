from flaml import AutoML
from common import make_xy
X_train, y_train, X_valid, y_valid = make_xy()
automl = AutoML()
automl.fit(X_train, y_train, task="regression", time_budget=20, estimator_list=["lgbm", "xgboost"], verbose=0)
print(automl.best_estimator, automl.best_config)
