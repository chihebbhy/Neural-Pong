from pygame import Vector2
from random import randint, choice
# Window parameters
SIZE = WIDTH, HEIGHT = 1280, 720

# Game parameters
GAME_SPEED = 1.5  # multiplier for game speed, 1.0 is normal speed
UPKEY = -200 * GAME_SPEED
DOWNKEY = 200 * GAME_SPEED
GAMES_TO_WIN = 5
FPS = 60


# Player parameters
RECT_WIDTH = 50
RECT_HEIGHT = 200
RECT_SIZE = RECT_WIDTH, RECT_HEIGHT = 50, 200
RECT_PADDING = 20
RECT_COLOR = (255,255,255)

# Ball parameters 
BALL_RADIUS = 30
BALL_POSITION = Vector2(WIDTH/2, HEIGHT/2)
BALL_COLOR = (100,0,20)
BALL_MAX_SPEED = 600 * GAME_SPEED

def random_ball_velocity(min_speed=200, max_speed=400, max_angle_ratio=0.6):
    """
    Random horizontal direction (left or right, never zero) with randomized
    speed and angle, keeping vy from ever completely dominating vx.
    """
    min_speed = int(GAME_SPEED * min_speed)
    max_speed = int(GAME_SPEED * max_speed)

    direction = choice([-1, 1])                      # never 0 — always moving toward a side
    speed_x = direction * randint(min_speed, max_speed)
    speed_y = randint(-int(max_speed * max_angle_ratio), int(max_speed * max_angle_ratio))
    return Vector2(speed_x, speed_y)


# Computer player parameters
COMPUTER_LEVEL = 1  # 0.0-1.0 "reaction chance"
COMPUTER_TOLERANCE = 0

