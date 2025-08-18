# File: 8queensTests.py


import datetime
import unittest
import genetic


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


def display(candidate, startTime, size):
    timeDiff = datetime.datetime.now() - startTime
    board = Board(candidate.Genes, size)
    board.print()
    print(
        "{}\t- {}\t{}".format(
            " ".join(map(str, candidate.Genes)), candidate.Fitness, timeDiff
        )
    )


class EightQueensTests(unittest.TestCase):
    def test(self, size=8):
        geneset = [i for i in range(size)]
        startTime = datetime.datetime.now()

        def fnDisplay(candidate):
            display(candidate, startTime, size)

        def fnGetFitness(genes):
            return get_fitness(genes, size)

        optimalFitness = Fitness(0)
        best = genetic.get_best(
            fnGetFitness, 2 * size, optimalFitness, geneset, fnDisplay
        )
        self.assertTrue(not optimalFitness > best.Fitness)

    def test_benchmark(self):
        genetic.Benchmark.run(lambda: self.test(20))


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


class Fitness:
    def __init__(self, total):
        self.Total = total

    def __gt__(self, other):
        return self.Total < other.Total

    def __str__(self):
        return "{}".format(self.Total)


if __name__ == "__main__":
    # Ask user for the size of the N-Queen puzzle
    while True:
        try:
            n = int(
                input(
                    "Enter the size of the N-Queen puzzle (e.g., 8, 10, 11, or any positive integer): "
                )
            )
            if n <= 0:
                print("Please enter a positive integer.")
                continue
            break
        except ValueError:
            print("Please enter a valid integer.")

    print(f"\nSolving {n}-Queen puzzle...")

    # Create test instance and run the specific size
    test_instance = EightQueensTests()
    test_instance.test(n)

    print(f"\n{n}-Queen puzzle solved successfully!")
