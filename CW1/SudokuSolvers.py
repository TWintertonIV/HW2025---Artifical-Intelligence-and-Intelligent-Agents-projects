import pathlib
rootdir = pathlib.Path(__file__).parent.resolve()
import random
import time
import math
import itertools


def loadPuzzle(path):
    puzzle = []
    with open(path, "r") as file:
        for line in file:
            row = [int(num) for num in line.strip().split()]
            puzzle.append(row)
    return puzzle

def printPuzzle(puzzle):
    for row in puzzle:
        print(" ".join(str(num) for num in row))
    print()

def stringifyPuzzle(puzzle):
    string = ""
    for r in puzzle:
        for c in r:
            string += (str)(c)
            string += " "
        string += "\n"
    return string

def checkRow(puzzleRow):
    seen = set()
    for num in puzzleRow:
        if(num in seen and num != 0):
            return False
        else:
            seen.add(num)
    return True

def checkSubUnits(puzzle):
    for i in range(9):
        rowAdd = i % 3
        colAdd = i // 3
        if(not checkSubUnit(puzzle, rowAdd, colAdd)):
            return False
    return True

def checkSubUnit(puzzle, row, column):
    seen = set()
    for r in range(3):
        for c in range(3):
            num = puzzle[r + row * 3][c + column * 3]
            if(num in seen and num != 0):
                    return False
            else:
                seen.add(num)
    return True

def isValid(puzzle):
    # source: https://stackoverflow.com/questions/6473679/transpose-list-of-lists
    transposePuzzle = list(map(list, zip(*puzzle)))
    for r in range(9):
        if not checkRow(puzzle[r]):
            return False
        if not checkRow(transposePuzzle[r]):
            return False
    if not checkSubUnits(puzzle):
        return False
    return True

def localIsValid(puzzle, index):
    transposePuzzle = list(map(list, zip(*puzzle)))
    row = index // 9
    col = index % 9
    if not checkRow(puzzle[row]):
        return False
    if not checkRow(transposePuzzle[col]):
        return False
    if not checkSubUnit(puzzle, row // 3, col // 3):
        return False
    return True

#Just for fun
def randomSolve(puzzle):
    while(True):
        puzzleCopy = [row[:] for row in puzzle]
        for rc in range(81):
            if(puzzleCopy[rc // 9][rc % 9] == 0):
                puzzleCopy[rc // 9][rc % 9] = random.randint(1, 9)                
        yield puzzleCopy
        if(isValid(puzzleCopy)):
            break
        
        
def bruteForceSolve(puzzle):
    blankSquareIndexes = []
    for rIndex, r in enumerate(puzzle):
        for cIndex, n in enumerate(r):
            if n == 0:
                blankSquareIndexes.append((rIndex,cIndex))
    
    for combination in itertools.product(range(1,10), repeat=len(blankSquareIndexes)):
        for index, (r,c) in enumerate(blankSquareIndexes):
            puzzle[r][c] = combination[index]
        yield puzzle
        if(isValid(puzzle)):
            return
        
    return


def backtrackSolveIterative(puzzle):
    squareVisited = []
    rc = 0
    backtracked = False
    while(True):
        #Base Case
        if(rc == 81):
            if isValid(puzzle):
                break
            else:
                break
        #Increment Current row until Valid
        if(backtracked or puzzle[rc // 9][rc % 9] == 0 ):            
            while(True):
                if(puzzle[rc // 9][rc % 9] == 9):
                    break
                puzzle[rc // 9][rc % 9] += 1
                if(not localIsValid(puzzle, rc)):
                    continue
                else:
                    break
                
            #Case that we hit 9 and it still isn't valid
            if(not localIsValid(puzzle, rc)):
                while(puzzle[rc // 9][rc % 9] == 9):
                    puzzle[rc // 9][rc % 9] = 0
                    if(len(squareVisited) == 0):
                        break
                    rc = squareVisited.pop()
                backtracked = True
            else:
                squareVisited.append(rc)
                rc += 1
                backtracked = False
        else:
            rc += 1
            backtracked = False
        yield puzzle

if __name__ == "__main__":
    # Load a puzzle (you'll need to specify the correct path)
    puzzle = loadPuzzle(rootdir / "puzzles" / "0.txt")  # Adjust filename as needed
    
    # print("Random Solve:")
    # for step, puzzle_state in enumerate(randomSolve(puzzle)):
    #     print(f"Step {step}:")
    #     printPuzzle(puzzle_state)
    
    # print("\nBacktrack Solve:")
    # for step, puzzle_state in enumerate(backtrackSolveIterative(puzzle)):
    #     print(f"Step {step}:")
    #     printPuzzle(puzzle_state)
    
    print("\nBrute Force Solve:")
    for step, puzzle_state in enumerate(bruteForceSolve(puzzle)):
        print(f"Step {step}:")
        printPuzzle(puzzle_state)