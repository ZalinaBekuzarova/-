import tkinter as tk
from game import GameWindow

FONT = ("Arial", 12)


class MenuWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Парные карточки — меню")
        self.root.geometry("420x320")
        self.build_ui()

    def build_ui(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        tk.Label(
            self.root,
            text="Парные карточки",
            font=("Arial", 18, "bold")
        ).pack(pady=20)

        tk.Button(
            self.root,
            text="Поле 3×4 (6 пар, 15 ходов)",
            font=FONT,
            width=30,
            command=lambda: self.start_game(3, 4, 15)
        ).pack(pady=8)

        tk.Button(
            self.root,
            text="Поле 4×4 (8 пар, 19 ходов)",
            font=FONT,
            width=30,
            command=lambda: self.start_game(4, 4, 19)
        ).pack(pady=8)

        tk.Button(
            self.root,
            text="Выход",
            font=FONT,
            width=30,
            command=self.root.destroy
        ).pack(pady=20)

    def start_game(self, rows, cols, move_limit):
        for widget in self.root.winfo_children():
            widget.destroy()

        GameWindow(
            self.root,
            rows,
            cols,
            move_limit,
            on_exit=self.build_ui
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = MenuWindow(root)
    root.mainloop()