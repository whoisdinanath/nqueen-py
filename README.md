# Genetic Algorithm (GA) Implementation in NQueen-Py

## Overview
This documentation explains the architectural implementation of the Genetic Algorithm (GA) for solving the N-Queens problem in the `nqueen-py` project. It covers the main components, workflow, and code structure, providing a comprehensive guide for developers and contributors.

---

## Table of Contents
1. [Introduction](#introduction)
2. [GA Architecture](#ga-architecture)
3. [Key Modules & Files](#key-modules--files)
4. [GA Workflow](#ga-workflow)
5. [Class & Function Overview](#class--function-overview)
6. [Configuration](#configuration)
7. [Visualization](#visualization)
8. [Extending & Customizing](#extending--customizing)
9. [References](#references)

---

## Introduction
The Genetic Algorithm (GA) is a metaheuristic inspired by the process of natural selection. In this project, GA is used to find solutions to the N-Queens problem by evolving a population of candidate solutions over several generations.

---

## GA Architecture
The GA implementation is modular and follows a layered architecture:
- **Core Logic**: Implements the GA operators (selection, crossover, mutation, fitness evaluation).
- **Configuration**: Handles GA parameters and settings.
- **Visualization**: Provides graphical representation of solutions and steps.
- **Main Entrypoint**: Orchestrates the GA process and manages input/output.

### Architectural Layers
1. **src/nqueen_ga.py**: Main GA logic and orchestration.
2. **src/core/logic.py**: Core GA operators and fitness functions.
3. **src/core/config.py**: Configuration management for GA parameters.
4. **src/core/draw.py**: Visualization utilities for board and solutions.
5. **src/gui/**: GUI components for user interaction (optional).

---

## Key Modules & Files
- **src/nqueen_ga.py**: Implements the GA algorithm for N-Queens.
- **src/core/logic.py**: Contains selection, crossover, mutation, and fitness evaluation functions.
- **src/core/config.py**: Defines and loads GA configuration parameters.
- **src/core/draw.py**: Visualizes solutions and steps.
- **assets/**: Contains images and fonts for visualization.
- **output/**: Stores generated solutions and step images.

---

## GA Workflow
1. **Initialization**: Generate an initial population of candidate solutions (chromosomes).
2. **Fitness Evaluation**: Assess each chromosome based on the number of non-attacking queens.
3. **Selection**: Choose parent chromosomes for reproduction using a selection strategy (e.g., tournament, roulette wheel).
4. **Crossover**: Combine pairs of parents to produce offspring (new solutions).
5. **Mutation**: Randomly alter offspring to maintain genetic diversity.
6. **Replacement**: Form the next generation by selecting the best individuals.
7. **Termination**: Repeat steps 2-6 until a solution is found or a maximum number of generations is reached.
8. **Output**: Save solutions and visualize results.

---

## Chromosome Representation
A chromosome in the N-Queens GA is typically represented as a one-dimensional array (or list) of length N, where N is the number of queens (and the size of the board). Each index in the array corresponds to a column on the chessboard, and the value at each index represents the row position of the queen in that column.

**Example (for N=8):**
```
[0, 4, 7, 5, 2, 6, 1, 3]
```
- Column 0: Queen at row 0
- Column 1: Queen at row 4
- ...
- Column 7: Queen at row 3

This representation ensures that no two queens are in the same column, and the GA must evolve solutions that also avoid row and diagonal conflicts.

---

## Fitness Calculation
The fitness function evaluates how close a chromosome is to a valid solution (no attacking queens). The typical approach is:
- **Count the number of non-attacking pairs of queens.**
- Alternatively, **count the number of conflicts** (row and diagonal attacks) and use the negative value as fitness.

**Fitness Function Example:**
- For each pair of queens, check if they are on the same row or diagonal.
- The fewer the conflicts, the higher the fitness.
- A solution with zero conflicts is a valid N-Queens solution.

---

## GA Operators
### Selection
- **Purpose:** Choose parent chromosomes for reproduction.
- **Methods:**
  - Tournament selection
  - Roulette wheel selection
  - Rank selection
- **Implementation:** Select individuals based on fitness, favoring higher fitness.

### Crossover
- **Purpose:** Combine two parent chromosomes to produce offspring.
- **Methods:**
  - Single-point crossover
  - Uniform crossover
- **Implementation:** Swap segments of parent arrays to create new children, ensuring valid chromosome structure.

### Mutation
- **Purpose:** Introduce random changes to maintain genetic diversity.
- **Methods:**
  - Randomly change the row position of a queen in a column
- **Implementation:** With a small probability, alter one or more genes (queen positions) in a chromosome.

### Replacement
- **Purpose:** Form the next generation.
- **Methods:**
  - Elitism (carry forward best individuals)
  - Replace worst individuals
- **Implementation:** Select the best chromosomes from parents and offspring for the next generation.

---

## Example GA Cycle
1. **Initialize population** with random chromosomes.
2. **Evaluate fitness** for all chromosomes.
3. **Select parents** based on fitness.
4. **Apply crossover** to produce offspring.
5. **Apply mutation** to offspring.
6. **Replace population** with new generation.
7. **Repeat** until solution found or max generations reached.

---

## Summary of GA Components
- **Chromosome:** Array of queen positions per column.
- **Fitness:** Number of non-attacking pairs or negative conflict count.
- **Selection:** Favors higher fitness.
- **Crossover:** Combines parent solutions.
- **Mutation:** Randomly alters queen positions.
- **Replacement:** Forms next generation.

---

## Class & Function Overview
### src/nqueen_ga.py
- **NQueenGA**: Main class managing the GA process.
  - `run()`: Executes the GA loop.
  - `initialize_population()`: Creates initial population.
  - `evaluate_fitness()`: Calculates fitness for each chromosome.
  - `select_parents()`: Selects parents for crossover.
  - `crossover()`: Performs crossover operation.
  - `mutate()`: Applies mutation.
  - `replace_population()`: Updates population for next generation.

### src/core/logic.py
- **Fitness Functions**: Evaluate quality of solutions.
- **Selection Operators**: Implement parent selection strategies.
- **Crossover Operators**: Combine parent chromosomes.
- **Mutation Operators**: Introduce random changes.

### src/core/config.py
- **GAConfig**: Loads and manages GA parameters (population size, mutation rate, etc.).

### src/core/draw.py
- **Visualization Functions**: Draw chessboard and queen positions.

---

## Configuration
GA parameters are defined in `src/core/config.py` and can include:
- Population size
- Number of generations
- Mutation rate
- Crossover rate
- Selection strategy

These can be customized to tune the GA's performance.

---

## Visualization
The `src/core/draw.py` module and `assets/` folder provide tools for visualizing:
- Chessboard and queen placements
- Solution steps and final solutions
- Output images are saved in the `output/` directory

---

## Extending & Customizing
- **Add new selection/crossover/mutation strategies** in `src/core/logic.py`.
- **Change configuration** in `src/core/config.py`.
- **Enhance visualization** in `src/core/draw.py` and `assets/`.
- **Integrate with GUI** using `src/gui/` components.

---

## References
- [N-Queens Problem - Wikipedia](https://en.wikipedia.org/wiki/Eight_queens_puzzle)
- [Genetic Algorithm - Wikipedia](https://en.wikipedia.org/wiki/Genetic_algorithm)

---

## Summary
The GA implementation in `nqueen-py` is modular, extensible, and well-structured. It separates core logic, configuration, and visualization, making it easy to maintain and extend. For further details, refer to the source code in the respective modules.

---

*Last updated: August 18, 2025*
