import pygame
from random import randrange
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

        self.next_box = pygame.Rect(self.grid.left + self.piece.block_length * 13, self.grid.top, height * .2, height * .2)
        pygame.draw.rect(screen, (255,255,255), self.next_box, width = 2)

        #board is a 20 x 10 array that contains rect objects
        #-1 indicates that it is empty, 0 <= i <= 6 indicates the color of the block
        self.board = [[-1] * 10 for _ in range(20)]
        
        #cur_piece is the an array of all the blocks in the current tetrimo that is moving
        self.cur_piece = [] #type (row, col, piece_index)
        self.next_piece = [] #type (row, col, piece_index)

    #Draws board with gridlines and then updates all the tetris piece
    def draw_game(self, start):
        # we want to draw all the pieces than the grid over it so the gridlines can show
        if start:
            self.draw_piece() 
            self.draw_hologram()

        pygame.draw.rect(self.screen, (255,255,255), self.grid, width = 2)

        # Draw vertical gridlines
        for col in range(1, 10):
            x = self.grid.left + col * self.grid.width / 10
            pygame.draw.line(self.screen, (55, 55, 55), (x, self.grid.top), (x, self.grid.bottom))

        # Draw horizontal gridlines
        for row in range(1, 20):
            y = self.grid.top + row * self.grid.height / 20
            pygame.draw.line(self.screen, (55, 55, 55), (self.grid.left, y), (self.grid.right, y))

        
        pygame.draw.rect(self.screen, (255,255,255), self.next_box, width = 2)

    #draws all the blocks on the board
    def draw_piece(self):
        #draw the current pieces and their positions
        for piece in self.cur_piece:
            block = self.piece.get_block(piece[0], piece[1], piece[2])
            pygame.draw.rect(self.screen, block[1], block[0])

        #draw the next piece into the next box
        for piece in self.next_piece:
            block = self.piece.get_block(piece[0] + 1, piece[1] + 11, piece[2])
            pygame.draw.rect(self.screen, block[1], block[0])
        
        #draw the blocks in the current board
        for row, r in enumerate(self.board):
            for col, c in enumerate(r):
                if c != -1:
                    block = self.piece.get_block(row, col, c)
                    pygame.draw.rect(self.screen, block[1], block[0])

    #calculates the hologram position and then draws it
    def draw_hologram(self):
        hologram = self.cur_piece[:]

        while self.check_valid(pieces = hologram, dr = 1):
            hologram = [(row + 1, col, block_index) for row, col, block_index in hologram]
            
        for piece in hologram:
            block = self.piece.get_block(piece[0], piece[1], piece[2])
            pygame.draw.rect(self.screen, (*block[1],50), block[0], width = 2)
    
    #sets the current piece. Returns True if new piece can be made
    #returns the piece index for the current and next piece
    def initialize_piece(self, initial = False):
        if initial:
            self.cur_piece = self.piece.create_piece(randrange(7))
            self.next_piece = self.piece.create_piece(randrange(7))
        
        else:
            self.cur_piece = self.next_piece
            self.next_piece = self.piece.create_piece(randrange(7))

        return self.check_valid()
    
    #move current piece down 1 returns True if sucessfully moved down
    def move_down(self):
        #checks if every block can move down
        if self.check_valid(dr = 1):
        
            #updates the cur_piece down by 1 row
            for i, piece in enumerate(self.cur_piece):
                row, col, block_index = piece
                self.cur_piece[i] = (row + 1, col, block_index)
            
            return True

        return False

    #drops block all the way down
    def drop(self):
        while self.move_down():
            pass
                
    #move current piece right 1 returns True if sucessfully moved down
    def move_horizontal(self, dc):
        #checks if every block can move right
        if self.check_valid(dc = dc):
            #updates the cur_piece right by 1 col
            for i, piece in enumerate(self.cur_piece):
                row, col, block_index = piece
                self.cur_piece[i] = (row, col + dc, block_index)

            return True

        return False
    
    #check if row,col position is valid within the grid
    def check_valid(self, pieces = None, dr = 0, dc = 0):
        if pieces:
            for row, col, _ in pieces:
                new_row = row + dr
                new_col = col + dc
                
                if ((new_row < 0 or new_row >= 20) or (new_col < 0 or new_col >= 10) or
                        (self.board[new_row][new_col] != -1)):
                    return False
        else:
            for row, col, _ in self.cur_piece:
                new_row = row + dr
                new_col = col + dc

                if ((new_row < 0 or new_row >= 20) or (new_col < 0 or new_col >= 10) or
                        (self.board[new_row][new_col] != -1)):
                    return False
            
        return True

    #rotates block clockwise or anticlockwise and finds a valid position
    def rotate(self, clockwise):
        if self.cur_piece[0][2] == 3:
            return

        center = self.cur_piece[1]  # Rotate around the second block
        new_piece = []

        for block in self.cur_piece:
            rel_row, rel_col = block[0] - center[0], block[1] - center[1]
            if clockwise:
                new_row, new_col = center[0] - rel_col, center[1] + rel_row
            else:
                new_row, new_col = center[0] + rel_col, center[1] - rel_row
            new_piece.append((new_row, new_col, block[2]))

        offsets = [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]

        for offset_row, offset_col in offsets:
            if self.check_valid(new_piece, dr = offset_row, dc = offset_col):
                self.cur_piece = [(block[0] + offset_row, block[1] + offset_col, block[2]) for block in new_piece]
                return True

        return False  # Rotation not possible
    
    #locks the piece in.
    def lock_piece(self):
        for row, col, i in self.cur_piece:
            self.board[row][col] = i
        
        return self.initialize_piece()

    def get_board(self):
        new_board = [[1 if cell != -1 else 0 for cell in row] for row in self.board]
        return new_board

    def clear_lines(self):
        filtered_array = [row for row in self.board if -1 in row]
        removed_rows_count = 20 - len(filtered_array)
        self.board = [[-1] * 10 for _ in range(removed_rows_count)] + filtered_array
        return removed_rows_count