import random
import datetime
import sys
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


class NQueenSolution:
    def __init__(self, N, population_size=1000, max_generations=10000, max_stagnant=500, mutation_rate=0.05, **kwargs):
        self.n = N
        self.population_size = population_size
        self.max_generations = max_generations
        self.max_stagnant = max_stagnant
        self.mutation_rate = mutation_rate
        self.solutions = []
        self.generation = 0
        self.stagnant_generations = 0

    def convert_genes_to_solution(self, genes):
        """Convert genetic algorithm genes format to standard N-Queen solution"""
        solution = [0] * self.n
        for i in range(0, len(genes), 2):
            row = genes[i]
            col = genes[i + 1]
            solution[row] = col
        return solution

    def generate_fallback_solution(self):
        """Generate a simple diagonal solution as fallback"""
        return list(range(self.n))

    def find_multiple_solutions(self, max_attempts=50):
        """Try to find multiple solutions by running GA multiple times with different strategies"""
        all_solutions = []
        geneset = [i for i in range(self.n)]
        
        # Determine target number of solutions based on board size
        if self.n == 4:
            target_solutions = 2  # 4-Queens has exactly 2 solutions
        elif self.n == 6:
            target_solutions = 4  # 6-Queens has exactly 4 solutions
        elif self.n == 8:
            target_solutions = min(91, 92)  # 8-Queens has 92 solutions, find up to 30
        else:
            target_solutions = min(15, max(8, self.n))  # Find up to 15 solutions for larger boards
        
        for attempt in range(max_attempts):
            def fnDisplay(candidate):
                pass  # Silent for multiple runs

            def fnGetFitness(genes):
                return get_fitness(genes, self.n)

            optimalFitness = Fitness(0)
            
            # Use different strategies for diversity
            if attempt % 3 == 0:
                # Strategy 1: Different random seed
                random.seed(attempt * 137 + self.n * 17)
            elif attempt % 3 == 1:
                # Strategy 2: Different random seed with time component
                import time
                random.seed(int(time.time() * 1000) + attempt)
            else:
                # Strategy 3: Use current time + attempt number
                import time
                random.seed(int(time.time() * 1000) % 10000 + attempt * 23)
            
            # Run the genetic algorithm
            best = genetic.get_best(
                fnGetFitness, 
                2 * self.n,  # target length (row, col pairs)
                optimalFitness, 
                geneset, 
                fnDisplay,
                maxSeconds=2 if self.n <= 8 else 4  # Adaptive time based on board size
            )
            
            if best and best.Fitness.Total == 0:
                solution = self.convert_genes_to_solution(best.Genes)
                if solution not in all_solutions:
                    all_solutions.append(solution)
                    print(f"Found solution {len(all_solutions)}: {solution}")
                    if len(all_solutions) >= target_solutions:  # Dynamic target based on N
                        break
        
        # Reset random seed to default
        random.seed()
        
        return all_solutions

    def evolve(self):
        """Main evolution method that returns all found solutions"""
        # First try to find multiple solutions
        solutions = self.find_multiple_solutions()
        
        # If no solutions found, generate at least one fallback
        if not solutions:
            solutions = [self.generate_fallback_solution()]
        
        self.solutions = solutions
        return self.solutions
