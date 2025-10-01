
import pygame
from board import Board
from display import Display

class Game:
    """
    The main game class, updated to handle scrolling.
    """
    def __init__(self, size, mines):
        pygame.init()
        self.board = Board(size, mines)
        self.display = Display(self.board)
        self.game_over = False
        self.game_won = False

    def run(self):
        """
        Runs the main game loop, handling events for gameplay and scrolling.
        """
        running = True
        while running:
            events = pygame.event.get()
            if self.game_over:
                self.display.draw_game_over_screen(self.game_won)
                for event in events:
                    if event.type == pygame.QUIT:
                        running = False
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        x, y = event.pos
                        if self.display.yes_rect and self.display.yes_rect.collidepoint(x, y):
                            return True  # Restart
                        if self.display.no_rect and self.display.no_rect.collidepoint(x, y):
                            self.display.show_goodbye_message()
                            pygame.time.wait(5000)
                            running = False
            else:
                for event in events:
                    if event.type == pygame.QUIT:
                        running = False
                    
                    # Let the display handle scrolling events
                    self.display.handle_event(event)

                    # Handle gameplay clicks
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        # Prevent clicks on scrollbars from affecting the game
                        on_h_bar = self.display.h_scrollbar_visible and event.pos[1] >= self.display.screen_height - self.display.scrollbar_size
                        on_v_bar = self.display.v_scrollbar_visible and event.pos[0] >= self.display.screen_width - self.display.scrollbar_size
                        if not on_h_bar and not on_v_bar:
                            self.handle_click(event.pos[0], event.pos[1])

                self.display.draw()

                if not self.game_over and self.board.check_win():
                    self.game_over = True
                    self.game_won = True

        pygame.quit()
        return False # Quit

    def handle_click(self, screen_x, screen_y):
        """
        Handles a mouse click, converting screen coordinates to board coordinates.
        """
        # Convert screen coordinates to world coordinates by adding camera offset
        world_x = screen_x + self.display.camera_x
        world_y = screen_y + self.display.camera_y

        # Force casting to int to prevent TypeError
        i = int(world_x // self.display.cell_size)
        j = int(world_y // self.display.cell_size)

        if i < 0 or i >= self.board.size or j < 0 or j >= self.board.size:
            return

        cell = self.board.grid[i][j]

        if pygame.mouse.get_pressed()[0]:  # Left click
            if not cell.is_flagged and not cell.is_revealed:
                self.board.reveal(i, j)
                if cell.is_mine:
                    self.game_over = True
                    self.game_won = False
                    for row in self.board.grid:
                        for c in row:
                            if c.is_mine:
                                c.is_revealed = True

        elif pygame.mouse.get_pressed()[2]:  # Right click
            if not cell.is_revealed:
                self.board.flag(i, j)
