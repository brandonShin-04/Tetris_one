import pygame
from .Board import Board

class Events:

    G = 256 # rows per frame
    gs = [4,6,8,10,12,16,32,48,64,80,96,112,130,160,200] # multipler for G where i is level

    level = 0
    score = 0

    DROP_PIECE = pygame.USEREVENT + 1
    MOVE_PIECE = pygame.USEREVENT + 2

    def __init__(self, pygame : pygame, board : Board, screen : pygame.surface.Surface, tick: int = None):
        self.pygame = pygame
        self.board = board
        self.screen = screen

        self.start = False
        self.game_over = False
        self.score = 0
        self.level = 0
        self.lines_cleared = 0

        self.tick = tick

        self.lock = False
        pygame.font.init()

        self.font = pygame.font.Font(None, 36) 
        self.game_over_font = pygame.font.Font(None, 100) 

    
    def update_timers(self, tick = None):
        if self.tick:
            if self.level < len(self.gs):
                interval = min(int(self.tick),int((self.G / self.gs[self.level] * 1000) / 60))
            else:
                interval = min(int(self.tick),int((self.G / self.gs[-1] * 1000) / 60))
            self.pygame.time.set_timer(self.MOVE_PIECE, int(interval * 5/6))
        else:
            interval = int((self.G / self.gs[self.level] * 1000) / 60)
            
        self.pygame.time.set_timer(self.DROP_PIECE, interval)

    def handle_events(self, event, queue=None):
        if event.type == self.MOVE_PIECE:
            if queue:
                move = queue.pop(0)

                if move == 0:  # Move left
                    self.board.move_horizontal(self.board.cur_piece, -1)
                elif move == 1:  # Move right
                    self.board.move_horizontal(self.board.cur_piece, 1)
                elif move == 2:  # Rotate
                    self.board.rotate(self.board.cur_piece, True, True)
                elif move == 3:  # Drop
                    self.board.drop(self.board.cur_piece)

        if event.type == self.DROP_PIECE:
            self.handle_DROP_PEICE_event()
        
    
    def handle_DROP_PEICE_event(self):
        if not self.board.move_down(self.board.cur_piece):
            if self.lock:
                self.handle_lock_piece()
            else:
                self.lock = True
        else:
            self.lock = False
    
    def handle_lock_piece(self):
        if not self.board.lock_piece():
            self.start = False
            self.game_over = True
            
        self.update_score(self.board.clear_lines())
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
        
        if self.score >= 250000:
            self.game_over = True
        
        self.update_timers()
        
    
    def update_text(self):
        text_surface = self.font.render(str(self.score), True, (255, 255, 255))
        text_rect = text_surface.get_rect(topleft=(215, 500))

        text_surface_2 = self.font.render("level: " + str(self.level + 1), True, (255, 255, 255))
        text_rect_2 = text_surface_2.get_rect(topleft=(215, 535))
        self.screen.blit(text_surface, text_rect)
        self.screen.blit(text_surface_2, text_rect_2)

        if self.game_over:
            text_surface_3 = self.game_over_font.render("GAME OVER", True, (255, 255, 255))
            text_rect_3 = text_surface_3.get_rect(
                            center = (self.screen.get_width() // 2, self.screen.get_height() // 2))
            self.screen.blit(text_surface_3, text_rect_3)

    
        