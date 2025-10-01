
import kivy
from kivy.app import App
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import ObjectProperty, BooleanProperty, NumericProperty
from kivy.clock import Clock
from kivy.uix.screenmanager import ScreenManager, Screen

from board import Board
from cell import Cell

kivy.require('2.1.0')

class CellWidget(Button):
    cell = ObjectProperty(None)
    long_press_triggered = BooleanProperty(False)

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos) and not self.disabled:
            self.long_press_triggered = False
            Clock.schedule_once(self.on_long_press, 0.5)
            return super().on_touch_down(touch)
        return False

    def on_touch_up(self, touch):
        if self.collide_point(*touch.pos) and not self.disabled:
            Clock.unschedule(self.on_long_press)
            if not self.long_press_triggered:
                self.on_short_press()
            return super().on_touch_up(touch)
        return False

    def on_long_press(self, dt):
        self.long_press_triggered = True
        game_widget = self.parent
        game_widget.flag_cell(self.cell)

    def on_short_press(self):
        if self.cell.is_revealed or self.cell.is_flagged:
            return
        game_widget = self.parent
        game_widget.reveal_cell(self.cell)

class MinesweeperGame(GridLayout):
    board_size = NumericProperty(10)
    num_mines = NumericProperty(10)

    def start_game(self):
        self.clear_widgets()
        # Ensure mines are less than total cells
        if self.num_mines >= self.board_size * self.board_size:
            self.num_mines = self.board_size * self.board_size - 1

        self.board = Board(self.board_size, self.num_mines)
        self.cols = self.board_size

        for i in range(self.board_size):
            for j in range(self.board_size):
                cell_logic = self.board.grid[i][j]
                cell_widget = CellWidget(cell=cell_logic)
                self.add_widget(cell_widget)
        self.update_ui()

    def reveal_cell(self, cell):
        self.board.reveal(cell.i, cell.j)
        self.update_ui()

        if cell.is_mine and cell.is_revealed:
            self.reveal_all()
            self.show_game_over_popup(is_win=False)
        elif self.board.check_win():
            self.reveal_all()
            self.show_game_over_popup(is_win=True)

    def flag_cell(self, cell):
        self.board.flag(cell.i, cell.j)
        self.update_ui()

    def update_ui(self):
        for child in self.children:
            if isinstance(child, CellWidget):
                cell = child.cell
                if cell.is_revealed:
                    child.disabled = True
                    if cell.is_mine:
                        child.text = 'X'
                        child.background_color = (1, 0, 0, 1)
                    else:
                        child.text = str(cell.adjacent_mines) if cell.adjacent_mines > 0 else ''
                        child.background_normal = ''
                        child.background_color = (0.7, 0.7, 0.7, 1)
                else:
                    child.disabled = False
                    child.background_normal = ''
                    if cell.is_flagged:
                        child.text = 'F'
                        child.background_color = (1, 1, 0, 1)
                    else:
                        child.text = ''
                        child.background_color = (0.9, 0.9, 0.9, 1)

    def reveal_all(self):
        for row in self.board.grid:
            for cell in row:
                cell.is_revealed = True
        self.update_ui()

    def show_game_over_popup(self, is_win):
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)
        message = "GOOD JOB!" if is_win else "BOOM! Game Over."
        content.add_widget(Label(text=message, font_size='20sp'))
        restart_button = Button(text='New Game', size_hint_y=None, height=50)
        content.add_widget(restart_button)

        popup = Popup(title='Game Finished', content=content, size_hint=(0.75, 0.4), auto_dismiss=False)
        
        # When button is pressed, go back to settings screen and dismiss popup
        def go_to_settings(instance):
            App.get_running_app().root.current = 'settings'
            popup.dismiss()

        restart_button.bind(on_press=go_to_settings)
        popup.open()

# --- New Screen Management Classes ---

class SettingsScreen(Screen):
    pass

class GameScreen(Screen):
    def on_pre_enter(self, *args):
        # This is called before the screen is shown. Start the game.
        self.ids.game_widget.start_game()

class MinesweeperManager(ScreenManager):
    pass

class MinesweeperApp(App):
    def build(self):
        # The root widget is now the ScreenManager
        return MinesweeperManager()

if __name__ == '__main__':
    MinesweeperApp().run()
