import copy


# Rotates the matrix some number of times
def rotate_shape(shape, times):
    s = shape
    t = times % 4
    for _ in range(t):
        s = list(zip(*s[::-1]))
    return [list(row) for row in s]


# Returns the size of a shape
def shape_size(shape):
    h = len(shape)
    w = len(shape[0]) if h else 0
    return h, w


# Determines if a move is valid, something else isn't in the way
def valid_move_on(board, shape, ox, oy):
    """True if shape at (ox, oy) does not collide with walls/blocks."""
    for n, row in enumerate(shape):
        for c, stone in enumerate(row):
            if stone and board.get(oy + n, ox + c):
                return False
    return True


# Put a shape on a board
def stamp_shape(board, shape, ox, oy):
    """Lock the shape into the board."""
    for n, row in enumerate(shape):
        for c, stone in enumerate(row):
            if stone:
                board.set(oy + n, ox + c, stone)


# Get the heights of interior columns
def column_heights(board):
    heights = []
    for x in range(1, board.w - 1):
        h = 0
        for y in range(board.h - 1):  # skip floor row
            if board.get(y, x):
                h = (board.h - 1) - y
                break
        heights.append(h)
    return heights


# Simulate one key press with gravity
def step_key(board, shape, ox, oy, key):
    new_shape = shape
    new_ox, new_oy = ox, oy

    # 1. Intentional movement
    if key == "a":  # left
        new_ox = ox - 1
    elif key == "d":  # right
        new_ox = ox + 1
    elif key == "w":  # rotate CCW
        new_shape = rotate_shape(shape, 1)
    elif key == "s":  # rotate CW (3 CCW)
        new_shape = rotate_shape(shape, 3)
    elif key == "x":  # manual soft drop
        new_oy = oy + 1
    else:
        # ignore other keys
        pass

    # Apply movement if it is legal
    if valid_move_on(board, new_shape, new_ox, new_oy):
        shape, ox, oy = new_shape, new_ox, new_oy

    # 2. Gravity: attempt to move down one cell
    if valid_move_on(board, shape, ox, oy + 1):
        oy += 1
        locked = False
    else:
        # lock piece
        stamp_shape(board, shape, ox, oy)
        board.destroy_full_rows()
        locked = True

    return shape, ox, oy, locked


# Simulate a sequence of key presses on a copy of the board
def simulate_moves(board, current_brick, moves):
    # Make a copy to work with
    sim_board = copy.deepcopy(board)

    # Copy of the piece we're placing
    shape = [row[:] for row in current_brick.shape]
    ox, oy = sim_board.ox, sim_board.oy

    # Go through each key
    locked = False
    for key in moves:
        shape, ox, oy, locked = step_key(sim_board, shape, ox, oy, key)
        if locked:
            break

    # If not locked after all keys, let gravity finish the drop
    if not locked:
        while valid_move_on(sim_board, shape, ox, oy + 1):
            oy += 1
        stamp_shape(sim_board, shape, ox, oy)
        sim_board.destroy_full_rows()
        locked = True

    return sim_board, locked


# Builds and evaluates movesets
def getBestMoves(board, current_brick):
    start_ox = board.ox
    base_shape = current_brick.shape

    best = None

    # Iterate through each possible rotation
    for r in range(4):
        rot_keys = ["w"] * r

        # figure out how far we can possibly go horizontally
        # interior columns are 1..w-2; we just try all offsets
        # relative to spawn
        for target_x in range(1, board.w - 1):
            dx = target_x - start_ox
            if dx > 0:
                horiz_keys = ["d"] * dx
            else:
                horiz_keys = ["a"] * (-dx)

            # drop: enough 'x' to ensure landing
            drop_keys = ["x"] * board.h

            moves = rot_keys + horiz_keys + drop_keys

            # simulate this plan
            sim_board, locked = simulate_moves(board, current_brick, moves)
            if not locked:
                continue  # shouldn't happen, but be safe

            # My height evaluation
            heights = column_heights(sim_board)
            h2 = sum(h * h for h in heights)
            h_sum = sum(heights)
            score = (h2, h_sum, target_x)

            # If it's better keep it
            cand = (score, moves)
            if best is None or cand[0] < best[0]:
                best = cand
    # Finally return the best move we find
    return best[1] if best else []
