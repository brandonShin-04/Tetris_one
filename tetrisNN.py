import numpy as np
import torch
import torch.nn as nn

class TetrisNN(nn.Module):
    def __init__(self, input_size, output_size):
        super(TetrisNN, self).__init__()
        self.fc = nn.Sequential(
            nn.Linear(input_size, 128),
            nn.ReLU(),
            nn.Linear(128, output_size)
        )
        
    def forward(self, x):
        return self.fc(x)
    
    def get_game_state(self, board, current_piece, next_piece):
        board_np = np.array(board)
        board_flat = board_np.flatten()  # shape (200,)
        state = list(board_flat) + [current_piece, next_piece]
        state_tensor = torch.tensor(state, dtype=torch.float32)
        return state_tensor


