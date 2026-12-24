board = [" "] * 9
wins = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]

def display():
    for i in range(0, 9, 3):
        print(" | ".join(board[i:i+3]))
        if i < 6:
            print("--+---+--")

def winner(player):
    return any(all(board[i] == player for i in line) for line in wins)

player = "X"
for turn in range(9):
    display()
    try:
        pos = int(input(f"Player {player}, enter position (1-9): ")) - 1
    except ValueError:
        print("Enter a number.")
        continue
    if pos not in range(9) or board[pos] != " ":
        print("Invalid position.")
        continue
    board[pos] = player
    if winner(player):
        display()
        print("Player", player, "wins!")
        break
    player = "O" if player == "X" else "X"
else:
    display()
    print("Game Draw!")
