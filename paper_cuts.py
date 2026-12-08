"""Tkinter interface for Four Panel Paper Cuts."""

import tkinter as tk
from tkinter import ttk

from puzzle import BLUE_MARKS, MAX_CUTS, RED_MARKS, SIZE, Puzzle, count_marks


COLUMNS = "ABCDEFGH"
BACKGROUND = "#eeeae0"
PANEL = "#faf7ef"
PAPER = "#fffdf7"
INK = "#242e2b"
MUTED = "#535f59"
GRID = "#b8bdb2"
SELECTION = "#e2ede6"
ACCENT = "#12665b"
RED = "#b62d3d"
BLUE = "#235c9e"
GUIDANCE = "Click a piece to select it, then click an interior grid line to preview the cut."


def rectangle_label(piece):
    first = f"{COLUMNS[piece.left]}{piece.top + 1}"
    last = f"{COLUMNS[piece.right - 1]}{piece.bottom}"
    return f"{first}–{last}"


def cut_label(cut):
    axis, line = cut
    if axis == "vertical":
        return f"Columns {COLUMNS[line - 1]} / {COLUMNS[line]}"
    return f"Rows {line} / {line + 1}"


class PaperCutsApp:
    def __init__(self, root):
        self.root = root
        self.game = Puzzle()
        self.selected_piece = self.game.pieces[0]
        self.available_cuts = []
        self.hovered_cut = None
        self.board_geometry = None
        self.status = tk.StringVar(root)
        self.feedback = tk.StringVar(root)

        root.title("Four Panel Paper Cuts")
        root.geometry("850x640")
        root.minsize(660, 490)
        root.configure(background=BACKGROUND)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("Cut.TButton", background=ACCENT, foreground="white", padding=(12, 7))
        style.map(
            "Cut.TButton",
            background=[("disabled", "#e5e6e0"), ("pressed", "#0b4d45"), ("active", "#0f594f")],
            foreground=[("disabled", MUTED)],
        )
        style.configure("Undo.TButton", padding=(12, 7))

        surface = tk.Frame(root, background=BACKGROUND, padx=26, pady=20)
        surface.grid(sticky="nsew")
        surface.columnconfigure(0, weight=1)
        surface.rowconfigure(2, weight=1)

        tk.Label(
            surface, text="Four Panel Paper Cuts", background=BACKGROUND,
            foreground=INK, font=("TkDefaultFont", 24, "bold"),
        ).grid(row=0, columnspan=2, sticky="w")
        tk.Label(
            surface, text="Make four rectangles, each with one red circle and one blue diamond.",
            background=BACKGROUND, foreground=MUTED,
        ).grid(row=1, columnspan=2, sticky="w", pady=(1, 16))

        self.canvas = tk.Canvas(surface, background=BACKGROUND, highlightthickness=0)
        self.canvas.grid(row=2, column=0, sticky="nsew")
        self.canvas.bind("<Configure>", self.redraw)
        self.canvas.bind("<Button-1>", self.click_board)
        self.canvas.bind("<Motion>", self.move_on_board)
        self.canvas.bind("<Leave>", self.leave_board)

        controls = tk.Frame(surface, background=PANEL, padx=18, pady=16)
        controls.grid(row=2, column=1, sticky="new", padx=(22, 0))
        controls.columnconfigure(0, weight=1)

        tk.Label(
            controls, textvariable=self.status, background=PANEL,
            foreground=INK, font=("TkDefaultFont", 16, "bold"),
        ).grid(sticky="w", pady=(0, 13))

        self.piece_picker = self.add_picker(controls, "Piece", self.pick_piece)
        self.line_picker = self.add_picker(controls, "Cut line", self.pick_line)

        buttons = tk.Frame(controls, background=PANEL)
        buttons.grid(sticky="ew", pady=(4, 14))
        buttons.columnconfigure((0, 1), weight=1, uniform="actions")
        self.cut_button = ttk.Button(buttons, text="Cut", style="Cut.TButton", command=self.cut)
        self.cut_button.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        self.undo_button = ttk.Button(buttons, text="Undo", style="Undo.TButton", command=self.undo)
        self.undo_button.grid(row=0, column=1, sticky="ew", padx=(4, 0))

        tk.Label(
            controls, textvariable=self.feedback, background=PANEL,
            foreground=MUTED, justify="left", wraplength=190,
        ).grid(sticky="w")

        root.bind("<Control-z>", self.undo)
        self.refresh()

    def add_picker(self, parent, label, on_select):
        tk.Label(parent, text=label, background=PANEL, foreground=INK).grid(sticky="w")
        picker = ttk.Combobox(parent, state="readonly", width=20)
        picker.grid(sticky="ew", pady=(2, 11))
        picker.bind("<<ComboboxSelected>>", on_select)
        return picker

    def refresh(self):
        remaining = self.game.cuts_left
        self.hovered_cut = None
        self.piece_picker.configure(values=[rectangle_label(piece) for piece in self.game.pieces])
        self.piece_picker.current(self.game.pieces.index(self.selected_piece))

        piece = self.selected_piece
        self.available_cuts = []
        if remaining:
            self.available_cuts.extend(("vertical", line) for line in range(piece.left + 1, piece.right))
            self.available_cuts.extend(("horizontal", line) for line in range(piece.top + 1, piece.bottom))
        self.line_picker.configure(
            values=[cut_label(cut) for cut in self.available_cuts],
            state="readonly" if self.available_cuts else "disabled",
        )
        self.line_picker.set("Choose a line" if self.available_cuts else "No cuts available")
        self.cut_button.state(["disabled"])
        self.undo_button.state(["!disabled" if remaining < MAX_CUTS else "disabled"])

        if self.game.is_won:
            self.status.set("Solved")
            self.feedback.set("Each piece has one red and one blue.")
        else:
            self.status.set("1 cut left" if remaining == 1 else f"{remaining} cuts left")
            if remaining:
                self.feedback.set(GUIDANCE)
            else:
                count = self.game.paired_piece_count
                self.feedback.set(f"{count} of 4 pieces have one red and one blue. Undo to try another cut.")
        self.redraw()

    def pick_piece(self, _event):
        self.selected_piece = self.game.pieces[self.piece_picker.current()]
        self.refresh()

    def pick_line(self, _event=None):
        self.hovered_cut = None
        self.cut_button.state(["!disabled" if self.chosen_cut() else "disabled"])
        self.redraw()

    def chosen_cut(self):
        index = self.line_picker.current()
        return self.available_cuts[index] if index >= 0 else None

    def cut(self):
        move = self.chosen_cut()
        if move is None:
            return
        index = self.game.pieces.index(self.selected_piece)
        if self.game.cut(self.selected_piece, *move):
            self.selected_piece = self.game.pieces[index]
            self.refresh()

    def undo(self, _event=None):
        restored = self.game.undo()
        if restored is not None:
            self.selected_piece = restored
            self.refresh()

    def board_point(self, event):
        if self.board_geometry is None:
            return None
        left, top, cell = self.board_geometry
        column = (event.x - left) / cell
        row = (event.y - top) / cell
        if 0 <= column < SIZE and 0 <= row < SIZE:
            return column, row
        return None

    def nearest_cut(self, point):
        if point is None or not self.selected_piece.contains(*point) or not self.available_cuts:
            return None
        column, row = point
        distances = {"vertical": column, "horizontal": row}
        move = min(self.available_cuts, key=lambda cut: abs(distances[cut[0]] - cut[1]))
        if abs(distances[move[0]] - move[1]) <= 0.24:
            return move
        return None

    def click_board(self, event):
        point = self.board_point(event)
        if point is None:
            return
        piece = next(piece for piece in self.game.pieces if piece.contains(*point))
        if piece != self.selected_piece:
            self.selected_piece = piece
            self.refresh()
            return
        move = self.nearest_cut(point)
        if move is not None:
            self.line_picker.current(self.available_cuts.index(move))
            self.pick_line()

    def move_on_board(self, event):
        move = self.nearest_cut(self.board_point(event))
        if move != self.hovered_cut:
            self.hovered_cut = move
            self.redraw()

    def leave_board(self, _event):
        if self.hovered_cut is not None:
            self.hovered_cut = None
            self.redraw()

    def redraw(self, _event=None):
        canvas = self.canvas
        width = canvas.winfo_width()
        height = canvas.winfo_height()
        side = min(width, height) - 40
        if side <= 0:
            return
        cell = side / SIZE
        left = (width - side) / 2 + 8
        top = (height - side) / 2 + 8
        self.board_geometry = (left, top, cell)

        def x(column):
            return left + column * cell

        def y(row):
            return top + row * cell

        canvas.delete("all")
        for piece in self.game.pieces:
            fill = PAPER
            if self.game.cuts_left == 0:
                fill = SELECTION if count_marks(piece) == (1, 1) else "#f3e0db"
            elif piece == self.selected_piece:
                fill = SELECTION
            canvas.create_rectangle(
                x(piece.left), y(piece.top), x(piece.right), y(piece.bottom), fill=fill, outline="",
            )

        for index in range(SIZE):
            canvas.create_text(x(index + 0.5), y(0) - 13, text=COLUMNS[index], fill=MUTED)
            canvas.create_text(x(0) - 13, y(index + 0.5), text=str(index + 1), fill=MUTED)
            if index:
                canvas.create_line(x(index), y(0), x(index), y(SIZE), fill=GRID)
                canvas.create_line(x(0), y(index), x(SIZE), y(index), fill=GRID)

        for piece in self.game.pieces:
            canvas.create_rectangle(
                x(piece.left), y(piece.top), x(piece.right), y(piece.bottom),
                outline=INK, width=2,
            )

        preview = self.chosen_cut() or self.hovered_cut
        if preview is not None:
            axis, line = preview
            piece = self.selected_piece
            if axis == "vertical":
                segment = (x(line), y(piece.top), x(line), y(piece.bottom))
            else:
                segment = (x(piece.left), y(line), x(piece.right), y(line))
            canvas.create_line(*segment, fill=ACCENT, width=3, dash=(6, 4), tags="preview")

        radius = cell * 0.2
        for column, row in RED_MARKS:
            cx, cy = x(column + 0.5), y(row + 0.5)
            canvas.create_oval(cx - radius, cy - radius, cx + radius, cy + radius, fill=RED, outline="")
        for column, row in BLUE_MARKS:
            cx, cy = x(column + 0.5), y(row + 0.5)
            canvas.create_polygon(
                cx, cy - radius, cx + radius, cy, cx, cy + radius, cx - radius, cy, fill=BLUE,
            )


def main():
    root = tk.Tk()
    PaperCutsApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
