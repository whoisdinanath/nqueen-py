import torch
import random

class NQueenSolution:
    def __init__(self, N, population_size, max_generations, max_stagnant, mutation_rate, device='cuda'):
        self.n = N
        self.population_size = population_size
        self.max_generations = max_generations
        self.max_stagnant = max_stagnant
        self.mutation_rate = mutation_rate
        self.max_fitness = N * (N - 1) // 2
        self.solutions = set()
        self.stagnant_generations = 0
        self.generation = 0
        self.device = torch.device(device if torch.cuda.is_available() else "cpu")

    def generate_individual(self):
        return list(torch.randperm(self.n).cpu().numpy())

    def fitness(self, population_tensor):
        N = self.n
        pop = population_tensor.to(self.device)
        batch_size = pop.size(0)
        fitness = torch.full((batch_size,), self.max_fitness, dtype=torch.float32, device=self.device)

        for i in range(N):
            for j in range(i + 1, N):
                diag_conflict = (torch.abs(pop[:, i] - pop[:, j]) == abs(i - j))
                fitness -= diag_conflict.float()

        return fitness

    def select_parents(self, population_tensor, fitness_tensor):
        probs = (fitness_tensor - fitness_tensor.min()) + 1e-6
        probs = probs / probs.sum()
        idxs = torch.multinomial(probs, 2, replacement=True)
        print(f"Selected parents at indices: {idxs.tolist()}")
        return population_tensor[idxs[0]].tolist(), population_tensor[idxs[1]].tolist()

    def crossover(self, p1, p2):
        point = random.randint(1, self.n - 1)
        child = p1[:point]
        seen = set(child)
        child += [gene for gene in p2 if gene not in seen]
        print(f"Crossover point: {point}, Child: {child}")
        return child

    def mutate(self, individual):
        if random.random() < self.mutation_rate:
            i, j = random.randint(0, self.n - 1), random.randint(0, self.n - 1)
            individual[i], individual[j] = individual[j], individual[i]
            print(f"Mutation occurred: swapped indices {i} and {j} -> {individual}")
        return individual

    def evolve(self):
        population = [self.generate_individual() for _ in range(self.population_size)]
        result = []

        while self.generation < self.max_generations and self.stagnant_generations < self.max_stagnant:
            print(f"\nGeneration {self.generation}")
            population_tensor = torch.tensor(population, device=self.device)
            fitness_tensor = self.fitness(population_tensor)
            print(f"Best fitness this generation: {fitness_tensor.max().item()}")

            found_new = False
            for i in range(self.population_size):
                if fitness_tensor[i] == self.max_fitness:
                    key = tuple(population[i])
                    if key not in self.solutions:
                        self.solutions.add(key)
                        result.append(population[i][:])
                        found_new = True
                        print(f"New solution found: {population[i]}")

            if found_new:
                self.stagnant_generations = 0
            else:
                self.stagnant_generations += 1
                print(f"No new solution. Stagnant generations: {self.stagnant_generations}")

            new_population = []
            for _ in range(self.population_size):
                p1, p2 = self.select_parents(population_tensor, fitness_tensor)
                child = self.mutate(self.crossover(p1, p2))
                new_population.append(child)

            population = new_population
            self.generation += 1

        print(f"\nTotal solutions found: {len(result)}")
        return result
