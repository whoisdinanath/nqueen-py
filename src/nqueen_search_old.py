import random
import datetime
from src.new_ga_krishna import genetic


class Fitness:
    def __init__(self, total):
        self.Total = total

    def __gt__(self, other):
        return self.Total < other.Total

    def __str__(self):
        return "{}".format(self.Total)


class Board:
    def __init__(self, genes, size):
        board = [["."] * size for _ in range(size)]
        for index in range(0, len(genes), 2):
            row = genes[index]
            column = genes[index + 1]
            board[column][row] = "Q"
        self._board = board

    def get(self, row, column):
        return self._board[column][row]

    def print(self):
        # 0,0 prints in bottom left corner
        for i in reversed(range(len(self._board))):
            print(" ".join(self._board[i]))


def get_fitness(genes, size):
    board = Board(genes, size)
    rowsWithQueens = set()
    colsWithQueens = set()
    northEastDiagonalsWithQueens = set()
    southEastDiagonalsWithQueens = set()
    for row in range(size):
        for col in range(size):
            if board.get(row, col) == "Q":
                rowsWithQueens.add(row)
                colsWithQueens.add(col)
                northEastDiagonalsWithQueens.add(row + col)
                southEastDiagonalsWithQueens.add(size - 1 - row + col)
    total = (
        size
        - len(rowsWithQueens)
        + size
        - len(colsWithQueens)
        + size
        - len(northEastDiagonalsWithQueens)
        + size
        - len(southEastDiagonalsWithQueens)
    )
    return Fitness(total)


class NQueenSearch:
    def __init__(self, N, population_size=1000, max_generations=10000, max_stagnant=500, mutation_rate=0.05, **kwargs):
        self.n = N
        self.population_size = population_size
        self.max_generations = max_generations
        self.max_stagnant = max_stagnant
        self.mutation_rate = mutation_rate
        self.steps = []  # Store intermediate steps for visualization
        self.solution_found = False

    def convert_genes_to_solution(self, genes):
        """Convert genetic algorithm genes format to standard N-Queen solution"""
        solution = [0] * self.n
        for i in range(0, len(genes), 2):
            row = genes[i]
            col = genes[i + 1]
            solution[row] = col
        return solution

    def run(self):
        """Run genetic algorithm and collect steps for visualization"""
        geneset = [i for i in range(self.n)]
        self.steps = []
        step_count = 0
        max_steps = 20  # Limit steps for visualization
        
        def fnDisplay(candidate):
            nonlocal step_count
            if step_count < max_steps:
                # Convert genes to standard N-Queen format for visualization
                solution = self.convert_genes_to_solution(candidate.Genes)
                self.steps.append(solution)
                step_count += 1

        def fnGetFitness(genes):
            return get_fitness(genes, self.n)

        optimalFitness = Fitness(0)
        
        # Run the genetic algorithm with step tracking
        best = genetic.get_best(
            fnGetFitness, 
            2 * self.n,  # target length (row, col pairs)
            optimalFitness, 
            geneset, 
            fnDisplay,
            maxSeconds=10  # Limit time for step mode
        )
        
        # Ensure we have a final solution
        if best and best.Fitness.Total == 0:
            final_solution = self.convert_genes_to_solution(best.Genes)
            if final_solution not in self.steps:
                self.steps.append(final_solution)
            self.solution_found = True
        elif self.steps:
            # If we didn't find optimal but have steps, use the last one
            best_solution = self.steps[-1]
        else:
            # Generate a random solution as fallback
            self.steps.append(list(range(self.n)))
        
        return self.steps[-1] if self.steps else list(range(self.n)), self.steps
            s, e = start[i], end[i]
            p1, p2 = parents[i, 0], parents[i, 1]
            segment = p1[s:e]
            offspring[i, s:e] = segment
            used = torch.zeros(n, dtype=torch.bool, device=self.device)
            used[segment] = True

            fill_pos = torch.cat([torch.arange(0, s), torch.arange(e, n)])
            fill_vals = p2[~used[p2]]

            offspring[i, fill_pos] = fill_vals

        return offspring

    def mutate(self, population):
        """Vectorized swap mutation for valid permutations"""
        pop_size, n = population.shape
        mutation_mask = torch.rand(pop_size, device=self.device) < self.mutation_rate
        idx = torch.arange(pop_size, device=self.device)[mutation_mask]
        if len(idx) == 0:
            return population

        i = torch.randint(0, n, (len(idx),), device=self.device)
        j = torch.randint(0, n, (len(idx),), device=self.device)

        pop_mut = population.clone()
        for k in range(len(idx)):
            a, b = i[k].item(), j[k].item()
            pop_idx = idx[k].item()
            pop_mut[pop_idx, a], pop_mut[pop_idx, b] = pop_mut[pop_idx, b], pop_mut[pop_idx, a]

        return pop_mut

    def run(self):
        population = self.generate_population()
        best_fitness = 0
        best = None
        stagnant = 0

        for gen in range(self.max_generations):
            fitness_tensor = self.fitness(population)
            best_idx = fitness_tensor.argmax().item()
            best_gen = population[best_idx].tolist()
            best_fit = fitness_tensor[best_idx].item()
            self.intermediate_steps.append(best_gen)

            if best_fit > best_fitness:
                best_fitness = best_fit
                best = best_gen
                stagnant = 0
            else:
                stagnant += 1

            if best_fitness == self.max_fitness or stagnant >= self.max_stagnant:
                self.solution_found = (best_fitness == self.max_fitness)
                break

            # Evolve population
            parents = self.selection(population, fitness_tensor)
            offspring = self.crossover(parents)
            population = self.mutate(offspring)

        return best, self.intermediate_steps
