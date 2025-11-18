# MCTS.py

from board import Board
from brick import Brick
import copy
import random
import math


class MCTSNode:
    """
    A node represents a single game state:
      - a specific board
      - a specific falling brick (with its board offsets)
    The 'action' field is the key that was used to get here from the parent.
    """

    def __init__(
        self,
        board,
        brick,
        parent=None,
        action=None,
    ):
        # Set the board, brick, parent, and actions taken to reach this node
        self.board = board
        self.brick = brick
        self.parent = parent
        self.action = action

        # Set empty list of children
        self.children = []

        # MCTS visits and score
        self.visits = 0
        self.score = 0.0

        # cache the legal one-step actions from this state
        self.untried_actions = self.get_actions(self.board, self.brick)

    # Check if a move is valid, doesn't collide with other walls/blocks
    def valid_move_on(self, board, shape, ox: int, oy: int) -> bool:
        for n, row in enumerate(shape):
            for c, stone in enumerate(row):
                if stone and board.get(oy + n, ox + c):
                    return False
        return True

    # Get all single key actions that are legal from this state
    def get_actions(self, board, brick):
        actions = []
        b = brick

        # left / right
        shape, ox, oy = b.move("a")
        if self.valid_move_on(board, shape, ox, oy):
            actions.append("a")

        shape, ox, oy = b.move("d")
        if self.valid_move_on(board, shape, ox, oy):
            actions.append("d")

        # rotations
        shape, ox, oy = b.rotate("w")
        if self.valid_move_on(board, shape, ox, oy):
            actions.append("w")

        shape, ox, oy = b.rotate("s")
        if self.valid_move_on(board, shape, ox, oy):
            actions.append("s")

        # soft drop (one row down)
        shape, ox, oy = b.push_down()
        if self.valid_move_on(board, shape, ox, oy):
            actions.append("x")

        return actions

    # Checks to see if there's no more legal one step moves
    def is_terminal(self):
        return len(self.get_actions(self.board, self.brick)) == 0

    # Checks to see if we've expanded all the children
    def is_fully_expanded(self):
        return len(self.untried_actions) == 0

    # Check to see if one brick is going to collide with another
    def collision_on(self, current_brick):
        board = current_brick.thisBoard
        for n, row in enumerate(current_brick.shape):
            for c, stone in enumerate(row):
                if stone:
                    if board.get(board.oy + n + 1, board.ox + c):
                        return True
        return False

    # Lock shape onto board
    def stamp_shape(self, board, shape, ox, oy):
        for n, row in enumerate(shape):
            for c, stone in enumerate(row):
                if stone:
                    board.set(oy + n, ox + c, stone)

    # Calculate heights of interior columns
    def column_heights(self, board):
        heights = []
        for x in range(1, board.w - 1):
            h = 0
            for y in range(board.h - 1):  # skip floor row
                if board.get(y, x):
                    h = (board.h - 1) - y
                    break
            heights.append(h)
        return heights

    # Count holes by figuring out if there are empty cells with one block above in same column
    def count_holes(self, board):
        holes = 0
        for x in range(1, board.w - 1):
            seen_block = False
            for y in range(board.h - 1):
                if board.get(y, x):
                    seen_block = True
                elif seen_block:
                    holes += 1
        return holes

    # Get bumpiness for the heights
    def bumpiness(self, board):
        heights = self.column_heights(board)
        return sum(abs(heights[i] - heights[i + 1]) for i in range(len(heights) - 1))

    # Total negative heuristic for the board, takes into account heights, holes, and bumpiness
    def board_heuristic(self, board):
        heights = self.column_heights(board)
        h_sum = sum(heights)
        holes = self.count_holes(board)
        bump = self.bumpiness(board)

        # weights you can tune
        return 0.5 * h_sum + 4.0 * holes + 1.5 * bump

    # Applies one keypress and one gravity step to a new board and brick
    def simulate_one_step(self, new_board, new_brick, action):
        reward = 0

        # Do the action
        if action in ("a", "d"):
            shape, ox, oy = new_brick.move(action)
        elif action in ("w", "s"):
            shape, ox, oy = new_brick.rotate(action)
        elif action == "x":
            shape, ox, oy = new_brick.push_down()
        else:
            return new_board, new_brick, 0, True

        # If that move itself is illegal, treat as terminal (bad move)
        if not self.valid_move_on(new_board, shape, ox, oy):
            return new_board, new_brick, 0, True

        # Commit the move: update brick + board position
        new_brick.shape = shape
        new_board.ox = ox
        new_board.oy = oy

        # If there's not a collision, apply gravity
        if not self.collision_on(new_brick):
            new_board.oy += 1
            done = False
        else:
            # There is a collison, lock in place
            self.stamp_shape(new_board, shape, ox, oy)

            # clear any full lines and get the negative heuristic
            lines_cleared = new_board.destroy_full_rows() or 0
            h = self.board_heuristic(new_board)

            # Do total reward as heavily favoring lines cleared and subtracting less favorable features
            reward = 10 * lines_cleared - h
            done = True

        return new_board, new_brick, reward, done

    # Expand a node
    def expand(self):
        # Pop a keypress we haven't explored yet
        action = self.untried_actions.pop()

        # Make copies of the board and brick for the child
        new_board = copy.deepcopy(self.board)
        new_brick = copy.deepcopy(self.brick)
        new_brick.thisBoard = new_board

        # Simulate one keypress + gravity
        next_board, next_brick, reward, done = self.simulate_one_step(
            new_board, new_brick, action
        )

        # Create the child node
        child = MCTSNode(next_board, next_brick, self, action)
        self.children.append(child)
        return child

    # Randomly simulate future game steps to estimate the value of an action.
    def rollout(self):
        # Make copies to work with
        board = copy.deepcopy(self.board)
        brick = copy.deepcopy(self.brick)
        brick.setBoard(board)

        # Set total_reward, max_depths, and current depth
        total_reward = 0
        max_depth = 200
        depth = 0

        # Iterate through as much depth as set
        while depth < max_depth:
            # Get the actions
            actions = self.get_actions(board, brick)
            if not actions:
                break

            # Choose one randomly and get the reward
            action = random.choice(actions)
            board, brick, reward, done = self.simulate_one_step(board, brick, action)
            brick.setBoard(board)
            total_reward += reward

            if done:
                break

            depth += 1

        # Return the total_reward
        return total_reward

    # Take rewards that I've gotten and apply it to nodes behind it
    def backpropagate(self, reward):
        node = self
        while node is not None:
            node.visits += 1
            node.score += reward
            node = node.parent

    # Select the child with the highest UCT value
    def best_child(self, c=1.4):
        # Start with no best
        best = None
        best_value = float("-inf")

        # Go through each child
        for child in self.children:
            if child.visits == 0:
                # If you ever call best_child on unvisited children,
                # you can treat them as infinitely promising:
                value = float("inf")
            else:
                # UCT value
                exploit = child.score / child.visits
                explore = c * math.sqrt((2 * math.log(self.visits)) / child.visits)
                value = exploit + explore

            # Take my best value
            if value > best_value:
                best_value = value
                best = child

        return best


# Choose a move
def mcts_choose_move(board, brick, iterations=200):
    brick.setBoard(board)
    root = MCTSNode(board, brick, parent=None, action=None)

    for _ in range(iterations):
        # Select our node
        node = root
        while node.is_fully_expanded() and not node.is_terminal():
            node = node.best_child()

        # Expand the node
        if not node.is_terminal():
            node = node.expand()

        # Rollout
        reward = node.rollout()

        # Backpropogate
        node.backpropagate(reward)

    if not root.children:
        return None

    best = max(root.children, key=lambda c: c.visits)
    return best.action


# Uses plan move to plan for a whole piece
def mcts_plan_piece(board, brick, iterations=200, max_steps=200):
    # Work on a simulation copy so we don't touch the real game state
    sim_board = copy.deepcopy(board)
    sim_brick = copy.deepcopy(brick)
    sim_brick.setBoard(sim_board)

    moves: list[str] = []

    for _ in range(max_steps):
        action = mcts_choose_move(sim_board, sim_brick, iterations)
        if action is None:
            break

        moves.append(action)

        # Advance the simulated state by one step using this action
        # We can reuse MCTSNode's simulate_one_step on a temporary node
        node = MCTSNode(sim_board, sim_brick)
        sim_board, sim_brick, reward, done = node.simulate_one_step(
            sim_board, sim_brick, action
        )
        sim_brick.setBoard(sim_board)

        if done:
            # Piece has locked; stop planning for this piece
            break

    return moves
