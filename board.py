from helpers.termcolor import colored


class Board:

    def __init__(self, height, width, offsety, offsetx):
        self.h = height
        self.w = width
        self.oy = offsety
        self.ox = offsetx
        self.matrix = self.generate()

    def generate(self):
        matrix = []
        for y in range(0, self.h):
            matrix.append([])
            for x in range(0, self.w):
                if x == 0 or y == (self.h - 1) or x == (self.w - 1):
                    matrix[y].append(1)
                else:
                    matrix[y].append(0)
        return matrix

    def draw(self):
        colors = [None, "white", "red", "blue", "yellow", "green", "magenta"]
        for row in self.matrix:
            for tile in row:
                color = colors[tile]
                print(colored(("█", " ")[tile == 0], color), end="")
            print("\n", end="")
        print("\n")

    def destroy_full_rows(self):
        cleared = 0
        y = 0
        # check all rows except the floor
        while y < self.h - 1:
            tot_tiles = 0
            for tile in self.matrix[y]:
                if tile:
                    tot_tiles += 1

            # a full row has self.w tiles set (including the walls)
            if tot_tiles == self.w:
                cleared += 1
                # delete this row
                del self.matrix[y]

                # insert a new empty row at the top (with walls)
                new_row = []
                for x in range(self.w):
                    if x == 0 or x == (self.w - 1):
                        new_row.append(1)
                    else:
                        new_row.append(0)
                self.matrix.insert(0, new_row)
                # don't advance y; we want to re-check the new row at this index
            else:
                y += 1

        return cleared

    def set(self, y, x, value):
        self.matrix[y][x] = value

    def unset(self, y, x):
        self.matrix[y][x] = 0

    def get(self, y, x):
        return self.matrix[y][x]


board = Board(21, 21, 0, 10)
