from typing import List, Tuple
import pygame
from random import randrange
from .Piece import Piece
import copy

tetrominoes = List[Tuple[int, int,int]] #type for ith block in piece List[(i_row, i_col, i_piece_index)]

# Define custom event
PIECE_GENERATED = pygame.USEREVENT + 5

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
        
        #cur_piece is the an array of all the tetrominoes in the current tetrimo that is moving
        self.cur_piece = [] #type tetrominoes
        self.next_piece = [] #type tetrominoes

        self.piecesPlayed = 0

    #Draws board with gridlines and then updates all the tetris piece
    def draw_game(self, start: bool):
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

        while self.check_valid(tetromino = hologram, dr = 1):
            hologram = [(row + 1, col, block_index) for row, col, block_index in hologram]
            
        for piece in hologram:
            block = self.piece.get_block(piece[0], piece[1], piece[2])
            pygame.draw.rect(self.screen, (*block[1],50), block[0], width = 2)
    
    #sets the current piece. Returns True if new piece can be made
    def initialize_piece(self, initial: bool = False):
        if initial:
            self.cur_piece = self.piece.create_piece(randrange(7))
            self.next_piece = self.piece.create_piece(randrange(7))
        
        else:
            self.cur_piece = self.next_piece
            self.next_piece = self.piece.create_piece(randrange(7))
        
        self.piecesPlayed += 1

        if self.check_valid():
            pygame.event.post(pygame.event.Event(PIECE_GENERATED))
            return True

        return False
    
    #move current piece down 1 returns True if sucessfully moved down
    def move_down(self, cur_piece: tetrominoes, temp_board: list[list[int]] = None) -> bool:
        #checks if every block can move down
        if temp_board:
            if self.check_valid(tetromino = cur_piece, dr = 1, temp_board=temp_board):
                 #updates the cur_piece down by 1 row
                for i, piece in enumerate(cur_piece):
                    row, col, block_index = piece
                    cur_piece[i] = (row + 1, col, block_index)
                
                return True
            return False
        else:
            if self.check_valid(tetromino = cur_piece, dr = 1):
            
                #updates the cur_piece down by 1 row
                for i, piece in enumerate(cur_piece):
                    row, col, block_index = piece
                    cur_piece[i] = (row + 1, col, block_index)
                
                return True

            return False

    #drops block all the way down
    def drop(self, cur_piece: tetrominoes, temp_board: List[List[int]] = None) -> None:
        if temp_board:
            while self.move_down(cur_piece, temp_board):
                pass
        else:
            while self.move_down(cur_piece):
                pass
                
    #move current piece right 1 returns True if sucessfully moved down
    def move_horizontal(self, cur_piece: tetrominoes, dc: int, temp_board: List[List[int]] = None) -> bool:
        #checks if every block can move right
        if temp_board:
            if self.check_valid(tetromino = cur_piece, dc = dc, temp_board=temp_board):
                #updates the cur_piece right by 1 col
                for i, piece in enumerate(cur_piece):
                    row, col, block_index = piece
                    cur_piece[i] = (row, col + dc, block_index)

                return True

            return False
    
        if self.check_valid(tetromino = cur_piece, dc = dc):
            #updates the cur_piece right by 1 col
            for i, piece in enumerate(cur_piece):
                row, col, block_index = piece
                cur_piece[i] = (row, col + dc, block_index)

            return True

        return False
    
    #check if row,col position is valid within the grid
    def check_valid(self, tetromino: tetrominoes = None, dr: int = 0, dc: int = 0, temp_board: List[List[int]] = None) -> bool:
        if temp_board:
            if tetromino:
                for row, col, _ in tetromino:
                    new_row = row + dr
                    new_col = col + dc
                    
                    if ((new_row < 0 or new_row >= 20) or (new_col < 0 or new_col >= 10) or
                            (temp_board[new_row][new_col] != -1)):
                        return False
            return True
        
        if tetromino:
            for row, col, _ in tetromino:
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

    
    def rotate(self, cur_piece: tetrominoes, clockwise: bool, real: bool = False) -> bool:
        """
        rotates block clockwise or anticlockwise in place and finds a valid position
        returns if rotation was sucessful
        """
        if cur_piece[0][2] == 3:
            return

        center = cur_piece[1]  # Rotate around the second block
        new_piece = []

        for block in cur_piece:
            rel_row, rel_col = block[0] - center[0], block[1] - center[1]
            if clockwise:
                new_row, new_col = center[0] - rel_col, center[1] + rel_row
            else:
                new_row, new_col = center[0] + rel_col, center[1] - rel_row
            new_piece.append((new_row, new_col, block[2]))

        offsets = [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]

        for offset_row, offset_col in offsets:
            if self.check_valid(tetromino=new_piece, dr = offset_row, dc = offset_col):
                rotated_piece = [(block[0] + offset_row, block[1] + offset_col, block[2]) for block in new_piece]
                if real:
                    self.cur_piece = rotated_piece
                else:
                    # Update the original piece with the rotated coordinates
                    for i, block in enumerate(rotated_piece):
                        cur_piece[i] = block
                return True

        return False  # Rotation not possible
    
    #locks the piece in.
    def lock_piece(self):
        for row, col, i in self.cur_piece:
            self.board[row][col] = i
        
        return self.initialize_piece()

    def clear_lines(self):
        filtered_array = [row for row in self.board if -1 in row]
        removed_rows_count = 20 - len(filtered_array)
        self.board = [[-1] * 10 for _ in range(removed_rows_count)] + filtered_array
        return removed_rows_count
    


    # region function to train AI
    
    def generate_all_states(self) -> List[Tuple[List[List[int]],List[int]]]:
        """
        Generate all possible final board states 
        Returns a tuple which is the list of 20 x 10 board states and the moves to achieve that state
        """
        # print("🔄 Starting generate_all_states...")
        # print(f"Current piece: {self.cur_piece}")
        
        rotations = self.generate_rotations()
        # print(f"Found {len(rotations)} rotations")
        states = []

        for block, moveSet in rotations:
            #move left
            temp = block[:]
            tempMoveSet = moveSet[:]

            temp2 = temp[:]
            self.drop(temp2)
            states.append((self.get_board_with_piece(temp2), tempMoveSet[:] + [3]))

            #move left
            while self.move_horizontal(temp, -1):
                tempMoveSet.append(0)
                temp2 = temp[:]
                self.drop(temp2)
                states.append((self.get_board_with_piece(temp2), tempMoveSet[:] + [3]))

            #move right
            temp = block[:]
            tempMoveSet = moveSet[:]

            while self.move_horizontal(temp, 1):
                tempMoveSet.append(1)
                temp2 = temp[:]
                self.drop(temp2)
                states.append((self.get_board_with_piece(temp2), tempMoveSet[:] + [3]))
        
        # print(f"✅ Generated {len(states)} total states")
        return states

    def generate_rotations(self, nextPiece: bool = False) -> List[Tuple[tetrominoes, List[int]]]:
        """
        Return a list of all rotations and the resulting indicies
        """
        if nextPiece:
            temp_piece = self.next_piece[:]
        else:
            temp_piece = self.cur_piece[:]
        moveSet = []

        rotations = [(temp_piece[:], moveSet.copy())]

        if temp_piece[0][2] == 3:
            n = 0
        elif temp_piece[0][2] in (0,4,6):
            n = 1
        else:
            n = 3

        for _ in range(n):
            if self.rotate(temp_piece, True, False):
                moveSet.append(2)
                rotations.append((temp_piece[:], moveSet.copy()))
        
        # print(rotations)
                    
        return rotations
    
    def get_board_with_piece(self, cur_piece: tetrominoes, temp_board: List[List[int]] = None) -> List[List[int]]:
        """
        Returns a deep copy of the current board with cur_piece blocks placed on it.
        """

        if temp_board:
            board = temp_board
        else:
            board = self.board

        # Make a deep copy of the board
        board_copy = [row[:] for row in board]
        for row, col, idx in cur_piece:
            if 0 <= row < 20 and 0 <= col < 10:
                board_copy[row][col] = idx
        return board_copy

    def generate_next_states(self, states: List[Tuple[List[List[int]],List[int]]]) -> List[Tuple[List[List[int]],List[int]]]:
        """
        generate all possible board states with next piece
        This will be used to evaluate any move, but the move set is not important as each new
        piece will be evaluated again
        """
        rotations = self.generate_rotations(nextPiece=True)

        next_states = []

        for state in states:
            temp_board = state[0]
            tempMoveSet = state[1]

            for block, moveSet in rotations:
               
                temp = block[:]
                temp2 = temp[:]

                self.drop(temp2, temp_board)
                next_states.append((self.get_board_with_piece(temp2, temp_board), tempMoveSet))

                #move left
                while self.move_horizontal(temp, -1, temp_board):
                    temp2 = temp[:]
                    self.drop(temp2, temp_board)
                    next_states.append((self.get_board_with_piece(temp2, temp_board), tempMoveSet))
                
                #move right
                temp = block[:]
                temp2 = temp[:]

                while self.move_horizontal(temp, 1, temp_board):
                    temp2 = temp[:]
                    self.drop(temp2, temp_board)
                    next_states.append((self.get_board_with_piece(temp2, temp_board), tempMoveSet))
        
        return next_states


   

    def print_board_to_file(self, board: list[list[int]], moveSet: list[int], filename: str = "tetris_output.txt"):
        """
        Print a 20x10 Tetris board to a text file.
        -1 is empty, 0-6 are filled blocks.
        """
        with open(filename, 'a') as f:
            f.write(f"Move set: {moveSet}\n")
            for row in board:
                line = ""
                for cell in row:
                    if cell == -1:
                        line += ". "
                    else:
                        line += f"{cell} "
                f.write(line + "\n")
            f.write("\n")  # Add blank line between boards
    
    # endregion




