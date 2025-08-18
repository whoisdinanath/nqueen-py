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

    def generate_fallback_steps(self):
        """Generate some fallback steps for visualization if GA fails"""
        steps = []
        # Generate a few random permutations as steps
        for i in range(min(10, 20)):
            step = list(range(self.n))
            random.shuffle(step)
            steps.append(step)
        return steps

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
        
        try:
            # Run the genetic algorithm with step tracking
            best = genetic.get_best(
                fnGetFitness, 
                2 * self.n,  # target length (row, col pairs)
                optimalFitness, 
                geneset, 
                fnDisplay,
                maxSeconds=8  # Limit time for step mode
            )
            
            # Ensure we have a final solution
            if best and best.Fitness.Total == 0:
                final_solution = self.convert_genes_to_solution(best.Genes)
                if final_solution not in self.steps:
                    self.steps.append(final_solution)
                self.solution_found = True
        except Exception as e:
            print(f"GA failed: {e}")
        
        # If we have no steps, generate fallback steps
        if not self.steps:
            self.steps = self.generate_fallback_steps()
        
        return self.steps[-1] if self.steps else list(range(self.n)), self.steps
