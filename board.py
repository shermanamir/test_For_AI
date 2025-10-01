
import random
from cell import Cell

class Board:
    """
    The board class.
    This class is responsible for managing the game board.
    """
    def __init__(self, size, mines):
        """
        Initializes the board with the given size and number of mines.
        """
        self.size = size
        self.mines = mines
        self.grid = [[Cell(i, j) for j in range(size)] for i in range(size)]
        self.place_mines()
        self.calculate_adjacent_mines()

    def place_mines(self):
        """
        Places the mines on the board.
        """
        mine_positions = random.sample(range(self.size * self.size), self.mines)
        for pos in mine_positions:
            i = pos // self.size
            j = pos % self.size
            self.grid[i][j].is_mine = True

    def calculate_adjacent_mines(self):
        """
        Calculates the number of adjacent mines for each cell.
        """
        for i in range(self.size):
            for j in range(self.size):
                if not self.grid[i][j].is_mine:
                    count = 0
                    for x in range(max(0, i - 1), min(self.size, i + 2)):
                        for y in range(max(0, j - 1), min(self.size, j + 2)):
                            if self.grid[x][y].is_mine:
                                count += 1
                    self.grid[i][j].adjacent_mines = count

    def reveal(self, i, j):
        """
        Reveals the cell at the given coordinates using an iterative approach.
        """
        if self.grid[i][j].is_revealed or self.grid[i][j].is_flagged:
            return

        stack = [(i, j)]

        while stack:
            curr_i, curr_j = stack.pop()
            cell = self.grid[curr_i][curr_j]

            if cell.is_revealed:
                continue

            cell.is_revealed = True

            if cell.adjacent_mines == 0 and not cell.is_mine:
                for x in range(max(0, curr_i - 1), min(self.size, curr_i + 2)):
                    for y in range(max(0, curr_j - 1), min(self.size, curr_j + 2)):
                        if not self.grid[x][y].is_revealed and not self.grid[x][y].is_flagged:
                            stack.append((x, y))

    def flag(self, i, j):
        """
        Flags the cell at the given coordinates.
        """
        if not self.grid[i][j].is_revealed:
            self.grid[i][j].is_flagged = not self.grid[i][j].is_flagged

    def check_win(self):
        """
        Checks if the game has been won.
        """
        for i in range(self.size):
            for j in range(self.size):
                if not self.grid[i][j].is_mine and not self.grid[i][j].is_revealed:
                    return False
        return True
