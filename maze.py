import tkinter
import random
import math

class Vector:
    def __init__(self, x : int, y : int):
        self.x = x
        self.y = y
    
    def __add__(self, other):
        return Vector(self.x + other.x, self.y + other.y)

    def __sub__(self, other):
        return Vector(self.x - other.x, self.y - other.y)
    
    def middle(self, other):
        return Vector((self.x + other.x) / 2, (self.y + other.y) / 2)
    
    def Left(self):
        return Vector(-self.y, self.x)
    
    def Right(self):
        return Vector(self.y, -self.x)
    
    def __eq__(self, other):
        return self.x == other.x and self.y == other.y

GRIDSIZE = 12
PPU = 50
DIRECTIONS = [Vector(0, 1), Vector(0, -1), Vector(1, 0), Vector(-1, 0)]

tiles : list[list[None | list[Vector]]]
start : Vector
goal : Vector
shortpath : list[Vector]
longpath : list[Vector]

window = tkinter.Tk()
canvas = tkinter.Canvas(window, width = GRIDSIZE * PPU, height = GRIDSIZE * PPU, background = "white")
canvas.pack()

def Edge(v : Vector) -> bool:
    return v.x < 0 or v.y < 0 or v.x >= GRIDSIZE or v.y >= GRIDSIZE

def EdgeOrOccupied(v : Vector) -> bool:
    return Edge(v) or tiles[v.x][v.y] != None

def GenerateMaze():
    global tiles, start, goal, shortpath, longpath

    while True:
        tiles = [[None for _ in range(GRIDSIZE)] for _ in range(GRIDSIZE)]

        start = Vector(random.randint(0, GRIDSIZE - 1), random.randint(0, GRIDSIZE - 1))

        cursor = start
        forward = random.choice(DIRECTIONS)
        path1 = [cursor]
        for _ in range(random.randint(15, 30)):
            turns = []
            if not Edge(cursor + forward.Left()) and cursor + forward.Left() not in path1:
                turns.append(forward.Left())
            if not Edge(cursor + forward.Right()) and cursor + forward.Right() not in path1:
                turns.append(forward.Right())

            if (Edge(cursor + forward) or cursor + forward in path1) or random.uniform(0, 1) < 0.35:
                if len(turns) == 0:
                    break
                else:
                    forward = random.choice(turns)
            
            next = cursor + forward
            path1.append(next)
            cursor = next

        goal = path1[-1]

        cursor = random.choice(path1)
        directions = []
        for d in DIRECTIONS:
            if not EdgeOrOccupied(cursor + d):
                directions.append(d)
        if len(directions) == 0:
            continue
        forward = random.choice(directions)

        path2 = [cursor]
        while True:
            turns = []
            if not Edge(cursor + forward.Left()) and cursor + forward.Left() not in path2:
                turns.append(forward.Left())
            if not Edge(cursor + forward.Right()) and cursor + forward.Right() not in path2:
                turns.append(forward.Right())

            if (Edge(cursor + forward) or cursor + forward in path2) and len(turns) == 0:
                break

            if (Edge(cursor + forward) or cursor + forward in path2 or random.uniform(0, 1) < 0.35) and len(turns) > 0:
                forward = random.choice(turns)
            
            next = cursor + forward
            path2.append(next)
            cursor = next

            if cursor in path1:
                break
        
        if path2[0] not in path1 or path2[-1] not in path1:
            continue

        joinStartIndex = path1.index(path2[0])
        joinEndIndex = path1.index(path2[-1])
        if joinEndIndex < joinStartIndex:
            (joinStartIndex, joinEndIndex) = (joinEndIndex, joinStartIndex)
            path2.reverse()
        _path2 = path1[:joinStartIndex]
        _path2.extend(path2)
        _path2.extend(path1[(joinEndIndex + 1):])
        path2 = _path2

        if abs(len(path1) - len(path2)) < 10:
            continue
            
        for i in path1:
            tiles[i.x][i.y] = []
        for i in path2:
            tiles[i.x][i.y] = []
        
        for i in range(len(path1) - 1):
            tiles[path1[i].x][path1[i].y].append(path1[i + 1])
        for i in range(len(path2) - 1):
            if path2[i + 1] not in tiles[path2[i].x][path2[i].y]:
                tiles[path2[i].x][path2[i].y].append(path2[i + 1])
        
        break

    while True:
        branchStarts : dict[tuple[int, int], list[Vector]] = {}
        for x in range(GRIDSIZE):
            for y in range(GRIDSIZE):
                if tiles[x][y] != None:
                    for d in DIRECTIONS:
                        if not EdgeOrOccupied(Vector(x, y) + d):
                            if (x, y) not in branchStarts.keys():
                                branchStarts[(x, y)] = []
                            branchStarts[(x, y)].append(d)
        if len(branchStarts) == 0:
            break
        
        item = random.choice(list(branchStarts.items()))
        
        cursor = Vector(item[0][0], item[0][1])
        forward = random.choice(item[1])
        for i in range(5, 20):
            directions = []
            if not EdgeOrOccupied(cursor + forward.Left()):
                directions.append(forward.Left())
            if not EdgeOrOccupied(cursor + forward.Right()):
                directions.append(forward.Right())
            
            if EdgeOrOccupied(cursor + forward):
                if len(directions) == 0:
                    break
                else:
                    forward = random.choice(directions)
            elif len(directions) > 0 and random.uniform(0, 1) < 0.35:
                forward = random.choice(directions)
            
            next = cursor + forward
            tiles[next.x][next.y] = []
            tiles[cursor.x][cursor.y].append(next)
            cursor = next

    if len(path1) > len(path2):
        shortpath = path2
        longpath = path1
    else:
        shortpath = path1
        longpath = path2

def RenderSquare(v : Vector):
    MARGIN = 2
    canvas.create_rectangle(
        v.x * PPU + MARGIN,
        v.y * PPU + MARGIN,
        (v.x + 1) * PPU - MARGIN,
        (v.y + 1) * PPU - MARGIN,
        fill = "black",
        outline = "black"
    )

def RenderDot(v : Vector, color : str):
    DOTRADIUS = 10
    canvas.create_oval(
        (v.x + 0.5) * PPU - DOTRADIUS,
        (v.y + 0.5) * PPU - DOTRADIUS,
        (v.x + 0.5) * PPU + DOTRADIUS,
        (v.y + 0.5) * PPU + DOTRADIUS,
        fill = color
    )

def DrawPath(path : list[Vector], color : str, width : int):
    for i in range(len(path) - 1):
        x1 = (path[i].x + 0.5) * PPU
        y1 = (path[i].y + 0.5) * PPU
        x2 = (path[i + 1].x + 0.5) * PPU
        y2 = (path[i + 1].y + 0.5) * PPU

        x1 += (x1 - x2) / PPU * width / 2
        y1 += (y1 - y2) / PPU * width / 2
        x2 += (x2 - x1) / PPU * width / 2
        y2 += (y2 - y1) / PPU * width / 2

        canvas.create_line(
            x1, y1,
            x2, y2,
            fill=color,
            width=width
        )

def RenderMaze():
    for x in range(GRIDSIZE):
        for y in range(GRIDSIZE):
            if tiles[x][y] != None:
                RenderSquare(Vector(x, y))
                for i in tiles[x][y]:
                    RenderSquare(Vector(x, y).middle(i))

GenerateMaze()
RenderMaze()
DrawPath(longpath, "blue", 4)
DrawPath(shortpath, "yellow", 4)
RenderDot(start, "#50FF50")
RenderDot(goal, "#FF2020")

window.mainloop()