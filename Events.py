import pygame

class Events:

    G = 256 # rows per frame
    gs = [4,6,8,10,12,16,32,48,64,80,96,112] # multipler for G where i is level
    level = 0

    DROP_PIECE = pygame.USEREVENT + 1
    LOCK_PIECE = pygame.USEREVENT + 2
    GAME_OVER = pygame.USEREVENT + 3


    def __init__(self, pygame, board):
        self.pygame = pygame
        self.board = board
    
    def check_status(self):
        pass

    def on_floor(self):
        if self.board.