board = [" "] * 9
wins = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]

def result():
    for line in wins:
        a, b, c = line
        if board[a] == board[b] == board[c] != " ":
            return 1 if board[a] == "O" else -1
    return 0 if " " not in board else None

def alpha_beta(is_max, alpha, beta):
    score = result()
    if score is not None:
        return score
    if is_max:
        value = -float("inf")
        for i in range(9):
            if board[i] == " ":
                board[i] = "O"
                value = max(value, alpha_beta(False, alpha, beta))
                board[i] = " "
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
        return value
    value = float("inf")
    for i in range(9):
        if board[i] == " ":
            board[i] = "X"
            value = min(value, alpha_beta(True, alpha, beta))
            board[i] = " "
            beta = min(beta, value)
            if beta <= alpha:
                break
    return value

best_move, best_score = None, -float("inf")
for i in range(9):
    if board[i] == " ":
        board[i] = "O"
        score = alpha_beta(False, -float("inf"), float("inf"))
        board[i] = " "
        if score > best_score:
            best_move, best_score = i, score
print("Best move:", best_move + 1)
print("Score:", best_score)
