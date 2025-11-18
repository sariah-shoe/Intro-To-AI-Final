from board import Board
from brick import Brick, bricks
import random
import copy
import math


# Lock the piece into the board
def stamp_shape(board, shape, ox, oy):
    for n, row in enumerate(shape):
        for c, stone in enumerate(row):
            if stone:
                board.set(oy + n, ox + c, stone)


# Check if a move is valid, doesn't collide with walls/blocks
def valid_move_on(board, shape, ox, oy):
    for n, row in enumerate(shape):
        for c, stone in enumerate(row):
            if stone and board.get(oy + n, ox + c):
                return False
    return True


# Rotate matrix
def rotate_shape(shape, times):
    s = shape
    t = times % 4
    for _ in range(t):
        s = list(zip(*s[::-1]))
    return [list(row) for row in s]


# Simulate one key press with gravity
def step_key(board, shape, ox, oy, key):
    new_shape = shape
    new_ox, new_oy = ox, oy

    # Apply the key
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

    # Gravity, attempt to move down one cell
    if valid_move_on(board, shape, ox, oy + 1):
        oy += 1
        locked = False
        lines_cleared = 0
    else:
        # lock piece
        stamp_shape(board, shape, ox, oy)
        lines_cleared = board.destroy_full_rows() or 0
        locked = True

    return shape, ox, oy, locked, lines_cleared


# Simulate a sequence of moves
def simulate_moves(board, current_brick, moves):
    # Make copies to work with
    sim_board = copy.deepcopy(board)
    shape = [row[:] for row in current_brick.shape]
    ox, oy = sim_board.ox, sim_board.oy

    locked = False
    lines_cleared = 0

    # Go through each key and simulate it
    for key in moves:
        shape, ox, oy, locked, cleared = step_key(sim_board, shape, ox, oy, key)
        lines_cleared += cleared
        if locked:
            break

    # If not locked after all keys, let gravity finish the drop
    if not locked:
        while valid_move_on(sim_board, shape, ox, oy + 1):
            oy += 1
        stamp_shape(sim_board, shape, ox, oy)
        cleared = sim_board.destroy_full_rows() or 0
        lines_cleared += cleared
        locked = True

    return (sim_board, locked, lines_cleared)


# Generate movesets for us to choose from
def generate_movesets(board, current_brick):
    start_ox = board.ox
    base_shape = current_brick.shape
    movesets = []

    # Iterate through possible rotations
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
            sim_board, locked, lines_cleared = simulate_moves(
                board, current_brick, moves
            )
            if not locked:
                continue  # shouldn't happen, but be safe

            movesets.append((moves, sim_board, lines_cleared))

    return movesets


# Calculate the column heights for a board
def column_heights(board):
    """Heights of interior columns (ignore walls)."""
    heights = []
    for x in range(1, board.w - 1):
        h = 0
        for y in range(board.h - 1):  # skip floor row
            if board.get(y, x):
                h = (board.h - 1) - y
                break
        heights.append(h)
    return heights


# Count the holes in a board
def count_holes(board: Board) -> int:
    holes = 0
    for x in range(1, board.w - 1):  # skip walls
        seen_block = False
        for y in range(board.h - 1):  # skip floor row
            if board.get(y, x):
                seen_block = True
            elif seen_block:  # empty cell under some block
                holes += 1
    return holes


# Determine bumpiness
def bumpiness(board: Board) -> int:
    heights = column_heights(board)
    return sum(abs(heights[i] - heights[i + 1]) for i in range(len(heights) - 1))


# Set negative heuristic
def board_heuristic(board: Board) -> float:
    heights = column_heights(board)
    h_sum = sum(heights)
    h_max = max(heights)
    holes = count_holes(board)
    bump = bumpiness(board)

    return (
        1.5 * h_max  # Big penalty for tallest column
        + 0.2 * h_sum  # Mild penalty for overall stack height
        + 10.0 * holes  # Very strong hole penalty
        + 2.0 * bump  # Medium bump penalty
    )


# Evaluate the moveset by taking a positive reward for lines cleared and negative for other factors
def evaluate_movesets(board, lines_cleared):
    h = board_heuristic(board)
    return 10 * lines_cleared - h


# Choose a random piece to sample as a next possible move
def sample_next_piece(board):
    template = random.choice(list(bricks.values()))
    shape = template.original
    piece = Brick(shape)
    piece.setBoard(board)
    board.ox = board.w // 2
    board.oy = 0
    return piece


# The MCTS node itself
class MCTSNode:
    def __init__(
        self, board, piece, parent=None, action=None
    ):  # Describes state, action, and parent
        self.board = board
        self.piece = piece
        self.parent = parent
        self.action = action

        # Set empty children
        self.children = []

        # Set visits and rewards
        self.visits = 0
        self.total_reward = 0.0

        # Set untried actions
        self.untried_actions = None

    # Get actions generates movesets if we don't have any, otherwise it just gets my moveset
    def get_actions(self):
        if self.untried_actions is None:
            canidates = generate_movesets(self.board, self.piece)
            actions = []
            for moves, new_board, lines_cleared in canidates:
                immediate = evaluate_movesets(new_board, lines_cleared)
                actions.append(
                    {
                        "moves": moves,
                        "board": new_board,
                        "immediate_reward": immediate,
                    }
                )
            self.untried_actions = actions

        return self.untried_actions

    # Check if we have no more actions and are terminal
    def is_terminal(self):
        actions = self.get_actions()
        return len(actions) == 0

    # Check if we have done all the actions and are fully expanded
    def is_fully_expanded(self):
        actions = self.get_actions()
        return len(actions) == 0

    # Expand a child
    def expand(self):
        # Get the actions
        actions = self.get_actions()
        if not actions:
            return None

        # Choose a random action
        idx = random.randrange(len(actions))
        action = actions.pop(idx)

        # Simulate the action
        moves = action["moves"]
        new_board = action["board"]
        immediate_reward = action["immediate_reward"]

        # Sample the next piece
        next_piece = sample_next_piece(new_board)

        # Set our new child
        child = MCTSNode(new_board, next_piece, parent=self, action=moves)
        child.immediate_reward_from_parent = immediate_reward
        self.children.append(child)
        return child

    # Choose best child
    def best_child(self, c=1.4):
        # Set initial best
        best = None
        best_value = float("-inf")

        # Go through children and evaluate reward
        for child in self.children:
            if child.visits == 0:
                value = float("inf")
            else:
                exploit = child.total_reward / child.visits
                explore = c * math.sqrt((2 * math.log(self.visits)) / child.visits)
                value = exploit + explore

            if value > best_value:
                best_value = value
                best = child

        return best

    # Randomly simulate future game steps to estimate the value of an action.
    def rollout(self, max_pieces=8):
        # Make copies to work from
        board = copy.deepcopy(self.board)
        piece = copy.deepcopy(self.piece)
        piece.setBoard(board)

        # Get immediate reward as a start point
        total = getattr(self, "immediate_reward_from_parent", 0.0)

        # Go through the pieces and generate movesets and randomly choose one
        for _ in range(max_pieces):
            movesets = generate_movesets(board, piece)
            if not movesets:
                break

            moves, new_board, lines_cleared = random.choice(movesets)
            reward = evaluate_movesets(new_board, lines_cleared)
            total += reward

            board = new_board
            piece = sample_next_piece(board)

        return total

    # Go back and apply rewards to parents
    def backpropagate(self, reward):
        node = self
        while node is not None:
            node.visits += 1
            node.total_reward += reward
            node = node.parent


# Go through and choose movesets
def mcts_choose_moveset(board, piece, iterations=100):
    # Use copies so we don't mutate the real game state inside the tree
    root_board = copy.deepcopy(board)
    root_piece = copy.deepcopy(piece)
    root_piece.setBoard(root_board)

    root = MCTSNode(root_board, root_piece, parent=None, action=None)

    for _ in range(iterations):
        # 1. Selection
        node = root
        while node.children and node.is_fully_expanded() and not node.is_terminal():
            node = node.best_child()

        # 2. Expansion
        if not node.is_terminal():
            node = node.expand()
            if node is None:
                continue

        # 3. Rollout
        reward = node.rollout()

        # 4. Backpropagation
        node.backpropagate(reward)

    if not root.children:
        # no movesets available: treat as "do nothing" / immediate game over
        return []

    best_child = max(root.children, key=lambda c: c.visits)
    return best_child.action  # this is the moveset: list of keys
