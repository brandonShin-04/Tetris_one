import pygame
from Board import Board

class Events:

    G = 256 # rows per frame
    gs = [4,6,8,10,12,16,32,48,64,80,96,112] # multipler for G where i is level

    level = 0
    score = 0

    DROP_PIECE = pygame.USEREVENT + 1

    def __init__(self, pygame : pygame, board : Board):
        self.pygame = pygame
        self.board = board

        #AI Param
        self.AI_setting = False
        self.AI_tick = 60

        self.update_timers()

        self.start = False
        self.game_over = False
        self.score = 0
        self.level = 0
        self.lines_cleared = 0

        self.lock = False
        pygame.font.init()
        self.font = pygame.font.Font(None, 36) 
        self.game_over_font = pygame.font.Font(None, 100) 

    def update_timers(self):
        if self.AI_setting:
            interval = int((self.AI_tick))
        else:
            interval = int((self.G / self.gs[self.level] * 1000) / 60)
        self.pygame.time.set_timer(self.DROP_PIECE, interval)

    def handle_events(self, event):
        if event.type == self.DROP_PIECE:
            self.handle_DROP_PEICE_event()
    
    def handle_DROP_PEICE_event(self):
        if not self.board.move_down():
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

        if not self.AI_setting:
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

    def update_text(self, screen=None, agent_num=None, generation=None):
        if screen is None:
            return
        
        text_surface = self.font.render(str(self.score), True, (255, 255, 255))
        text_rect = text_surface.get_rect(topleft=(155, 500))

        text_surface_2 = self.font.render("level: " + str(self.level + 1), True, (255, 255, 255))
        text_rect_2 = text_surface_2.get_rect(topleft=(155, 535))
        screen.blit(text_surface, text_rect)
        screen.blit(text_surface_2, text_rect_2)

        # Add agent info if AI_setting is True and parameters are provided
        if self.AI_setting and agent_num is not None and generation is not None:
            agent_info = f"Agent #{agent_num} | Generation {generation}"
            agent_surface = self.font.render(agent_info, True, (255, 255, 0))
            agent_rect = agent_surface.get_rect(topleft=(155, 570))
            screen.blit(agent_surface, agent_rect)

        if self.game_over:
            text_surface_3 = self.game_over_font.render("GAME OVER", True, (255, 255, 255))
            text_rect_3 = text_surface_3.get_rect(
                            center = (screen.get_width() // 2, screen.get_height() // 2))
            screen.blit(text_surface_3, text_rect_3)


