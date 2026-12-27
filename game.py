import tkinter as tk
from pathlib import Path

from cards import Deck, IMAGE_FILES

BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "images (1)"

CARD_SIZE = 100
OPEN_COLOR = "#f0f0f0"
FONT = ("Arial", 12)


class Game:
    def __init__(self, rows, cols, move_limit):
        self.rows = rows
        self.cols = cols
        self.move_limit = move_limit
        self.moves = 0
        self.matched_pairs = 0
        self.total_pairs = (rows * cols) // 2

        self.deck = Deck(self.total_pairs)
        self.deck.prepare()

        self.first_card = None
        self.second_card = None
        self.is_busy = False
        self.game_over = False

    @property
    def cards(self):
        return self.deck.cards

    @property
    def back_color(self):
        return self.deck.back_color

    @property
    def moves_left(self):
        return self.move_limit - self.moves

    @property
    def pairs_left(self):
        return self.total_pairs - self.matched_pairs

    def make_move(self):
        self.moves += 1

    def check_pair(self):
        if self.first_card.image_id == self.second_card.image_id:
            self.first_card.is_matched = True
            self.second_card.is_matched = True
            self.matched_pairs += 1
            self.first_card = None
            self.second_card = None
            self.is_busy = False
            return True
        return False

    def result_text(self):
        if self.matched_pairs == self.total_pairs:
            return (
                f"Победа!\n"
                f"Ходов: {self.moves} из {self.move_limit}\n"
                f"Найдено пар: {self.matched_pairs}/{self.total_pairs}"
            )
        return (
            f"Поражение!\n"
            f"Ходов: {self.moves} из {self.move_limit}\n"
            f"Найдено пар: {self.matched_pairs}/{self.total_pairs}"
        )


class GameWindow(tk.Toplevel):
    def __init__(self, master, rows, cols, move_limit, on_exit):
        super().__init__(master)
        self.title("Парные карточки — игра")
        self.on_exit = on_exit

        self.game = Game(rows, cols, move_limit)

        self.images = {}
        self.images_back = None
        self.card_buttons = []

        self.load_images()
        self.build_ui()
        self.update_screen()

    def load_images(self):
        for filename in IMAGE_FILES:
            try:
                img = tk.PhotoImage(file=str(IMAGE_DIR / filename))
                w = img.width()
                h = img.height()
                factor = max(1, max(w, h) // CARD_SIZE)
                if factor > 1:
                    img = img.subsample(factor, factor)
                self.images[filename] = img
            except Exception as e:
                print(f"Не удалось загрузить {filename}: {e}")
                self.images[filename] = None

        back = tk.PhotoImage(width=CARD_SIZE, height=CARD_SIZE)
        back.put(self.game.back_color, to=(0, 0, CARD_SIZE, CARD_SIZE))
        self.images_back = back

    def build_ui(self):
        top_frame = tk.Frame(self)
        top_frame.pack(pady=10)

        self.moves_label = tk.Label(top_frame, text="", font=FONT)
        self.moves_label.pack(side=tk.LEFT, padx=10)

        self.pairs_label = tk.Label(top_frame, text="", font=FONT)
        self.pairs_label.pack(side=tk.LEFT, padx=10)

        grid_frame = tk.Frame(self)
        grid_frame.pack(pady=10)

        for index, card in enumerate(self.game.cards):
            row = index // self.game.cols
            col = index % self.game.cols

            btn = tk.Button(
                grid_frame,
                width=CARD_SIZE,
                height=CARD_SIZE,
                image=self.images_back,
                bg=self.game.back_color,
                command=lambda i=index: self.on_card_click(i)
            )
            btn.grid(row=row, column=col, padx=4, pady=4)
            self.card_buttons.append(btn)

        tk.Button(
            self,
            text="В меню",
            font=FONT,
            width=18,
            command=self.close_to_menu
        ).pack(pady=10)

    def close_to_menu(self):
        self.destroy()
        self.on_exit()

    def update_screen(self):
        self.moves_label.config(
            text=f"Ходы: {self.game.moves}/{self.game.move_limit}"
        )
        self.pairs_label.config(
            text=f"Пары: {self.game.matched_pairs}/{self.game.total_pairs}"
        )

        for index, card in enumerate(self.game.cards):
            btn = self.card_buttons[index]
            if card.is_open or card.is_matched:
                filename = IMAGE_FILES[card.image_id]
                img = self.images.get(filename)
                if img is not None:
                    btn.config(image=img, bg=OPEN_COLOR)
                else:
                    btn.config(text="?", bg=OPEN_COLOR)
            else:
                btn.config(image=self.images_back, text="", bg=self.game.back_color)

    def on_card_click(self, index):
        if self.game.game_over or self.game.is_busy:
            return

        card = self.game.cards[index]
        if card.is_open or card.is_matched:
            return

        card.is_open = True
        self.update_screen()

        if self.game.first_card is None:
            self.game.first_card = card
            return

        self.game.second_card = card
        self.game.is_busy = True
        self.game.make_move()
        self.update_screen()

        self.after(1000, self.process_pair)

    def process_pair(self):
        g = self.game

        if g.check_pair():
            self.update_screen()

            if g.matched_pairs == g.total_pairs:
                self.finish_game()
                return

            if g.moves >= g.move_limit and g.pairs_left > 0:
                self.finish_game()
                return
        else:
            g.first_card.is_open = False
            g.second_card.is_open = False
            g.first_card = None
            g.second_card = None
            g.is_busy = False
            self.update_screen()

            if g.moves >= g.move_limit and g.pairs_left > 0:
                self.finish_game()
                return

    def finish_game(self):
        self.game.game_over = True
        self.game.is_busy = True

        result_window = tk.Toplevel(self)
        result_window.title("Результат игры")
        result_window.geometry("320x220")

        tk.Label(
            result_window,
            text=self.game.result_text(),
            font=("Arial", 13),
            justify="center"
        ).pack(pady=25)

        tk.Button(
            result_window,
            text="Новая попытка",
            font=FONT,
            width=20,
            command=lambda: [result_window.destroy(), self.close_to_menu()]
        ).pack(pady=10)

        tk.Button(
            result_window,
            text="Выход",
            font=FONT,
            width=20,
            command=self.master.destroy
        ).pack(pady=5)