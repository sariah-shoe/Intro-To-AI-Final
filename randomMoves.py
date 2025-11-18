import random


# Simple function to get possible states
def getRandomMoves(board, current_brick):
    # Set beginning state
    start_ox = board.ox
    base_shape = current_brick.shape
    poss_movesets = []

    # Iterate through each possible rotation
    for r in range(4):
        rot_keys = ["w"] * r

        # Figure out how far we could possible go horizontally
        # interior columns are 1..w-2; we just try all offsets relative to spawn
        for target_x in range(1, board.w - 1):
            dx = target_x - start_ox
            if dx > 0:
                horiz_keys = ["d"] * dx
            else:
                horiz_keys = ["a"] * (-dx)

            # drop: enough 'x' to ensure landing
            drop_keys = ["x"] * board.h

            # Append the moveset we created to possible movesets
            moves = rot_keys + horiz_keys + drop_keys
            poss_movesets.append(moves)

    # Return a random choice moveset
    return random.choice(poss_movesets)
