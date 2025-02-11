import pygame
from Board import Board

class Events:

    G = 256 # rows per frame
    gs = [4,6,8,10,12,16,32,48,64,80,96,112] # multipler for G where i is level

    level = 0
    score = 0

    DROP_PIECE = pygame.USEREVENT + 1
    GAME_OVER = pygame.USEREVENT + 2

    def __init__(self, pygame : pygame, board : Board):
        self.pygame = pygame
        self.board = board
        self.update_timers()

        self.score = 0
        self.level = 0
        self.lines_cleared = 0

        self.lock = False
    
    def update_timers(self):
        interval = int((self.G / self.gs[self.level] * 1000) / 60)
        self.pygame.time.set_timer(self.DROP_PIECE, interval)

    def handle_events(self, event):
        if event.type == self.DROP_PIECE:
            self.handle_DROP_PEICE_event()
    
    def handle_DROP_PEICE_event(self):
        if not self.board.move_down():
            if self.lock:
                self.update_score(self.handle_lock_piece())
            else:
                self.lock = True

        self.lock = False
    
    def handle_lock_piece(self):
        self.board.lock_piece()
        self.update_score(self.board.clear_lines())
        self.update_timers()
        self.lock = False

    def update_score(self, cleared_lines):
        level = self.level + 1
        if cleared_lines == 1:
            self.score += level * 100
        elif cleared_lines == 2:
            self.score += level * 300
        elif cleared_lines == 3:
            self.score += level * 500
        elif cleared_lines == 4:
            self.score += level * 800
        
        self.lines_cleared += cleared_lines

        if self.lines_cleared >= level * 5:
            self.level += 1
            self.lines_cleared = 0