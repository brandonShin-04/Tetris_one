import pygame
import torch
from Board import Board
from Events import Events
from tetrisNN import TetrisNN

class AIAgent:
    def __init__(self, pygame: pygame, width: int, height: int, agentNumber: int, generation = 0, ai_tick=60, ):
        """
        :param pygame: pygame module (for compatibility)
        :param screen: pygame.Surface or None (if not visible)
        :param visible: bool, whether to render this agent
        :param ai_tick: int, AI move interval in ms
        """

        self.agentNumber = agentNumber
        self.generation = generation

        self.board = Board(pygame, width, height)
        self.events = Events(pygame, self.board)

        self.events.AI_tick = ai_tick
        self.events.AI_setting = True
        self.events.start = True
        self.events.update_timers()

        self.model = TetrisNN(202, 4)
        self.board.initialize_piece(True)

    
    def step(self):
        """Run one AI step (choose and perform an action)."""
        if not self.events.start:
            return 0
        
        state = self.model.get_game_state(
            self.board.get_board(),
            self.board.cur_piece[0][2],
            self.board.next_piece[0][2]
        )

        with torch.no_grad():
            action_scores = self.model(state)

        action = torch.argmax(action_scores).item()

        if action == 0:
            self.board.drop()
            self.events.handle_lock_piece()
        elif action == 1:
            self.board.move_horizontal(1)
        elif action == 2:
            self.board.move_horizontal(-1)
        elif action == 3:
            self.board.rotate(False)

        return self.events.game_over
        


    def handle_events(self, event):
        self.events.handle_events(event)

    def render(self, screen):
        """Draw the board and UI if visible."""
        self.board.draw_game(self.events.start, screen)
        self.events.update_text(screen, self.agentNumber, self.generation)


