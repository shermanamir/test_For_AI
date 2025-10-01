
import pygame

class Display:
    """
    The display class, with robust clipping to prevent scrollbar overlap.
    """
    def __init__(self, board):
        self.board = board
        self.cell_size = 30
        self.font = pygame.font.SysFont(None, 36)

        self.total_width = self.board.size * self.cell_size
        self.total_height = self.board.size * self.cell_size

        max_screen_width = 1200
        max_screen_height = 800
        self.screen_width = min(self.total_width, max_screen_width)
        self.screen_height = min(self.total_height, max_screen_height)

        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height), pygame.RESIZABLE)
        pygame.display.set_caption("Minesweeper")

        self.camera_x = 0.0
        self.camera_y = 0.0

        self.scrollbar_size = 15
        self.h_scrollbar_visible = False
        self.v_scrollbar_visible = False
        
        self.h_slider_float_width = 0
        self.v_slider_float_height = 0
        self.h_slider_rect = pygame.Rect(0,0,0,0)
        self.v_slider_rect = pygame.Rect(0,0,0,0)

        self.dragging_h_slider = False
        self.dragging_v_slider = False
        self.update_scrollbars()

        self.yes_rect = None
        self.no_rect = None

    def update_scrollbars(self):
        """ Recalculate scrollbar visibility and slider positions, handling dependencies. """
        # Iteratively check for scrollbar visibility to handle dependencies
        h_vis = self.total_width > self.screen_width
        v_vis = self.total_height > self.screen_height
        for _ in range(2): # Loop twice to ensure stability
            view_width = self.screen_width - (self.scrollbar_size if v_vis else 0)
            view_height = self.screen_height - (self.scrollbar_size if h_vis else 0)
            h_vis = self.total_width > view_width
            v_vis = self.total_height > view_height

        self.h_scrollbar_visible = h_vis
        self.v_scrollbar_visible = v_vis

        view_width = self.screen_width - (self.scrollbar_size if self.v_scrollbar_visible else 0)
        view_height = self.screen_height - (self.scrollbar_size if self.h_scrollbar_visible else 0)

        if self.h_scrollbar_visible:
            if self.total_width > view_width:
                self.h_slider_float_width = view_width * (view_width / self.total_width)
                slider_track_width = view_width - self.h_slider_float_width
                max_camera_x = self.total_width - view_width
                if max_camera_x > 0:
                    scroll_percentage = self.camera_x / max_camera_x
                    slider_x = scroll_percentage * slider_track_width
                    self.h_slider_rect = pygame.Rect(int(slider_x), self.screen_height - self.scrollbar_size, int(self.h_slider_float_width), self.scrollbar_size)

        if self.v_scrollbar_visible:
            if self.total_height > view_height:
                self.v_slider_float_height = view_height * (view_height / self.total_height)
                slider_track_height = view_height - self.v_slider_float_height
                max_camera_y = self.total_height - view_height
                if max_camera_y > 0:
                    scroll_percentage = self.camera_y / max_camera_y
                    slider_y = scroll_percentage * slider_track_height
                    self.v_slider_rect = pygame.Rect(self.screen_width - self.scrollbar_size, int(slider_y), self.scrollbar_size, int(self.v_slider_float_height))

    def handle_event(self, event):
        """ Handle events for scrolling and resizing, ensuring camera stays in bounds. """
        if event.type == pygame.VIDEORESIZE:
            self.screen_width = event.w
            self.screen_height = event.h
            self.screen = pygame.display.set_mode((self.screen_width, self.screen_height), pygame.RESIZABLE)
            self.update_scrollbars() # Update visibility first
            
            view_width = self.screen_width - (self.scrollbar_size if self.v_scrollbar_visible else 0)
            view_height = self.screen_height - (self.scrollbar_size if self.h_scrollbar_visible else 0)
            self.camera_x = max(0, min(self.camera_x, self.total_width - view_width))
            self.camera_y = max(0, min(self.camera_y, self.total_height - view_height))
            self.update_scrollbars() # Update positions after camera adjustment

        view_width = self.screen_width - (self.scrollbar_size if self.v_scrollbar_visible else 0)
        view_height = self.screen_height - (self.scrollbar_size if self.h_scrollbar_visible else 0)

        if event.type == pygame.MOUSEWHEEL and self.v_scrollbar_visible:
            self.camera_y -= event.y * 20
            self.camera_y = max(0, min(self.camera_y, self.total_height - view_height))
            self.update_scrollbars()

        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.h_scrollbar_visible and self.h_slider_rect.collidepoint(event.pos):
                self.dragging_h_slider = True
            if self.v_scrollbar_visible and self.v_slider_rect.collidepoint(event.pos):
                self.dragging_v_slider = True
        
        if event.type == pygame.MOUSEBUTTONUP:
            self.dragging_h_slider = False
            self.dragging_v_slider = False

        if event.type == pygame.MOUSEMOTION:
            dragged = False
            if self.dragging_h_slider:
                dx = event.rel[0]
                slider_track_width = view_width - self.h_slider_float_width
                if slider_track_width > 0:
                    scroll_ratio = (self.total_width - view_width) / slider_track_width
                    self.camera_x += dx * scroll_ratio
                    self.camera_x = max(0, min(self.camera_x, self.total_width - view_width))
                    dragged = True
            if self.dragging_v_slider:
                dy = event.rel[1]
                slider_track_height = view_height - self.v_slider_float_height
                if slider_track_height > 0:
                    scroll_ratio = (self.total_height - view_height) / slider_track_height
                    self.camera_y += dy * scroll_ratio
                    self.camera_y = max(0, min(self.camera_y, self.total_height - view_height))
                    dragged = True
            if dragged:
                self.update_scrollbars()

    def draw(self):
        """ Draws the game board, clipping it to avoid scrollbar overlap. """
        self.screen.fill((180, 180, 180))
        
        view_width = self.screen_width - (self.scrollbar_size if self.v_scrollbar_visible else 0)
        view_height = self.screen_height - (self.scrollbar_size if self.h_scrollbar_visible else 0)
        view_rect = pygame.Rect(0, 0, view_width, view_height)

        self.screen.set_clip(view_rect)

        start_col = int(self.camera_x // self.cell_size)
        end_col = int((self.camera_x + view_width) // self.cell_size) + 1
        start_row = int(self.camera_y // self.cell_size)
        end_row = int((self.camera_y + view_height) // self.cell_size) + 1

        for i in range(start_col, min(end_col, self.board.size)):
            for j in range(start_row, min(end_row, self.board.size)):
                cell = self.board.grid[i][j]
                screen_x = i * self.cell_size - self.camera_x
                screen_y = j * self.cell_size - self.camera_y
                rect = pygame.Rect(screen_x, screen_y, self.cell_size, self.cell_size)

                if cell.is_revealed:
                    if cell.is_mine:
                        pygame.draw.rect(self.screen, (255, 0, 0), rect)
                    else:
                        pygame.draw.rect(self.screen, (200, 200, 200), rect)
                        if cell.adjacent_mines > 0:
                            text = self.font.render(str(cell.adjacent_mines), True, (0, 0, 0))
                            self.screen.blit(text, text.get_rect(center=rect.center))
                else:
                    pygame.draw.rect(self.screen, (100, 100, 100), rect)
                    if cell.is_flagged:
                        flag_text = self.font.render("F", True, (255, 255, 0))
                        self.screen.blit(flag_text, flag_text.get_rect(center=rect.center))

                pygame.draw.rect(self.screen, (0, 0, 0), rect, 1)

        self.screen.set_clip(None)

        self.draw_scrollbars()
        pygame.display.flip()

    def draw_scrollbars(self):
        if self.h_scrollbar_visible:
            bar_rect = pygame.Rect(0, self.screen_height - self.scrollbar_size, self.screen_width, self.scrollbar_size)
            pygame.draw.rect(self.screen, (220, 220, 220), bar_rect)
            pygame.draw.rect(self.screen, (100, 100, 100), self.h_slider_rect)
        if self.v_scrollbar_visible:
            bar_rect = pygame.Rect(self.screen_width - self.scrollbar_size, 0, self.scrollbar_size, self.screen_height)
            pygame.draw.rect(self.screen, (220, 220, 220), bar_rect)
            pygame.draw.rect(self.screen, (100, 100, 100), self.v_slider_rect)

    def draw_game_over_screen(self, won):
        overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))

        if won:
            line1 = self.font.render("GOOD JOB", True, (255, 255, 255))
            line2 = self.font.render("Do you want to play again?", True, (255, 255, 255))
        else:
            line1 = self.font.render("BOOM", True, (255, 255, 255))
            line2 = self.font.render("Do you want to try again?", True, (255, 255, 255))
        
        line1_rect = line1.get_rect(center=(self.screen_width / 2, self.screen_height / 2 - 50))
        line2_rect = line2.get_rect(center=(self.screen_width / 2, self.screen_height / 2 - 10))
        self.screen.blit(line1, line1_rect)
        self.screen.blit(line2, line2_rect)

        self.yes_rect = pygame.Rect(self.screen_width / 2 - 100, self.screen_height / 2 + 40, 80, 40)
        self.no_rect = pygame.Rect(self.screen_width / 2 + 20, self.screen_height / 2 + 40, 80, 40)
        pygame.draw.rect(self.screen, (0, 255, 0), self.yes_rect)
        pygame.draw.rect(self.screen, (255, 0, 0), self.no_rect)
        
        yes_text = self.font.render("Yes", True, (0, 0, 0))
        no_text = self.font.render("No", True, (0, 0, 0))
        self.screen.blit(yes_text, yes_text.get_rect(center=self.yes_rect.center))
        self.screen.blit(no_text, no_text.get_rect(center=self.no_rect.center))

        pygame.display.flip()

    def show_goodbye_message(self):
        self.screen.fill((0, 0, 0))
        text = self.font.render("good by", True, (255, 255, 255))
        text_rect = text.get_rect(center=(self.screen_width / 2, self.screen_height / 2))
        self.screen.blit(text, text_rect)
        pygame.display.flip()
