import pygame

class Board:
    def __init__(self, pygame : pygame, screen : pygame.surface.Surface):
        self.screen = screen
        self.pygame = pygame
        width, height = screen.get_size()

        self.grid = pygame.Rect(0,0, height * .4, height * .8)
        self.grid.center = (width // 2, height // 2)
        pygame.draw.rect(screen, (255,255,255), self.grid, width = 2)


    #Draws board with gridlines and then updates all the tetris piece
    def draw_game(self):
        pygame.draw.rect(self.screen, (255,255,255), self.grid, width = 2)

        for col in range(1, 10):
            x = self.grid.left + col * self.grid.width / 10
            pygame.draw.line(self.screen, (55, 55, 55), (x, self.grid.top), (x, self.grid.bottom))

        # Draw horizontal gridlines
        for row in range(1, 20):
            y = self.grid.top + row * self.grid.height / 20
            pygame.draw.line(self.screen, (55, 55, 55), (self.grid.left, y), (self.grid.right, y))
