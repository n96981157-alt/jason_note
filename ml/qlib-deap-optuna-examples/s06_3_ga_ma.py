import random
import numpy as np
from deap import base, creator, tools, algorithms
from multiprocessing import Pool
from common import close, backtest_ma

creator.create("FitnessMax", base.Fitness, weights=(1.0,))
creator.create("Individual", list, fitness=creator.FitnessMax)
toolbox = base.Toolbox()
toolbox.register("fast", random.randint, 2, 50)
toolbox.register("slow", random.randint, 10, 200)
toolbox.register("individual", tools.initCycle, creator.Individual, (toolbox.fast, toolbox.slow), n=1)
toolbox.register("population", tools.initRepeat, list, toolbox.individual)

def evaluate(ind):
    return (backtest_ma(ind[0], ind[1], close),)

toolbox.register("evaluate", evaluate)
toolbox.register("mate", tools.cxUniform, indpb=0.5)
toolbox.register("mutate", tools.mutUniformInt, low=[2, 10], up=[50, 200], indpb=0.3)
toolbox.register("select", tools.selTournament, tournsize=3)

if __name__ == "__main__":
    random.seed(0)
    pool = Pool(4)                       # 6.5 平行
    toolbox.register("map", pool.map)
    pop = toolbox.population(n=60)
    hof = tools.HallOfFame(5)
    stats = tools.Statistics(lambda ind: ind.fitness.values[0])
    stats.register("avg", np.mean); stats.register("max", np.max)
    pop, log = algorithms.eaSimple(pop, toolbox, cxpb=0.6, mutpb=0.3, ngen=10,
                                   stats=stats, halloffame=hof, verbose=False)
    print("最佳參數:", hof[0], "Sharpe:", round(hof[0].fitness.values[0], 3))
    pool.close()
