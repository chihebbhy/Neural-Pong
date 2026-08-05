from random import random
from settings import HEIGHT,WIDTH, COMPUTER_LEVEL, COMPUTER_TOLERANCE
# computer will always play left side (player1)
# this function returns one of three
# "UP"
# "STAY"
# "DOWN"

def computerMove(ball,player1):
    if player1.side == 0: # left side
        calc = ball.pos.x < WIDTH/2
    else: # right side
        calc = ball.pos.x > WIDTH/2
    if(not calc):
        # go back to middle
        return goToMiddle(player1)
    else:
        # play normally and follow ball
        return followBall(ball,player1)

def followBall(ball, player):
    if random() > COMPUTER_LEVEL:  # COMPUTER_LEVEL as 0.0-1.0 "reaction chance"
        return "STAY"
    diff = player.rect.centery - ball.pos.y
    if diff < -COMPUTER_TOLERANCE:
        return "DOWN"
    elif diff > COMPUTER_TOLERANCE:
        return "UP"
    return "STAY"

def goToMiddle(player):
    if player.rect.centery< HEIGHT / 2:
        return "DOWN"
    elif player.rect.centery > HEIGHT / 2:
        return "UP"
    return "STAY"