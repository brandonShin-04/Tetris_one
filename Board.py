import pygame
from Piece import Piece

class Board:
    def __init__(self, pygame : pygame, screen : pygame.surface.Surface):
        self.screen = screen
        self.pygame = pygame
        width, height = screen.get_size()

        self.grid = pygame.Rect(0,0, height * .4, height * .8)
        self.grid.center = (width // 2, height // 2)
        pygame.draw.rect(screen, (255,255,255), self.grid, width = 2)

        self.piece = Piece(self.grid.topleft[0], self.grid.topright[1], height * .8 / 20)

        #board is a 20 x 10 array that contains rect objects
        #-1 indicates that it is empty, 0 <= i <= 6 indicates the color of the block
        self.board = [[-1] * 10 for _ in range(20)]
        
        #cur_piece is the an array of all the blocks in the current tetrimo that is moving
        self.cur_piece = [] #type (row, col, piece_index)

    #Draws board with gridlines and then updates all the tetris piece
    def draw_game(self):
        # we want to draw all the pieces than the grid over it so the gridlines can show
        self.draw_piece() 

        pygame.draw.rect(self.screen, (255,255,255), self.grid, width = 2)

        # Draw vertical gridlines
        for col in range(1, 10):
            x = self.grid.left + col * self.grid.width / 10
            pygame.draw.line(self.screen, (55, 55, 55), (x, self.grid.top), (x, self.grid.bottom))

        # Draw horizontal gridlines
        for row in range(1, 20):
            y = self.grid.top + row * self.grid.height / 20
            pygame.draw.line(self.screen, (55, 55, 55), (self.grid.left, y), (self.grid.right, y))

    def draw_piece(self):
        #draw the current pieces and their positions
        for piece in self.cur_piece:
            block = self.piece.get_block(piece[0], piece[1], piece[2])
            pygame.draw.rect(self.screen, block[1], block[0])
        
        #draw the blocks in the current board
        for row, r in enumerate(self.board):
            for col, c in enumerate(r):
                if c != -1:
                    block = self.piece.get_block(row, col, c)
                    pygame.draw.rect(self.screen, block[1], block[0])

    def initialize_piece(self, piece_index):
        self.cur_piece = self.piece.create_piece(piece_index)
    
    #move current piece down 1
    #@returns True if sucessfully moved down
    def move_down(self):
        #checks if every block can move down
        for piece in self.cur_piece:
            if not self.check_valid(piece[0] + 1, piece[1]):
                return False
        
        #updates the cur_piece down by 1 row
        for i, piece in enumerate(self.cur_piece):
            row, col, block_index = piece
            self.cur_piece[i] = (row + 1, col, block_index)
        
        return True
                

    #move current piece right 1
    #@returns True if sucessfully moved down
    def move_horizontal(self, dc):
        #checks if every block can move right
        for piece in self.cur_piece:
            if not self.check_valid(piece[0], piece[1] + dc):
                return False
        
        #updates the cur_piece right by 1 col
        for i, piece in enumerate(self.cur_piece):
            row, col, block_index = piece
            self.cur_piece[i] = (row, col + dc, block_index)
        
        return True

    #check if row,col position is valid within the grid
    def check_valid(self, row, col):
        if row < 0 or row >= 20:
            return False
        
        if col < 0 or col >= 10:
            return False
        
        if self.board[row][col] != -1:
            return False
        
        return True
