from random import choice
from brick import board, bricks

valid_keys = ("a", "w", "s", "d", "x", "q")


def apply_key(key):
    if key == "a" or key == "d":
        shape, ox, oy = current_brick.move(key)
    elif key == "w" or key == "s":
        shape, ox, oy = current_brick.rotate(key)
    elif key == "x":
        shape, ox, oy = current_brick.push_down()
    elif key == "q":
        quit()
    else:
        return  # ignore
    if valid_move(shape, ox, oy):
        current_brick.shape, board.ox, board.oy = shape, ox, oy
        if not collision():
            board.oy += 1


def reset():
    global current_brick
    current_brick.reset()
    board.oy = 0
    board.ox = 10
    current_brick = draw_brick()


def draw_brick():
    global bricks
    return bricks[choice(list(bricks.keys()))]


def valid_move(next_brick, nextox, nextoy):
    for n, row in enumerate(next_brick):
        for c, stone in enumerate(row):
            if stone and board.get(nextoy + n, nextox + c):
                return False
    return True


def collision():
    for n, row in enumerate(current_brick.shape):
        for c, stone in enumerate(row):
            if stone and board.get(board.oy + n + 1, board.ox + c):
                return True
    return False


def game_loop(algorithm, numTrials, graphics):
    global current_brick
    scores = [0] * numTrials
    numBlocks = [0] * numTrials

    for trial in range(numTrials):
        # ---- progress bar ----
        progress = (trial + 1) / numTrials
        bar_len = 30
        filled = int(bar_len * progress)
        bar = "█" * filled + "-" * (bar_len - filled)
        print(f"\rRunning trials: |{bar}| {trial+1}/{numTrials}", end="")
        # -----------------------

        # --- reset board + brick for this trial ---
        board.matrix = board.generate()  # clear all blocks, keep same object
        board.ox = 10
        board.oy = 0
        for b in bricks.values():  # reset shapes (optional but clean)
            b.reset()
        current_brick = draw_brick()

        score = 0
        blocks = 0

        while True:
            # If the current piece can't be placed, it's game over.
            if not valid_move(current_brick.shape, board.ox, board.oy):
                if graphics:
                    print("GAME OVER")
                    print("Score (rows cleared):", score)
                scores[trial] = score
                numBlocks[trial] = blocks
                break

            current_brick.insert()
            if graphics:
                board.draw()
            current_brick.remove()

            blocks += 1

            # Ask the planner (greedy, MCTS, etc.) for a move sequence
            moves = algorithm(board, current_brick)
            if not moves:  # no legal plan → game over
                if graphics:
                    print("GAME OVER")
                    print("Score (rows cleared):", score)
                scores[trial] = score
                numBlocks[trial] = blocks
                break

            # Execute the plan one key at a time
            for m in moves:
                apply_key(m)

                # If the piece has landed, lock it, clear lines, and spawn the next piece.
                if collision():
                    current_brick.insert()
                    cleared = board.destroy_full_rows()
                    score += cleared

                    reset()  # spawn new piece / reset ox,oy

                    # If the new piece can't be placed, game over.
                    if not valid_move(current_brick.shape, board.ox, board.oy):
                        if graphics:
                            print("GAME OVER")
                            print("Score (rows cleared):", score)
                        scores[trial] = score
                        numBlocks[trial] = blocks
                        break  # break out of the moves loop

                    current_brick.insert()
                    if graphics:
                        board.draw()
                    current_brick.remove()

                    # Break out to re-plan for the new piece
                    break

        # end while; next trial

    print()
    return scores, numBlocks


current_brick = draw_brick()
