import torch

class NQueenSearch:
    def __init__(self, n, population_size, max_generations, max_stagnant, mutation_rate, device="cuda"):
        self.n = n
        self.population_size = population_size
        self.max_generations = max_generations
        self.max_stagnant = max_stagnant
        self.mutation_rate = mutation_rate
        self.max_fitness = n * (n - 1) // 2
        self.solution_found = False
        self.intermediate_steps = []
        self.device = torch.device(device if torch.cuda.is_available() else "cpu")

    def generate_population(self):
        """Generate initial population as a tensor of permutations"""
        base = torch.arange(self.n, device=self.device).repeat(self.population_size, 1)
        population = torch.stack([row[torch.randperm(self.n)] for row in base])
        return population

    def fitness(self, population):
        """Vectorized fitness calculation"""
        N = self.n
        batch = population.shape[0]
        fitness = torch.full((batch,), self.max_fitness, dtype=torch.float32, device=self.device)
        for i in range(N):
            for j in range(i + 1, N):
                diag_conflict = (torch.abs(population[:, i] - population[:, j]) == abs(i - j))
                fitness -= diag_conflict.float()
        return fitness

    def selection(self, population, fitness):
        """Stochastic selection with replacement"""
        probs = (fitness - fitness.min()) + 1e-6
        probs /= probs.sum()
        indices = torch.multinomial(probs, self.population_size * 2, replacement=True)
        parents = population[indices].view(self.population_size, 2, self.n)  # shape: [pop, 2, n]
        return parents

    def crossover(self, parents):
        """Vectorized order-preserving crossover (OX)"""
        pop_size, _, n = parents.shape
        offspring = torch.full((pop_size, n), -1, dtype=torch.int64, device=self.device)

        # Random crossover points
        start = torch.randint(0, n - 1, (pop_size,), device=self.device)
        end = torch.randint(1, n, (pop_size,), device=self.device)
        end = torch.maximum(end, start + 1)  # ensure end > start

        for i in range(pop_size):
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
