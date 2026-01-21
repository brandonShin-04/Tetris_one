import pygame

from .Board import Board
from .Events import Events
from .TetrisParams import TetrisParams


pygame.init()

class Game:
    def __init__(self, screen, window_width, window_height, tick):
        self.window_width = window_width
        self.window_height = window_height

        self.screen = screen

        self.board = Board(pygame, self.screen) 
        self.events = Events(pygame, self.board, self.screen, tick)
        self.tick = tick

        self.events.start=True
        self.events.update_timers(tick)
        self.board.initialize_piece(True)
    
    def draw(self):
        self.board.draw_game(self.events.start)
        self.events.update_text()
    
    def loop(self, event, queue):
        self.events.handle_events(event, queue)

    def generate_states(self):
        states = self.board.generate_all_states()
        new_states = self.board.generate_next_states(states)
        inputParams = [(TetrisParams(state[0]), state[1]) for state in new_states]
        return inputParams

    def update_timers(self):
        self.events.update_timers(self.tick)
    
    def reset(self):
        # Reset the board
        self.board.board = [[-1] * 10 for _ in range(20)]
        
        # Reset events/game state
        self.events.start = False
        self.events.game_over = False
        self.events.score = 0
        self.events.level = 0
        self.events.lines_cleared = 0
        self.events.lock = False
        
        # Initialize new pieces
        self.board.initialize_piece(True)
        
        # Reset timers
        self.events.update_timers(self.tick)
