import os
import pickle
import time

import neat
import pygame
from Tetris.Game import Game
from Tetris.Board import PIECE_GENERATED


class Tetris:
    def __init__(self, screen, width, height):
        self.game = Game(screen, width, height, 20)
        self.screen = screen
        self.board = self.game.board
        self.events = self.game.events
        self.queue = []
    
    def train_ai(self, genome, config, draw=False):
        run = True
        net = neat.nn.FeedForwardNetwork.create(genome, config)

        self.genome1 = genome

        clock = pygame.time.Clock()
        
        
        while run:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return True
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_p:
                        states[0][0]._print_board_ascii()
                elif event.type == PIECE_GENERATED:
                    #self.game.update_timers()
                    states = self.game.generate_states()
                    self.ai_generate_moves(net, states)
                else:
                    self.game.loop(event, self.queue)

            self.screen.fill("black")

            if draw:
                self.game.draw()
   
            pygame.display.flip()

            clock.tick(120)  # limits FPS to 60

            pygame.display.update()

            if self.events.game_over:
                genome.fitness = self.events.score
                #genome.fitness = int(self.events.score / (self.board.piecesPlayed / 10))
                break
            
            # print('1')

        return False

    def ai_generate_moves(self, net, states):
        if not states:
            return
        
        best_score = float('-inf')
        
        for parameters, move_set in states:
            # Get neural network output for this board state
            output = net.activate(parameters.return_all_params())
            score = output[0]  # Assuming single output node
            
            if score > best_score:
                best_score = score
                self.queue = move_set
        
        
    
def eval_genomes(genomes, config):
    """
    Run each genome against eachother one time to determine the fitness.
    """
    width, height = 1200, 675
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Tetris")

    for i, (genome_id, genome) in enumerate(genomes):
        print(round(i), end=" ")
        genome.fitness = 0
        tetris = Tetris(screen, width, height)
        force_quit = tetris.train_ai(genome, config, draw=True)

        if force_quit:
            quit()

def run_neat(config):
    p = neat.Checkpointer.restore_checkpoint('neat-checkpoint-2(Attempt 1)')
    #p = neat.Population(config)
    p.add_reporter(neat.StdOutReporter(True))
    stats = neat.StatisticsReporter()
    p.add_reporter(stats)
    p.add_reporter(neat.Checkpointer(1))

    winner = p.run(eval_genomes, 10000)
    with open("best.pickle", "wb") as f:
        pickle.dump(winner, f)

def test_best_network(config):
    with open("best.pickle", "rb") as f:
        winner = pickle.load(f)
    winner_net = neat.nn.FeedForwardNetwork.create(winner, config)

    width, height = 1200, 675
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Tetris")
    tetris = Tetris(screen, width, height)
    tetris.test_ai(winner_net)


if __name__ == '__main__':
    local_dir = os.path.dirname(__file__)
    config_path = os.path.join(local_dir, 'config.txt')

    config = neat.Config(neat.DefaultGenome, neat.DefaultReproduction,
                         neat.DefaultSpeciesSet, neat.DefaultStagnation,
                         config_path)

    run_neat(config)
    #test_best_network(config)