from pymoo.core.problem import ElementwiseProblem
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.optimize import minimize
from common import sharpe, max_dd
class MAProblem(ElementwiseProblem):
    def __init__(self):
        super().__init__(n_var=2, n_obj=2, xl=[2, 10], xu=[50, 200])
    def _evaluate(self, x, out, *args, **kwargs):
        f, s = int(x[0]), int(x[1])
        out["F"] = [-sharpe(f, s), max_dd(f, s)]
res = minimize(MAProblem(), NSGA2(pop_size=20), ("n_gen", 5), seed=1, verbose=False)
print(res.X[:3], res.F[:3])
