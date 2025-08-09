#Machine Learning for Tetris using genetic algorithm and CNNS

### Introduction
As a aspiring ML/AI engineering with interest in agents, I believe that creating an AI to learn and beat tetris would be exciting and helpful. This paper will follow an
indept view of my process in developing a said agent

What I have to work with

I already have a barebones version of tetris that I had made a couple years back as a fun project. It is almost fully funciton, except for niech tetris actions such as t-spin. Using this
I want to deploy an agent that can learn how to play tetris

Preconceptions:
While my ML/AI knowledge is very limited I have a general idea of how I want to approach this. My overall 'learning' algorithm will follow the genetic algorithm, which will have
a generation of about 100 CNNs that will attempt to play tetris.

The CNN will basically have 4 outputs, left, right, rotate, and hold. With regards to rotation, CC and CCW are basically the same output, and we will not worry about dropping as speed
is not the main object, but rather the ultimate placing of the block.
I am not sure if we should reward the agent based on each block placement, or overall score, but the reward will be based as follows, in descending order

1. Score
2. height of the board
3. How level the board is
4. how many holes there are


Tools: I will mainly aim to not reconstruct the CNN algorithms but rather use pre-existing libraries as my main objective


Ok so as we get started I first created a random simple three layer neural network that uses a relu activation function, with random weights.
Here's a video of it playing the game.
Wait oops, that was a video of my friend playing tetris for the first time, and as we have it a good benchmark I want my neural network to have to beat tetris.

I added a couple UI components to handle training, which included the speed at which the game's tick rate was handled, and how many 'agents' I wanted to have in each generation.

My first attempt at learning consisted of a 3 layerd Neural Network that had 202 inputs, 200 for each position of the 20 x 10 grid, 1 for the type of the current block, and 1 for the type of the next block. It then had a hidden layer of 128 nodes and then an output layer of 4 nodes which were the possible moves.

It also used a genetic algorithm that top the top 20 best preforming individuals and used them to populate the next generation.
The fitness function blah blah blah
I ran this simulation multiple times without much luck and this was the result after overnight training and 8000 generation.

Dicuss limiations such as complexity, not proper information, it doesn't know what the move actually does.

I had to trobule shoot a lot and found that using feature based input showed a lot more progress a lot quicker. 

What I tried next is to manually simulate all possible board positions witht he current and next piece, and feed in each board into the neural network. That way most of the hard work of the newtwork predicting what the board will ook like is cleared.

Worst case that means the neural network has to go through 1156 boards and determine which position is the best.

Explain how it would do this every piece and pick the best board position, and move the piece accordingly.
With a 100 agents, it would calculate and evaluate 115600 boards each time a piece is generated which is honestly not that bad. 


Show first attempt.

Second was to promote efficient scoring by dividing thef itness based on blocks played. I also added a time constraint that tetris pros face in higher levels which is limited moves before the block drops. I gave the ai a slight edge of 5/6 being that it could move every 5 drops it could move 6 times.

Show second attempt

 ****** Running generation 3 ****** 

0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50 51 Population's average fitness: 119388.46154 stdev: 486622.27914
Best fitness: 3386900.00000 - size: (1, 7) - species 1 - id 37

Best individual in generation 3 meets fitness threshold - complexity: (1, 7)

Here I will talk about the neat algroithm and one of its features which is speciation. Becuase we allready have an ai that clear very efficiently of 1-2 lines, how do we foster growth in such a way that maximizes clearning 4 lines at once or tetris? 

Here's a thought experiment, if we were to hypotheticall grow an ai to prioritizies tetricies, it would first have to learn to stack up to 4 lines with one well. Initially that ai will lose more often because stacking gives a hgiher risk, which means that it will have a lower fitness and die out of the gene pool. However, by speciating, we can protect genomes that develope this trait by putting it into its own speicies, so it doesn't have to compete with the generation as a whole. Then it could learn to develop the final piece, which is clearing the grid by finding a white piece. We can see glimpses of this by seeing ai's that stack 9 columns, but it has yet to understand that it has to clear it with a white piece, instead of stacking infiinitly ultimately losing.


