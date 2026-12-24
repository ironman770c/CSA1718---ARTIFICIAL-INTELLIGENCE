def vacuum_cleaner(rooms, start="A"):
    position = start
    for room in rooms:
        position = room
        print(f"Checking room {position}")
        if rooms[position] == "Dirty":
            print("Cleaning...")
            rooms[position] = "Clean"
        else:
            print("Already clean.")
    print("\nFinal state:")
    for room, state in rooms.items():
        print(f"Room {room}: {state}")

rooms = {"A": "Dirty", "B": "Clean", "C": "Dirty", "D": "Dirty"}
vacuum_cleaner(rooms)
