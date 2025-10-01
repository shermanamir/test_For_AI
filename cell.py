
class Cell:
    """
    The cell class.
    This class is responsible for managing a single cell's state.
    """
    def __init__(self, i, j):
        """
        Initializes the cell with the given coordinates.
        """
        self.i = i
        self.j = j
        self.is_mine = False
        self.is_revealed = False
        self.is_flagged = False
        self.adjacent_mines = 0
