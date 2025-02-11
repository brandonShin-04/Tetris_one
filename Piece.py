from pygame import Rect

class Piece:

# 0 - I   1 - J   2 - L   3 - O   4 - S   5 - T   6 - Z
    colors = [
        (0, 255, 255),   # 0 - I (Cyan)
        (0, 0, 255),     # 1 - J (Blue)
        (255, 127, 0),   # 2 - L (Orange)
        (255, 255, 0),   # 3 - O (Yellow)
        (0, 255, 0),     # 4 - S (Green)
        (128, 0, 128),   # 5 - T (Purple)
        (255, 0, 0)      # 6 - Z (Red)]
    ]

    shape = [
        [(1, 3), (1, 4), (1, 5), (1, 6)],  # 0 - I
        [(1, 3), (1, 4), (1, 5), (0, 3)],  # 1 - J
        [(1, 3), (1, 4), (1, 5), (0, 5)],  # 2 - L
        [(0, 4), (0, 5), (1, 4), (1, 5)],  # 3 - O
        [(0, 4), (1, 4), (0, 5), (1, 3)],  # 4 - S
        [(1, 3), (1, 4), (1, 5), (0, 4)],  # 5 - T
        [(0, 3), (1, 4), (0, 4), (1, 5)]   # 6 - Z
    ]

    def __init__(self, topleft, topright, block_length):
        self.topleft = topleft
        self.topright = topright
        self.block_length = int(block_length)

    # row corresponds to y value - col corresponds to x value
    # returns (rect, color) based on row,col
    def get_block(self, row, col, piece_index):
        #convert row,col to x,y values
        print(self.topleft, row, col, piece_index, self.block_length)
        x = self.topleft + (col * self.block_length)
        y = self.topright + (row * self.block_length)
        return (Rect(x,y, self.block_length, self.block_length), self.colors[piece_index])

    # Returns an array of (row,col, piece_index) based on block and spawn position
    def create_piece(self, piece_index):
        blocks = []
        for row, col in self.shape[piece_index]:
            blocks.append((row, col, piece_index))
        
        return blocks
