import tkinter as tk
import random
import copy
from pyswip import Prolog

class SudokuGame:
    def __init__(self, master):
        self.master = master
        self.master.title("Sudoku")
        self.board = [[0] * 9 for _ in range(9)]
        self.fixed = [[False] * 9 for _ in range(9)]
        self.create_widgets()
        self.initialize_board()
        self.prolog = Prolog()
        self.prolog.consult("sudoku.pl")

    def create_widgets(self):
        self.entries = [[None for _ in range(9)] for _ in range(9)]
        for i in range(9):
            for j in range(9):
                entry = tk.Entry(self.master, width=2, font=('Arial', 24), justify='center')
                entry.grid(row=i, column=j, padx=5, pady=5)
                self.entries[i][j] = entry

        self.solve_button = tk.Button(self.master, text="Solve", command=self.solve)
        self.solve_button.grid(row=9, column=0, columnspan=9, pady=5)

        self.check_button = tk.Button(self.master, text="Check Answer", command=self.check_answer)
        self.check_button.grid(row=10, column=0, columnspan=9, pady=5)

    def initialize_board(self):
        self.fill_board()
        self.solution = copy.deepcopy(self.board)
        self.remove_numbers()
        self.fixed = [[True if self.board[i][j] != 0 else False for j in range(9)] for i in range(9)]
        self.update_board()

    def fill_board(self):
        self._fill_board_helper(0, 0)

    def _fill_board_helper(self, i, j):
        if i == 9:
            return True
        next_i, next_j = (i, j + 1) if j < 8 else (i + 1, 0)
        numbers = list(range(1, 10))
        random.shuffle(numbers)
        for num in numbers:
            if self.is_valid(num, i, j):
                self.board[i][j] = num
                if self._fill_board_helper(next_i, next_j):
                    return True
                self.board[i][j] = 0
        return False

    def remove_numbers(self):
        cells_to_remove = 40
        while cells_to_remove > 0:
            i, j = random.randint(0, 8), random.randint(0, 8)
            if self.board[i][j] != 0:
                self.board[i][j] = 0
                cells_to_remove -= 1

    def is_valid(self, num, row, col):
        for i in range(9):
            if self.board[row][i] == num or self.board[i][col] == num:
                return False
        start_row, start_col = 3 * (row // 3), 3 * (col // 3)
        for i in range(start_row, start_row + 3):
            for j in range(start_col, start_col + 3):
                if self.board[i][j] == num:
                    return False
        return True

    def board_to_prolog(self, board):
        return str([[int(cell) for cell in row] for row in board])

    def convert_prolog_list(self, prolog_list):
        if isinstance(prolog_list, list):
            return [self.convert_prolog_list(elem) for elem in prolog_list]
        try:
            return int(str(prolog_list)) 
        except (ValueError, TypeError):
            return 0

    def solve(self):
        board_str = self.board_to_prolog(self.board)
        query_str = "solve_sudoku(%s, Board)" % board_str
        result = list(self.prolog.query(query_str))
        
        if result:
            solved_board = result[0]["Board"]
            solved_board_py = self.convert_prolog_list(solved_board)
            self.board = solved_board_py
            self.update_board()
        else:
            print("No solution found by Prolog!")

    def update_board(self):
        for i in range(9):
            for j in range(9):
                self.entries[i][j].config(state='normal')
                self.entries[i][j].delete(0, tk.END)
                if self.board[i][j] != 0:
                    self.entries[i][j].insert(0, str(self.board[i][j]))
                if self.fixed[i][j]:
                    self.entries[i][j].config(bg="light gray", state='disabled')
                else:
                    self.entries[i][j].config(bg="white", state='normal')

    def check_answer(self):
        for i in range(9):
            for j in range(9):
                if self.fixed[i][j]:
                    continue
                user_input = self.entries[i][j].get().strip()
                if user_input:
                    try:
                        num = int(user_input)
                    except ValueError:
                        self.entries[i][j].config(bg="red")
                        continue
                    if num == self.solution[i][j]:
                        self.entries[i][j].config(bg="light green")
                    else:
                        self.entries[i][j].config(bg="red")
                else:
                    self.entries[i][j].config(bg="white")

if __name__ == "__main__":
    root = tk.Tk()
    app = SudokuGame(root)
    root.mainloop()
