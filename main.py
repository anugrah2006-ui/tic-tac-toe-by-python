import os
import sys
import random
from typing import List, Optional

try:
    import google.generativeai as genai
except Exception:
    genai = None

LINES = [
    (0,1,2),(3,4,5),(6,7,8),
    (0,3,6),(1,4,7),(2,5,8),
    (0,4,8),(2,4,6)
]

class Board:
    def __init__(self):
        self.cells = [" "] * 9

    def empty_indices(self):
        return [i for i,c in enumerate(self.cells) if c==" "]

    def place(self, i, s):
        if 0 <= i < 9 and self.cells[i] == " ":
            self.cells[i] = s
            return True
        return False

    def winner(self):
        for a,b,c in LINES:
            if self.cells[a] != " " and self.cells[a] == self.cells[b] == self.cells[c]:
                return 1 if self.cells[a] == "X" else -1
        if all(c != " " for c in self.cells):
            return 2
        return 0

    def draw(self):
        def c(i): return str(i+1) if self.cells[i]==" " else self.cells[i]
        print(f"\n {c(0)} | {c(1)} | {c(2)}")
        print(" ---+---+---")
        print(f" {c(3)} | {c(4)} | {c(5)}")
        print(" ---+---+---")
        print(f" {c(6)} | {c(7)} | {c(8)}\n")

def ask(board, side):
    while True:
        s = input(f"Player {side}, enter (1-9): ")
        if s.isdigit():
            i = int(s)-1
            if 0 <= i < 9 and board.cells[i] == " ":
                return i
        print("Invalid. Try again.")

def minimax(board, turnX, depth):
    w = board.winner()
    if w == 1: return 10-depth
    if w == -1: return depth-10
    if w == 2: return 0

    if turnX:
        best = -999
        for pos in board.empty_indices():
            board.cells[pos] = "X"
            best = max(best, minimax(board, False, depth+1))
            board.cells[pos] = " "
        return best
    else:
        best = 999
        for pos in board.empty_indices():
            board.cells[pos] = "O"
            best = min(best, minimax(board, True, depth+1))
            board.cells[pos] = " "
        return best

def best_local(board, who):
    turnX = who == "X"
    best_score = -999 if turnX else 999
    best_move = None
    for pos in board.empty_indices():
        board.cells[pos] = who
        score = minimax(board, not turnX, 0)
        board.cells[pos] = " "
        if turnX and score > best_score:
            best_score, best_move = score, pos
        if not turnX and score < best_score:
            best_score, best_move = score, pos
    return best_move

def gemini_model():
    key = os.getenv("AIzaSyA32ILN5bqbdLHGqkhbEZI3HdLX2N2HR8g")
    if not key or genai is None:
        return None
    genai.configure(api_key=key)
    try:
        return genai.GenerativeModel("gemini-1.5-flash")
    except:
        return None

def gemini_move(model, board, ai, human):
    cells = board.cells
    r1 = "".join("_" if c==" " else c for c in cells[0:3])
    r2 = "".join("_" if c==" " else c for c in cells[3:6])
    r3 = "".join("_" if c==" " else c for c in cells[6:9])
    msg = f"""
Board:
{r1}
{r2}
{r3}
AI mark: {ai}, Human: {human}
Return ONLY one number 1-9.
"""
    try:
        res = model.generate_content([msg])
        t = (res.text or "").strip()
        for ch in t:
            if ch.isdigit():
                v = int(ch)
                if 1 <= v <= 9 and board.cells[v-1] == " ":
                    return v-1
    except:
        return None
    return None

def play():
    b = Board()
    model = gemini_model()

    human = input("Choose your mark [X/O]: ").strip().upper()
    if human not in {"X","O"}:
        human = "X"
    ai = "O" if human == "X" else "X"

    turn = "X"
    b.draw()

    while True:
        if turn == human:
            move = ask(b, human)
            b.place(move, human)
        else:
            if model:
                print("Gemini AI thinking...")
                move = gemini_move(model, b, ai, human)
                if move is None:
                    move = best_local(b, ai)
            else:
                move = best_local(b, ai)
            b.place(move, ai)
            print(f"AI played at {move+1}")

        b.draw()
        w = b.winner()
        if w == 1: print("X wins!"); return
        if w == -1: print("O wins!"); return
        if w == 2: print("Draw!"); return
        turn = "O" if turn=="X" else "X"

if __name__ == "__main__":
    play()
