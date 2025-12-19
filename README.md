# Machine Learning for Tetris using Genetic Algorithms and CNNs

### Introduction
As an aspiring ML/AI engineer with an interest in agent-based learning, I set out to create an AI capable of learning and playing Tetris through self-evolution.  
Rather than manually designing heuristics, the goal was to evolve behaviors and strategies using a genetic algorithm operating on populations of small neural networks.  
This project documents my exploration into that process, alongside insights, refinements, and eventual transitions into feature-based evaluation and NEAT-inspired neuroevolution.

---

### What I Started With
I began with a **barebones Tetris engine** built a few years prior, complete with functional gameplay, piece logic, and line clearing—but lacking advanced mechanics like T-Spins.  
This existing environment became the foundation for building and testing my AI agents.

The learning framework was designed to use a **population of 100 Convolutional Neural Networks (CNNs)**, each mapping a board state to one of four possible actions:

- Move Left  
- Move Right  
- Rotate  
- Hold (swap piece)

Rotation direction (CW/CCW) was treated symmetrically. Dropping speed was ignored to focus on intelligent placement rather than reaction performance.

---

### Reward Function
Determining a meaningful reward was crucial. The fitness of each agent was computed based on several board characteristics, weighted in descending priority:

1. Score  
2. Height of the board  
3. Board smoothness (how “level” the surface is)  
4. Number of holes

These reward components aimed to encourage stability and line-clearing without overly punishing risk-taking.

---

### First Attempt: Basic Genetic Learning
The first model was a **3-layer fully connected neural network**:
- **Input:** 202 nodes (200 grid positions + 1 for current piece + 1 for next piece)  
- **Hidden:** 128 ReLU-activated neurons  
- **Output:** 4 control actions

Each generation, the top 20 performing individuals were selected to breed the next generation through crossover and mutation. Over 8000 generations of overnight simulation produced limited progress — the AI could survive longer but didn’t understand long-term consequences or line clearing effectively.

#### Key Limitation
The early model learned from an incomplete understanding of *how its moves affected the future board*. It lacked predictive reasoning—only reactive feedback through fitness scores.

---

### Feature-Based Input Redesign
To address this, I restructured training to **simulate every possible next move**.

For each piece, the AI:
1. Generated all possible placements and orientations for the next two moves (roughly 1156 boards).  
2. Fed each resulting board into the CNN.  
3. Selected the action producing the highest predicted fitness.  

With 100 agents, this evaluates roughly **115,600 board states per generation**, a computationally heavy but feasible amount.  
This modification dramatically accelerated learning progress since it offloaded “future-state prediction” to the environment itself.

---

### Refinements
- **Fitness normalization:** Adjusted fitness relative to the number of blocks played, rewarding consistent survival over random success.  
- **Movement constraints:** Added realistic timing similar to high-level Tetris play — limited moves before automatic piece drops.  
  - The agent was granted a slight edge, moving 6 times per 5 normal ticks to maintain responsiveness.  

Example excerpt from training output:

0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50 51 Population's average fitness: 119388.46154 stdev: 486622.27914
Best fitness: 3386900.00000 - size: (1, 7) - species 1 - id 37

Best individual in generation 3 meets fitness threshold - complexity: (1, 7)

It is noted that the resulting neural network was fairly simple by the third generation, but could reach an astounding score.

[![Watch the video](https://raw.githubusercontent.com/username/repository/branch/path/to/thumbnail.jpg)]([https://raw.githubusercontent.com/username/repository/branch/path/to/video.mp4](https://github.com/brandonShin-04/Tetris_one/blob/master/Final%20Attempt.mov))

###  NEAT Algorithm

Fixed-topology networks required committing to an architecture upfront, which forced evolution to search a very high-dimensional parameter space from the beginning. This often led to slow convergence and brittle policies that did not generalize well across different board configurations. In addition, crossover between networks with the same shape but functionally different internal representations tended to produce offspring that were structurally valid but strategically incoherent.

NEAT directly addresses these issues by:

Starting from minimal networks and growing complexity only when it is beneficial, reducing the initial search space.

Maintaining historical markings (innovation numbers) on genes, which allows structurally different networks to be aligned correctly during crossover.

Using speciation so that networks only compete within structurally similar niches, protecting novel strategies from being immediately outcompeted by more established ones.
​

### Algorithm Design
In the Tetris project, NEAT was integrated as the primary driver of policy evolution. Each agent was represented as a genome encoding a neural network that evaluated board states and produced control decisions. The population began with very simple networks, typically connecting inputs directly to outputs with no hidden nodes. Over generations, mutation operators gradually expanded the topology.

Key mechanisms included:

- Add-connection mutation: introduced new weighted edges between previously unconnected nodes.

- Add-node mutation: split an existing connection by inserting a new hidden node, effectively increasing network depth or introducing useful intermediate features.

- Weight mutation: perturbed existing weights to refine behaviors without changing topology.

- Each structural mutation was assigned an innovation number, a global identifier that recorded when a particular gene first appeared in the evolutionary history. During crossover, these innovation numbers were used to line up matching genes between parents, preventing the “competing conventions” problem where semantically similar structures cannot be aligned.
​

### Speciation and Fitness Sharing
To prevent premature convergence and to preserve emerging strategies, NEAT grouped agents into species based on structural similarity. A compatibility distance metric combined:

The number of excess and disjoint genes between two genomes.

The average weight difference among matching genes.

Genomes whose distance fell below a threshold were assigned to the same species. Within each species, fitness was shared, meaning an agent’s effective fitness was divided by the number of individuals in its species. This encouraged diversity by:

Allowing structurally novel networks to survive long enough to be optimized.

Preventing a single dominant topology from taking over the entire population too early.
​​

Observed Benefits
Introducing NEAT produced several concrete benefits in this project:

Networks remained small and interpretable while still achieving high scores, thanks to incremental complexification.

Evolution was better able to escape local optima, as new structural innovations were protected by speciation instead of being immediately discarded.

The system required less manual tuning of architecture, shifting the design effort from guessing layer sizes to defining good mutation rates and compatibility thresholds.

Overall, NEAT provided an effective and principled way to evolve both the structure and behavior of Tetris-playing agents, significantly improving over the earlier fixed-topology genetic approach.


https://github.com/user-attachments/assets/5cc25e1d-58bc-4d0a-b6a8-b113320b0fc4


