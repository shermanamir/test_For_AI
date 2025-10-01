
import pygame

class InputDialog:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((400, 250))
        pygame.display.set_caption("Game Settings")
        self.font = pygame.font.SysFont(None, 36)
        self.size_text = "10"
        self.mines_text = "10"
        self.active_input = "size"
        self.size_input_rect = pygame.Rect(200, 50, 140, 32)
        self.mines_input_rect = pygame.Rect(200, 100, 140, 32)
        self.ok_button_rect = pygame.Rect(150, 170, 100, 40)

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None, None
                
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self.ok_button_rect.collidepoint(event.pos):
                        if self.size_text and self.mines_text: # Ensure not empty
                            return int(self.size_text), int(self.mines_text)
                    elif self.size_input_rect.collidepoint(event.pos):
                        self.active_input = "size"
                    elif self.mines_input_rect.collidepoint(event.pos):
                        self.active_input = "mines"

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                         if self.size_text and self.mines_text:
                            return int(self.size_text), int(self.mines_text)
                    elif event.key == pygame.K_TAB:
                        self.active_input = "mines" if self.active_input == "size" else "size"
                    elif event.key == pygame.K_BACKSPACE:
                        if self.active_input == "size":
                            self.size_text = self.size_text[:-1]
                        else:
                            self.mines_text = self.mines_text[:-1]
                    else:
                        # Allow only numeric input
                        if event.unicode.isnumeric():
                            if self.active_input == "size":
                                self.size_text += event.unicode
                            else:
                                self.mines_text += event.unicode

            self.draw()

    def draw(self):
        self.screen.fill((255, 255, 255))

        # Colors
        active_color = pygame.Color('dodgerblue2')
        inactive_color = pygame.Color('gray50')

        # Size input
        size_label = self.font.render("Board Size:", True, (0, 0, 0))
        self.screen.blit(size_label, (50, 50))
        size_color = active_color if self.active_input == "size" else inactive_color
        pygame.draw.rect(self.screen, size_color, self.size_input_rect, 2)
        size_text_surf = self.font.render(self.size_text, True, (0, 0, 0))
        self.screen.blit(size_text_surf, (self.size_input_rect.x + 5, self.size_input_rect.y + 5))

        # Mines input
        mines_label = self.font.render("Mines:", True, (0, 0, 0))
        self.screen.blit(mines_label, (50, 100))
        mines_color = active_color if self.active_input == "mines" else inactive_color
        pygame.draw.rect(self.screen, mines_color, self.mines_input_rect, 2)
        mines_text_surf = self.font.render(self.mines_text, True, (0, 0, 0))
        self.screen.blit(mines_text_surf, (self.mines_input_rect.x + 5, self.mines_input_rect.y + 5))

        # OK button
        pygame.draw.rect(self.screen, (0, 200, 0), self.ok_button_rect)
        ok_text = self.font.render("OK", True, (255, 255, 255))
        ok_text_rect = ok_text.get_rect(center=self.ok_button_rect.center)
        self.screen.blit(ok_text, ok_text_rect)

        pygame.display.flip()
