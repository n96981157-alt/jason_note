from skopt import gp_minimize
from skopt.space import Integer
from common import close, backtest_ma
res = gp_minimize(lambda x: -backtest_ma(x[0], x[1], close), [Integer(2, 50), Integer(10, 200)], n_calls=20, random_state=0)
print(res.x, -res.fun)
