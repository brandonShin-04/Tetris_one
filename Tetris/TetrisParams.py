from typing import List

import numpy as np

NUM_COLUMNS = 10
NUM_ROWS = 20
SCORING_VECTOR = [0, 40, 100, 300, 1200, 2400]

class TetrisParams:
    def __init__(self, board: List[List[int]]):
        self.board = board
        try:
            # initiate matrix - convert to binary: -1 -> 0 (empty), anything else -> 1 (filled)
            self.matrix = np.where(np.array(self.board) == -1, 0, 1)
            # sum of heights of all columns
            self.agg_height = self.get_aggregate_height()
            # total number of holes in the matrix
            self.total_holes = self.get_total_holes()
            # bumpiness of the tetris instance
            self.bumpiness = self.get_bumpiness()
            # total number of empty columns in the matrix
            self.num_pits = self.get_num_pits()
            # height of the deepest well
            self.max_well = self.get_max_well()
            # number of columns with atleast one hole
            self.num_col_with_holes = self.get_num_column_with_holes()
            # number of row transitions i.e. block to hole and vice-versa transitions in a row
            self.row_transitions = self.get_row_transitions()
            # number of column transitions i.e. block to hole and vice-versa transitions in a column
            self.col_transitions = self.get_col_transitions()
            # score achieved in the this Tetris instance
            self.score_achieved = 0
            if self.get_num_lines_cleared() < len(SCORING_VECTOR):
                self.score_achieved = SCORING_VECTOR[self.get_num_lines_cleared()]
            else:
                print(self.get_num_lines_cleared())
                self._print_board_ascii()
                self.score_achieved = 0
        except Exception as e:
            print(f"Error initializing TetrisParams: {e}")
            self._print_board_ascii()
            raise

    def _print_board_ascii(self):
        """Print the board in ASCII art style for debugging"""
        print("\nTETRIS BOARD DEBUG:")        
        for row in self.matrix:
            line = ""
            for cell in row:
                if cell == 0:
                    line += ". "
                else:
                    line += f"{cell} "
            print(line)
        print()

        self.print_all_params()

    def print_all_params(self):
        """Print all calculated parameters with descriptions and values"""
        print("\n" + "="*60)
        print("TETRIS PARAMETERS ANALYSIS")
        print("="*60)
        print(f"Aggregate Height: {self.agg_height}")
        print("  - Sum of heights of all columns")
        print(f"Total Holes: {self.total_holes}")
        print("  - Total number of holes in the matrix")
        print(f"Bumpiness: {self.bumpiness}")
        print("  - Sum of height differences between adjacent columns")
        print(f"Number of Pits: {self.num_pits}")
        print("  - Total number of empty columns")
        print(f"Max Well: {self.max_well}")
        print("  - Height of the deepest well")
        print(f"Columns with Holes: {self.num_col_with_holes}")
        print("  - Number of columns with at least one hole")
        print(f"Row Transitions: {self.row_transitions}")
        print("  - Block to hole transitions in rows")
        print(f"Column Transitions: {self.col_transitions}")
        print("  - Block to hole transitions in columns")
        print(f"Score Achieved: {self.score_achieved}")
        print("  - Score from lines cleared")
        print("="*60)
        print(f"Lines Cleared: {self.get_num_lines_cleared()}")
        print(f"Highest Peak: {self.get_highest_peak()}")
        print("="*60 + "\n")

    def get_peaks(self):
        # position of max index in each column
        peaks = np.argmax(self.matrix, axis=0)
        # set peaks with 0 height as 20
        peaks[peaks == 0] = len(self.matrix)
        # take compliment of the current peak values to get heights of each columns
        peaks = len(self.matrix) * np.ones(peaks.shape) - peaks
        # return heights
        return np.array(peaks, dtype=int)

    def get_highest_peak(self):
        # get max height
        return np.max(self.get_peaks())

    def get_aggregate_height(self):
        # get sum of all heights
        return np.sum(self.get_peaks())

    # get number of holes in each column
    def get_holes(self):
        # initialize empty list
        holes_per_col = list()
        # get heights of each list
        peaks = self.get_peaks()
        # iterate though columns
        for i in range(NUM_COLUMNS):
            # append to the list the number of holes in each column
            holes_per_col.append(peaks[i] - np.sum(self.matrix[-peaks[i]:, i]) if peaks[i] != 0 else 0)
        # return list of holes in each column
        return holes_per_col

    # get total number of holes in the matrix
    def get_total_holes(self):
        holes_per_col = np.array(self.get_holes())
        return np.sum(holes_per_col)

    # get number of columns with atleast one hole
    def get_num_column_with_holes(self):
        return np.count_nonzero(np.array(self.get_holes()))

    # get number of block to hole and vice-versa transitions in a row
    def get_row_transitions(self):
        # intialize as 0
        transitions_sum = 0
        # start from the max height of the tetris instance to ignore empty rows
        max_height = NUM_ROWS - self.get_highest_peak()
        # iterate through each row
        for i in range(max_height, NUM_ROWS, 1):
            # iterate through each column
            for j in range(1, NUM_COLUMNS, 1):
                # transition = XOR of the occupance of previous column cell to current column cell
                transitions_sum += self.matrix[i, j - 1] ^ self.matrix[i, j]
        # return total number of transitions
        return transitions_sum

    # get number of block to hole and vice-versa transitions in a column
    def get_col_transitions(self):
        # intialize as 0
        transitions_sum = 0
        # start from the peak of each column to ignore empty rows on top
        peaks = self.get_peaks()
        # iterate through each column
        for i in range(NUM_COLUMNS):
            # iterate through each row
            for j in range(NUM_ROWS - peaks[i], NUM_ROWS):
                # transition = XOR of the occupance of previous row cell to current row cell
                transitions_sum += self.matrix[j - 1, i] ^ self.matrix[j, i]
        # return total number of transitions
        return transitions_sum

    # bumpiness is the sum of the differences in consecutive heights
    def get_bumpiness(self):
        # get heights of each column
        peaks = self.get_peaks()
        # initialize as 0
        bumpiness = 0
        # iterate through columns
        for i in range(1, NUM_COLUMNS):
            bumpiness += abs(peaks[i] - peaks[i - 1])
        # return total
        return bumpiness

    # get number of columns with no blocks
    def get_num_pits(self):
        return NUM_COLUMNS - np.count_nonzero(np.sum(self.matrix, axis=0))

    # get depth of wells in each column if any
    def get_wells(self):
        # get heights of each column
        peaks = self.get_peaks()
        # initialize well depth as 0 for each column
        well_depth = [0 for _ in range(NUM_COLUMNS)]

        """
        max(x, 0)   ->  means rectified linear unit function (ReLU)
                        basically, it returns x if x > 0 else 0
        """

        # special case for first and last column
        well_depth[0] = max((peaks[1] - peaks[0]), 0)
        well_depth[NUM_COLUMNS - 1] = max((peaks[NUM_COLUMNS - 2] - peaks[NUM_COLUMNS - 1]), 0)

        # iterate through 2nd column to (n-1)th column
        for i in range(1, NUM_COLUMNS - 1):
            # depth wrt prev column
            well_before = max(peaks[i - 1] - peaks[i], 0)
            # depth wrt next column
            well_after = max(peaks[i + 1] - peaks[i], 0)
            # max depth out of the two
            well_depth[i] = max(well_before, well_after)

        # return depth of each column
        return well_depth

    # get max depth 
    def get_max_well(self):
        return np.max(self.get_wells())

    # get number of lines cleared in the Tetris instance
    def get_num_lines_cleared(self):
        # get sum of each row
        row_sums = np.sum(self.matrix, axis=1)
        # initialize as 0
        num_lines = 0
        # iterate through each row
        for r in row_sums:
            # increment number of cleared lines if sum for the row is same as number of columns
            num_lines += 1 if r == NUM_COLUMNS else 0
        # return the total number of lines
        return num_lines

    # return all the calculations as a tuple
    def return_all_params(self):

        """
        Note:   here, all the un-desirable attributes are put with '-' signs as a 
                fix, because after few trail runs, I observed that most generations
                were being initialized with positive weights, thus in-order save
                few generation cycles I negated these attributes by default. 
        """

        return (-self.agg_height, -self.total_holes, -self.bumpiness,
                -self.num_pits, -self.max_well, -self.num_col_with_holes,
                -self.row_transitions, -self.col_transitions, self.score_achieved)