from board import board


class Brick:

    def __init__(self, shape):
        self.original = shape
        self.shape = shape
        self.thisBoard = board

    def rotate(self, direction):
        if direction == "w":
            next_brick = list(zip(*self.shape[::-1]))
        else:
            next_brick = list(zip(*self.shape))[::-1]
        return next_brick, self.thisBoard.ox, self.thisBoard.oy

    def move(self, direction):
        nextox = (self.thisBoard.ox + 1, self.thisBoard.ox - 1)[direction == "a"]
        return self.shape, nextox, self.thisBoard.oy

    def push_down(self):
        nextoy = self.thisBoard.oy + 1
        return self.shape, self.thisBoard.ox, nextoy

    def insert(self):
        for n, row in enumerate(self.shape):
            for c, stone in enumerate(row):
                if stone:
                    self.thisBoard.set(
                        self.thisBoard.oy + n, self.thisBoard.ox + c, stone
                    )

    def remove(self):
        for n, row in enumerate(self.shape):
            for c, stone in enumerate(row):
                if stone:
                    self.thisBoard.unset(self.thisBoard.oy + n, self.thisBoard.ox + c)

    def reset(self):
        self.shape = self.original

    def setBoard(self, newBoard):
        self.thisBoard = newBoard


red = Brick([(2, 0, 0), (2, 0, 0), (2, 2, 0)])
blue = Brick([(0, 3, 0), (0, 3, 0), (3, 3, 0)])
yellow = Brick([(4, 4), (4, 4)])
green = Brick([(5, 5, 5, 5), (0, 0, 0, 0)])
purple = Brick([(0, 6), (6, 6), (6, 0)])
bricks = {"red": red, "blue": blue, "yellow": yellow, "green": green, "purple": purple}
