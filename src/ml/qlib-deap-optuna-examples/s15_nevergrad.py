import nevergrad as ng
from common import close, backtest_ma
param = ng.p.Instrumentation(fast=ng.p.Scalar(lower=2, upper=50).set_integer_casting(),
                             slow=ng.p.Scalar(lower=10, upper=200).set_integer_casting())
opt = ng.optimizers.NGOpt(parametrization=param, budget=60)
rec = opt.minimize(lambda fast, slow: -backtest_ma(fast, slow, close))
print(rec.kwargs)
