from random import seed
from tetriscol import game_loop
from greedy import getBestMoves as greedyAlgo
from randomMoves import getRandomMoves as randomAlgo
from MCTSMoves import mcts_plan_piece as mctsMoveAlgo
from MCTSMoveset import mcts_choose_moveset as mctsMovesetAlgo


# Helper function to print results
def printResults(scores, numBlocks):
    # Get the best and average scores
    bestScore = max(scores)
    averageScore = sum(scores) / len(scores)

    # Get the best and average number of bricks
    bestBlocks = max(numBlocks)
    averageBlocks = sum(numBlocks) / len(numBlocks)

    # Print the results
    print(f"Best Score: {bestScore}")
    print(f"Average Score: {averageScore}")
    print(f"Best # of Blocks Placed: {bestBlocks}")
    print(f"Average # of Blocks Placed: {averageBlocks}")


def main():
    # Set seed and number of trials
    seed(3436)
    numTrials = 50

    # Run random algorithm trials
    randomScores = []
    randomNumBlocks = []

    print("Random Algorithm")
    randomScores, randomNumBlocks = game_loop(randomAlgo, numTrials, False)
    printResults(randomScores, randomNumBlocks)

    # Run greedy algorithm trials
    greedyScores = []
    greedyNumBlocks = []

    print(f"Greedy Algorithm")
    greedyScores, greedyNumBlocks = game_loop(greedyAlgo, numTrials, False)
    printResults(greedyScores, greedyNumBlocks)

    # Run MCTS move based algorithm
    mctsMoveScores = []
    mctsMoveNumBlocks = []
    print("MCTS Move Algorithm")
    mctsMoveScores, mctsMoveNumBlocks = game_loop(mctsMoveAlgo, numTrials, False)
    printResults(mctsMoveScores, mctsMoveNumBlocks)

    # Run MCTS moveset based algorithm
    mctsMovesetScores = []
    mctsMovesetNumBlocks = []
    print("MCTS Moveset Algorithm")
    mctsMovesetScores, mctsMovesetNumBlocks = game_loop(
        mctsMovesetAlgo, numTrials, False
    )
    printResults(mctsMovesetScores, mctsMovesetNumBlocks)


if __name__ == "__main__":
    main()
