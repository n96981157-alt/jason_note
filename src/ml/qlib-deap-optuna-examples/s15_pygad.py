import pygad
from common import close, backtest_ma
def fitness(ga, solution, idx):
    return backtest_ma(int(solution[0]), int(solution[1]), close)
ga = pygad.GA(num_generations=10, num_parents_mating=10, sol_per_pop=30, num_genes=2,
              fitness_func=fitness, gene_type=int, gene_space=[range(2, 51), range(10, 201)], suppress_warnings=True)
ga.run()
print(ga.best_solution())
