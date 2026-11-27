import operator, random
import numpy as np
import pandas as pd
from deap import base, creator, tools, gp, algorithms
from common import make_panel

panel = make_panel()

def protected_div(a, b): return a / b.replace(0, np.nan)
def ts_mean(x, n):  return x.rolling(n, min_periods=n).mean()
def ts_std(x, n):   return x.rolling(n, min_periods=n).std()
def ts_delta(x, n): return x - x.shift(n)
def ts_rank(x, n):  return x.rolling(n, min_periods=n).rank(pct=True)
def cs_rank(x):     return x.rank(axis=1, pct=True)

pset = gp.PrimitiveSetTyped("MAIN", [pd.DataFrame] * 5, pd.DataFrame)
pset.renameArguments(ARG0="open", ARG1="high", ARG2="low", ARG3="close", ARG4="volume")
pset.addPrimitive(operator.add, [pd.DataFrame, pd.DataFrame], pd.DataFrame)
pset.addPrimitive(operator.sub, [pd.DataFrame, pd.DataFrame], pd.DataFrame)
pset.addPrimitive(operator.mul, [pd.DataFrame, pd.DataFrame], pd.DataFrame)
pset.addPrimitive(protected_div, [pd.DataFrame, pd.DataFrame], pd.DataFrame)
pset.addPrimitive(cs_rank, [pd.DataFrame], pd.DataFrame)
for fn in (ts_mean, ts_std, ts_delta, ts_rank):
    pset.addPrimitive(fn, [pd.DataFrame, int], pd.DataFrame)
for w in (3, 5, 10, 20):
    pset.addTerminal(w, int)

def id_int(n): return n
pset.addPrimitive(id_int, [int], int)   # 強型別 GP 必備：讓 int 分支也有運算子可長

def rank_ic(factor, label):
    return factor.rank(axis=1).corrwith(label.rank(axis=1), axis=1).mean()

creator.create("FitnessMax", base.Fitness, weights=(1.0,))
creator.create("Individual", gp.PrimitiveTree, fitness=creator.FitnessMax)
toolbox = base.Toolbox()
toolbox.register("expr", gp.genHalfAndHalf, pset=pset, min_=1, max_=3)
toolbox.register("individual", tools.initIterate, creator.Individual, toolbox.expr)
toolbox.register("population", tools.initRepeat, list, toolbox.individual)
toolbox.register("compile", gp.compile, pset=pset)

def evaluate(ind):
    try:
        func = toolbox.compile(expr=ind)
        fac = func(panel["open"], panel["high"], panel["low"], panel["close"], panel["volume"])
        fac = fac.replace([np.inf, -np.inf], np.nan)
        ic = rank_ic(fac, panel["label"])
        if np.isnan(ic):
            return (-1.0,)
        return (abs(ic) - 0.001 * len(ind),)
    except Exception:
        return (-1.0,)

toolbox.register("evaluate", evaluate)
toolbox.register("select", tools.selTournament, tournsize=3)
toolbox.register("mate", gp.cxOnePoint)
toolbox.register("expr_mut", gp.genFull, min_=0, max_=2)
toolbox.register("mutate", gp.mutUniform, expr=toolbox.expr_mut, pset=pset)
toolbox.decorate("mate",   gp.staticLimit(key=operator.attrgetter("height"), max_value=6))
toolbox.decorate("mutate", gp.staticLimit(key=operator.attrgetter("height"), max_value=6))

random.seed(0)
pop = toolbox.population(n=40)
hof = tools.HallOfFame(5)
algorithms.eaSimple(pop, toolbox, cxpb=0.5, mutpb=0.2, ngen=3, halloffame=hof, verbose=False)
n_err = sum(1 for ind in pop if ind.fitness.values[0] == -1.0)
print("無效個體數:", n_err, "/", len(pop))
for ind in hof[:3]:
    print(round(ind.fitness.values[0], 4), str(ind))
