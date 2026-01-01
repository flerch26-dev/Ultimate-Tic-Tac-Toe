#Some imports like the math library for the floor function
#As well as the pygame library used for all the graphics
import math
import sys
import pygame
from pygame.locals import *
 
pygame.init()

#Setting up the clock for the game loop
fps = 60
fpsClock = pygame.time.Clock()

#Creating the window, setting up the dimensions and setting the title of the window
width, height = 800, 800
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption('Ultimate Tic Tac Toe')

#Some helpful variables for the colors, so we can just put in the variable instead
#of the RGB value every time
black = (0,0,0)
white = (255, 255, 255)

#A counter to keep track of how many turns it has been since the beginning of the game
#This is used to determine who's player turn it is
turnCounter = 0

#These are variables used to determine which grid the player is supposed to play on
currentGridX = 0
currentGridY = 0
canPlayAnywhere = True

#Setting up the font for the text used later on
pygame.font.init()
my_font = pygame.font.SysFont('Comic Sans MS', 30)

#This is a variable used to offset the big grid to position it in the middle of the screen
ultimateGridOffset = 100

#A helper class to determine in which grid the player has clicked
class BoundingBox:
  def __init__(self, topLeftX, topLeftY, gridSize):
    #We use the position of the grid and the size to determine the top, bottom, left and right borders
    self.leftBorder = topLeftX
    self.rightBorder = topLeftX + gridSize
    self.topBorder = topLeftY
    self.bottomBorder = topLeftY + gridSize

#This is the class where most of the code happens
class Grid:
  def __init__(self, topLeftX, topLeftY, gridSize, active):
    #When setting up a grid, we need to determine the position, the size and whether or not it is playable
    self.topLeftX = topLeftX
    self.topLeftY = topLeftY
    self.active = active
    self.gridSize = gridSize

    #We also create the bounding box explained earlier
    self.boundingBox = BoundingBox(topLeftX, topLeftY, gridSize)
    #We also set up the list to keep track of which cells have what symbol in them
    self.grid = [[0,0,0], 
                 [0,0,0], 
                 [0,0,0]]
    #This is a variable used to position the symbols within each grid cell
    self.symbolOffset = gridSize / 6
    #This variable is used to know which player has claimed the grid once somebody wins
    self.playerWon = 0

  #This function serves to render the grid
  def RenderGrid(self):
    #If the grid can be played on, we render the normal grid
    if self.active:
      #Here we see if the grid is the one we are supposed to play in, then we highlight it
      lineWidth = 1
      if grids[currentGridY][currentGridX] == self and canPlayAnywhere == False:
        lineWidth = 2
      #And we render the grid here
      RenderGrid(self.topLeftX, self.topLeftY, self.gridSize, lineWidth)

    #However, if somebody has claimed it, we draw a big X or O depending on whoever won
    else:
      if self.playerWon == 1:
        DrawCircle(self.topLeftX + self.gridSize/2, self.topLeftY + self.gridSize/2, self.gridSize/3)
      elif self.playerWon == 2:
        DrawX(self.topLeftX + self.gridSize/2, self.topLeftY + self.gridSize/2, self.gridSize/3)

  #This function is used to render the Xs and Os the grid has
  def RenderOX(self):
    #We first check if the grid is active, and so whether or not we need to display the symbols
    if self.active:
      #We then loop over every cell in the grid
      for y in range(3):
        for x in range(3):
          #We get the center coordinates of the symbol
          centerX = x * (self.gridSize / 3) + self.topLeftX + self.symbolOffset
          centerY = y * (self.gridSize / 3) + self.topLeftY + self.symbolOffset
          
          #If the cell at the x and y coordinates of the grid is claimed by player 1, we draw a circle
          if self.grid[y][x] == 1:
            DrawCircle(centerX, centerY, self.gridSize / 10)

          #However, if it is claimed by player 2, we draw an X
          elif self.grid[y][x] == 2:
            DrawX(centerX, centerY, self.gridSize / 10)

  #This is a helper function to determine whether or not a click at a given x and y coordinate is inside the grid
  #We use the bounding box helper class from earlier
  def IsInBoundingBox(self, clickX, clickY):
    #First we check if the x coordinate of the click is inside
    isBetweenLeftAndRight = clickX < self.boundingBox.rightBorder and clickX > self.boundingBox.leftBorder
    #Then we check if the y coordinate of the click is inside
    isBetweenTopAndBottom = clickY < self.boundingBox.bottomBorder and clickY > self.boundingBox.topBorder

    #We then return True only if the x and y coordinates are inside the grid
    return isBetweenLeftAndRight and isBetweenTopAndBottom

  #This is the function where we change the grid list depending on where the player clicks
  def Click(self, clickX, clickY, gridX, gridY):
    #These are references to variables outside of this class
    global turnCounter, currentGridX, currentGridY, canPlayAnywhere

    #We first make sure that the player can play in this grid, by checking :
      #If the click is inside the grid
      #If the grid is active
      #If we can play anywhere in the big grid
      #If this grid is acceptable to play in given the rules of the game
    if self.IsInBoundingBox(clickX, clickY) and self.active and ((gridX == currentGridX and gridY == currentGridY) or canPlayAnywhere):

      #First, we counteract the grid offset to determine the coordinates of the click relative to the grid
      #And not to the whole screen
      localClickX = clickX - self.topLeftX
      localClickY = clickY - self.topLeftY

      #We then use some math to transform the click coordinates into cell indices
      cellX = math.floor(localClickX / (self.gridSize / 3))
      cellY = math.floor(localClickY / (self.gridSize / 3))

      #We then check if we are allowed to play in that cell
      #Meaning that it has to be empty and not already have a symbol in it already
      if self.grid[cellY][cellX] == 0:
        #If we play in this cell, we set the grid of where the next player can play based on the cell that was chosen
        currentGridX = cellX
        currentGridY = cellY
        canPlayAnywhere = False

        #Then, depending on whether it is player 1's turn or player 2's, we add the corresponding symbol to the grid
        if turnCounter % 2 == 0:
          self.grid[cellY][cellX] = 1
        else:
          self.grid[cellY][cellX] = 2
        #We then augment the turn counter to proceed to the next turn
        turnCounter += 1

      #Finally, we check for a win for player 1 and 2
      if self.CheckWin() == 1:
        #If player 1 wins, the grid is set to not active and the grid's winner is set to player one
        self.active = False
        self.playerWon = 1

      #Same as above
      if self.CheckWin() == 2:
        self.active = False
        self.playerWon = 2

  #This function serves to see if somebody has won the grid
  #It is called every time someone places a symbol in any grid
  def CheckWin(self):
    #We first loop over both players, as we want to see which one has won
    for j in range(1,3):

      #This section is used to check if there is a win in any rows
      #We loop over all three rows and check whether they all have a 1 or all have a 2
      for i in range(3):
        row = self.grid[i][0] == j and self.grid[i][1] == j and self.grid[i][2] == j
        #If they do, we return the corresponding winner
        if row: return j
      
      #Same concept as for the rows, except for the columns
      for i in range(3):
        column = self.grid[0][i] == j and self.grid[1][i] == j and self.grid[2][i] == j
        if column: return j
      
      #We then check the diagonals, which are set as specific indices, which we can manually check
      diagonal1 = self.grid[0][0] == j and self.grid[1][1] == j and self.grid[2][2] == j
      if diagonal1: return j

      #Same as the first diagonal but with different indices to check for the second diagonal
      diagonal2 = self.grid[2][0] == j and self.grid[1][1] == j and self.grid[0][2] == j
      if diagonal2: return j

#This is a helper global function that takes in the center of the circle and the size
#And then uses pygame's function to draw a circle
def DrawCircle(centerX, centerY, size):
  pygame.draw.circle(screen, black, (centerX,centerY), size, width=1)

#To draw the x, we take in the center and the size
def DrawX(centerX, centerY, size):
  #We then draw two lines using pygame's function
  #The lines go from the top left of the x to the bottom right
  #And from the bottom left to the top right
  #This is done by offsetting the start end end coordinates of the lines based on the center and size of the X
  pygame.draw.line(screen, black, (centerX - size, centerY - size), (centerX + size, centerY + size))
  pygame.draw.line(screen, black, (centerX - size, centerY + size), (centerX + size, centerY - size))

#This is a helper function to draw a grid
#It takes in the coordinates of the top left corner, as well as the size of the grid and the width of the lines of the grid
def RenderGrid(topLeftX, topLeftY, gridSize, lineWidth):
  #We first draw the vertical lines of the grid, by looping over all the lines
  #Using some math, we determine the start and end position of each line
  for i in range(1, 3):
    pygame.draw.line(screen, black, (topLeftX + gridSize / 3 * i, topLeftY), (topLeftX + gridSize / 3 * i, topLeftY + gridSize), width=lineWidth)

  #Same as the vertical lines, but slightly adapted to draw horizontal lines
  for i in range(1, 3):
     pygame.draw.line(screen, black, (topLeftX, topLeftY + gridSize / 3 * i), (topLeftX + gridSize, topLeftY + gridSize / 3 * i), width=lineWidth)

#This is used to determine the global winner of the game, and not just for a simple grid
#Though the idea is very similar between the two
def CheckGlobalWin(grids):
  for j in range(1,3):
    #The functions are exactly the same, except we check for the same grid winner and not the same symbol in each of the lines of the big grid
    for i in range(3):
      row = grids[i][0].playerWon == j and grids[i][1].playerWon == j and grids[i][2].playerWon == j
      if row: return j
        
    for i in range(3):
      column = grids[0][i].playerWon == j and grids[1][i].playerWon == j and grids[2][i].playerWon == j
      if column: return j
        
    diagonal1 = grids[0][0].playerWon == j and grids[1][1].playerWon == j and grids[2][2].playerWon == j
    if diagonal1: return j

    diagonal2 = grids[2][0].playerWon == j and grids[1][1].playerWon == j and grids[0][2].playerWon == j
    if diagonal2: return j

#This is a two dimensional array of grids
#This array contains all of the smaller grids in the game
#And is used to determine the location of where the player should play as well as who won
grids = []
for y in range(3):
  grids.append([])
  for x in range(3):
    #We get the grid position on the screen based on the grid index
    gridX = x * 200 + ultimateGridOffset
    gridY = y * 200 + ultimateGridOffset
    #We add a new grid at a certain position based on it's index
    grids[y].append(Grid(gridX, gridY, 150, True))

# Game loop.
while True:
  #This is to erase the screen every frame, so that lines from the previous frames that
  #Were supposed to be erased don't stay and confuse the screen
  screen.fill(white)

  #This is a built-in function to get the mouse position on the screen, with the top left corner being 0,0
  mouseX, mouseY = pygame.mouse.get_pos()
  
  for event in pygame.event.get():
    #This checks if we have closed the game, and shuts down the program
    if event.type == QUIT:
      pygame.quit()
      sys.exit()

    #This checks if we have clicked
    if event.type == pygame.MOUSEBUTTONDOWN:
      #If we have, every grid has their Click function called 
      #and will each determine whether or not they are the grid that was clicked
      for y in range(3):
        for x in range(3):
          grids[y][x].Click(mouseX, mouseY, x, y)

  #Here, we check if the grid the player is supposed to play in is a valid place
  if grids[currentGridY][currentGridX].active == False:
    #If it isn't, the player is allowed to play anywhere
    canPlayAnywhere = True
  
  #We check if somebody has won the game
  if CheckGlobalWin(grids) != None:
    #If somebody did, we render some text on screen to indicate the game has ended and which player has won
    text_surface = my_font.render("Player " + str(CheckGlobalWin(grids)) + " won !", False, (0, 0, 0))
    screen.blit(text_surface, (250,0))
    canPlayAnywhere = False

  #This call to the function renders the big grid
  RenderGrid(75, 75, 600, 2)

  #We loop over every smaller grid to render them and the symbols they contain
  for y in range(3):
    for x in range(3):
      grids[y][x].RenderGrid()
      grids[y][x].RenderOX()
  
  #This is some code to advance to the next frame
  #As well as having the game clock advance
  #Without it, the game would just freeze
  pygame.display.flip()
  fpsClock.tick(fps)