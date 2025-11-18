Base tetris game from: https://github.com/feychou/termotetris

The project is to be run from main.py. The default values for main.py will run a random algorithm, a greedy algorithm, a MCTS move algorithm, and a MCTS moveset algorithm. The seed randomization is 3436. Each algorithm will be run 50 times and main will print the best score, average score, best # of blocks placed, and average # of blocks places for the runs.

The test can be modified depending on the desired result. Algorithms can be commented out if you only want to run a specific one. The number of trials can be changed with the variable numTrials. Graphics can be turned on or off in the call to game_loop.