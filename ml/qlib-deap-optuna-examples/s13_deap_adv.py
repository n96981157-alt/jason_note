import random, pickle, os
import numpy as np
from deap import base, creator, tools, algorithms
from common import close, backtest_ma, sharpe, max_dd

random.seed(0)
if not hasattr(creator, "FitnessMax"):
    creator.create("FitnessMax", base.Fitness, weights=(1.0,))
creator.create("Individual", list, fitness=creator.FitnessMax)
toolbox = base.Toolbox()
toolbox.register("fast", random.randint, 2, 50)
toolbox.register("slow", random.randint, 10, 200)
toolbox.register("individual", tools.initCycle, creator.Individual, (toolbox.fast, toolbox.slow), n=1)
toolbox.register("population", tools.initRepeat, list, toolbox.individual)
toolbox.register("evaluate", lambda ind: (backtest_ma(ind[0], ind[1], close),))
toolbox.register("mate", tools.cxUniform, indpb=0.5)
toolbox.register("mutate", tools.mutUniformInt, low=[2, 10], up=[50, 200], indpb=0.3)
toolbox.register("select", tools.selTournament, tournsize=3)
stats = tools.Statistics(lambda ind: ind.fitness.values[0]); stats.register("max", np.max)

# 13.1
pop = toolbox.population(n=30); hof = tools.HallOfFame(3)
pop, log = algorithms.eaMuPlusLambda(pop, toolbox, mu=30, lambda_=60, cxpb=0.6, mutpb=0.3,
                                     ngen=5, stats=stats, halloffame=hof, verbose=False)
print("13.1 eaMuPlusLambda:", hof[0], round(hof[0].fitness.values[0], 3))

# 13.3 NSGA-II
creator.create("FitnessMulti", base.Fitness, weights=(1.0, -1.0))
creator.create("IndMulti", list, fitness=creator.FitnessMulti)
tb2 = base.Toolbox()
tb2.register("individual", tools.initCycle, creator.IndMulti, (toolbox.fast, toolbox.slow), n=1)
tb2.register("population", tools.initRepeat, list, tb2.individual)
tb2.register("evaluate", lambda ind: (sharpe(ind[0], ind[1]), max_dd(ind[0], ind[1])))
tb2.register("mate", tools.cxUniform, indpb=0.5)
tb2.register("mutate", tools.mutUniformInt, low=[2, 10], up=[50, 200], indpb=0.3)
tb2.register("select", tools.selNSGA2)
pop = tb2.population(n=30); pareto = tools.ParetoFront()
algorithms.eaMuPlusLambda(pop, tb2, mu=30, lambda_=30, cxpb=0.6, mutpb=0.3, ngen=5,
                          halloffame=pareto, verbose=False)
print("13.3 Pareto 解數:", len(pareto), "例:", list(pareto[0]), [round(v, 3) for v in pareto[0].fitness.values])

# 13.4 0/1 開關
N = 20
tb3 = base.Toolbox()
tb3.register("bit", random.randint, 0, 1)
tb3.register("individual", tools.initRepeat, creator.Individual, tb3.bit, N)
tb3.register("population", tools.initRepeat, list, tb3.individual)
tb3.register("mutate", tools.mutFlipBit, indpb=0.02)
tb3.register("mate", tools.cxTwoPoint)
tb3.register("select", tools.selTournament, tournsize=3)
good = set(range(5))
tb3.register("evaluate", lambda ind: (sum(1 for i, b in enumerate(ind) if b and i in good) - 0.3 * sum(ind),))
p3 = tb3.population(n=40); h3 = tools.HallOfFame(1)
algorithms.eaSimple(p3, tb3, cxpb=0.6, mutpb=0.3, ngen=15, halloffame=h3, verbose=False)
print("13.4 選中因子 idx:", [i for i, b in enumerate(h3[0]) if b])

# 13.5 checkpoint 迴圈
os.makedirs("out", exist_ok=True)
pop = toolbox.population(n=20); hof = tools.HallOfFame(1)
for ind in pop: ind.fitness.values = toolbox.evaluate(ind)
for gen in range(0, 6):
    offspring = algorithms.varAnd(pop, toolbox, cxpb=0.5, mutpb=0.2)
    invalid = [ind for ind in offspring if not ind.fitness.valid]
    for ind, fit in zip(invalid, toolbox.map(toolbox.evaluate, invalid)):
        ind.fitness.values = fit
    pop = toolbox.select(offspring + pop, k=len(pop))
    hof.update(pop)
    if gen % 5 == 0:
        with open("out/ckpt.pkl", "wb") as f:
            pickle.dump(dict(pop=pop, gen=gen, hof=hof, rnd=random.getstate()), f)
with open("out/ckpt.pkl", "rb") as f:
    ck = pickle.load(f)
print("13.5 checkpoint 載回 gen:", ck["gen"], "pop:", len(ck["pop"]))
