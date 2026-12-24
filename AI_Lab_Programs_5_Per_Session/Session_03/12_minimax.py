board = [" "] * 9
wins = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]

def result():
    for line in wins:
        a, b, c = line
        if board[a] == board[b] == board[c] != " ":
            return 1 if board[a] == "O" else -1
    return 0 if " " not in board else None

def minimax(is_max):
    score = result()
    if score is not None:
        return score
    values = []
    for i in range(9):
        if board[i] == " ":
            board[i] = "O" if is_max else "X"
            values.append(minimax(not is_max))
            board[i] = " "
    return max(values) if is_max else min(values)

best_move, best_score = None, -float("inf")
for i in range(9):
    if board[i] == " ":
        board[i] = "O"
        score = minimax(False)
        board[i] = " "
        if score > best_score:
            best_move, best_score = i, score
print("Best move for O:", best_move + 1)
print("Score:", best_score)
