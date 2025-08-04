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
        self.pygame = pygame

        self.board = Board(self.pygame, width, height)
        self.events = Events(self.pygame, self.board)

        self.events.AI_tick = ai_tick
        self.events.AI_setting = True
        self.events.start = True
        self.events.update_timers()

        self.model = TetrisNN(202, 4)
        self.board.initialize_piece(True)

        self.fitness = 0

    
    def step(self):
        """Run one AI step (choose and perform an action)."""
        if not self.events.start:
            return 1
        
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

    def calculate_fitness(self):
        """
        Fitness function for evaluating the agent after the game.
        Combines score, holes, and bumpiness for a composite fitness.
        """
        score = self.events.score
        board = self.board.board  # 20x10 grid

        # Calculate holes: empty cell with at least one filled cell above in the same column
        holes = 0
        for col in range(10):
            block_found = False
            for row in range(20):
                if board[row][col] != -1:
                    block_found = True
                elif block_found and board[row][col] == -1:
                    holes += 1

        # Calculate heights for each column
        heights = []
        for col in range(10):
            col_height = 0
            for row in range(20):
                if board[row][col] != -1:
                    col_height = 20 - row
                    break
            heights.append(col_height)
        aggregate_height = sum(heights)

        # Calculate bumpiness: sum of absolute differences between adjacent column heights
        bumpiness = sum(abs(heights[i] - heights[i+1]) ** 2 for i in range(9))

        # Fitness: reward aggregate height and score, penalize holes and bumpiness
        self.fitness = (
            score * 1.0           # reward score as is
            + aggregate_height * 5 # reward aggregate height
            - holes * 10         # penalize holes strongly
            - bumpiness * 5       # penalize bumpiness
        )

        if self.agentNumber == 1:
            print(f"Generation: {self.generation} Fitness: {self.fitness} | Score: {score} | AggregateHeight: {aggregate_height * 5} | Holes: {holes * 10} | Bumpiness: {bumpiness * 5}")

    def handle_events(self, event):
        self.events.handle_events(event)

    def render(self, screen):
        """Draw the board and UI if visible."""
        self.board.draw_game(self.events.start, screen)
        self.events.update_text(screen, self.agentNumber, self.generation)


