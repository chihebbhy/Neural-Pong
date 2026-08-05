import pygame
from settings import WIDTH, HEIGHT, RECT_SIZE, RECT_COLOR, RECT_PADDING
class Player:
        # a white rectangle to play with
    numOfPlayers = 0
    def __init__(self,name="Player 1",side=0):
        self.name = name
        self.side = side
        self.score = 0
        self.width, self.height  = RECT_SIZE
        Player.numOfPlayers += 1

        posx = RECT_PADDING if self.side == 0 else WIDTH - RECT_PADDING - self.width
        self.rect = pygame.Rect(posx, HEIGHT/2 - self.height/2 ,self.width ,self.height)

    def move(self,distance):
        self.rect.y += distance
        if(self.rect.bottom > HEIGHT):
            self.rect.bottom = HEIGHT
        elif(self.rect.top < 0):
            self.rect.top = 0

    def draw(self,screen):
        pygame.draw.rect(screen,RECT_COLOR,self.rect)
    def addScore(self,num):
        self.score += num
    def reset(self):
        posx = RECT_PADDING if self.side == 0 else WIDTH - RECT_PADDING - self.width
        self.rect = pygame.Rect(posx, HEIGHT/2 - self.height/2 ,self.width ,self.height)
