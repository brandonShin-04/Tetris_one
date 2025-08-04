import random
import copy
import torch

from AIAgent import AIAgent

class GeneticTrainer:
    def __init__(self, pygame, screen, ai_tick, population_size=100, mutation_rate=0.05, elite_fraction=0.2):
        """
        agent_class: class of the agent, must have .model (nn.Module) and .fitness attribute
        population_size: number of agents per generation
        mutation_rate: probability of mutating each neural network parameter
        elite_fraction: fraction of top agents to carry over unchanged
        """
        self.population_size = int(population_size)
        self.mutation_rate = mutation_rate
        self.elite_fraction = elite_fraction
        self.screen = screen
        self.population = [AIAgent(pygame, *screen.get_size(), agentNumber=i+1, generation=0, ai_tick=ai_tick) for i in range(self.population_size)]

    def evaluate_fitness(self):
        """
        fitness_function: function(agent) -> float
        Sets agent.fitness for each agent in the population.
        """
        for agent in self.population:
            agent.calculate_fitness()

    def select_elite(self):
        """
        Returns the top elite_fraction of agents sorted by fitness (descending).
        """
        sorted_agents = sorted(self.population, key=lambda a: a.fitness, reverse=True)
        elite_count = max(1, int(self.elite_fraction * self.population_size))
        return sorted_agents[:elite_count]

    def select_parents(self):
        """
        Selects parents using roulette wheel selection based on fitness.
        Returns a list of parent agents.
        """
        total_fitness = sum(agent.fitness for agent in self.population)
        if total_fitness == 0:
            return random.choices(self.population, k=self.population_size)
        selection_probs = [agent.fitness / total_fitness for agent in self.population]
        return random.choices(self.population, weights=selection_probs, k=self.population_size)

    def crossover(self, parent1, parent2):
        """
        Returns a new agent by crossing over parent1 and parent2 neural networks.
        Assumes model parameters are 1D tensors.
        """
        # Create child agent with same init params as parent1
        child = AIAgent(
            parent1.pygame,
            *self.screen.get_size(),
            agentNumber=0,
            generation=parent1.generation + 1,
            ai_tick=parent1.events.AI_tick
        )
        for (name, param1), (_, param2), (_, child_param) in zip(
            parent1.model.named_parameters(),
            parent2.model.named_parameters(),
            child.model.named_parameters()
        ):
            # Flatten, single-point crossover
            p1 = param1.data.view(-1)
            p2 = param2.data.view(-1)
            crossover_point = random.randint(0, p1.shape[0] - 1)
            new_data = torch.cat([p1[:crossover_point], p2[crossover_point:]])
            child_param.data.copy_(new_data.view(child_param.data.shape))
        return child

    def mutate(self, agent):
        """
        Mutates the agent's neural network weights in-place.
        """
        for param in agent.model.parameters():
            if param.requires_grad:
                noise = torch.randn_like(param) * 0.1
                mask = (torch.rand_like(param) < self.mutation_rate).float()
                param.data += noise * mask

    def next_generation(self):
        """
        Produces the next generation of agents.
        """
        elite = self.select_elite()
        # new_population = [copy.deepcopy(agent) for agent in elite]
        new_population = []
        i = 1
        for agent in elite:
            # Create a new agent with the same parameters
            new_agent = AIAgent(
                agent.pygame, 
                *self.screen.get_size(),
                i,
                agent.generation + 1,
                agent.events.AI_tick
            )
            # Copy model weights
            new_agent.model.load_state_dict(agent.model.state_dict())
            new_agent.fitness = agent.fitness
            new_population.append(new_agent)
            i += 1

        parents = self.select_parents()
        while len(new_population) < self.population_size:
            p1, p2 = random.sample(parents, 2)
            child = self.crossover(p1, p2)
            self.mutate(child)
            child.agentNumber = i
            new_population.append(child)
            i += 1

        self.population = new_population[:self.population_size]

    def get_best_agent(self):
        """
        Returns the agent with the highest fitness.
        """
        return max(self.population, key=lambda a: a.fitness)
    
    def step(self):
        i = 0
        for agent in self.population:
            i += agent.step()
        
        if i == self.population_size:
            self.evaluate_fitness()
            self.next_generation()
    
    def handle_events(self, event):
        for agent in self.population:
            agent.handle_events(event)

    def render(self, curAgent: int, screen):
        self.population[curAgent].render(screen)
    
    def reset(self):
        self.population.clear()
