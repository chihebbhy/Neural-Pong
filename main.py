# to run this file, you need to install pygame library
# pip install pygame
# or use myenv ( ./myenv/bin/Activate.ps1 ) and then run the file
# select interpreter using cntrl+shift+p and select myenv
import pygame
import ball as b
import player as p
from settings import SIZE, UPKEY, DOWNKEY, GAMES_TO_WIN, FPS, RECT_PADDING 
from computerPlayer import computerMove
from neuronPlayer import aiMove


def askForChoice(prompt, valid_range):
    """Repeatedly asks for an integer within valid_range, re-prompting on bad input."""
    while True:
        raw = input(prompt).strip()
        if raw.isdigit() and int(raw) in valid_range:
            return int(raw)
        print(f"Please enter a number between {valid_range.start} and {valid_range.stop - 1}.")


def askForGameMode():
    print("Select Game Mode:")
    print("1. Player vs Player")
    print("2. Player vs Neural Network")
    print("3. Player vs Computer")
    print("4. Computer vs Neural Network")
    return askForChoice("Enter your choice (1-4): ", range(1, 5))


def askForName(default):
    name = input(f"Name for {default} (leave blank to use '{default}'): ").strip()
    return name if name else default


def askForPlayerNames(mode):
    """Only asks for a name when that side is actually human-controlled."""
    p1_is_human = mode in (1, 2, 3)
    p2_is_human = mode == 1

    name1 = askForName("Player 1") if p1_is_human else "Computer"
    name2 = askForName("Player 2") if p2_is_human else ("Neural Network" if mode in (2, 4) else "Computer")

    return name1, name2


def askForPointsToWin():
    raw = input(f"Points to win (leave blank for default of {GAMES_TO_WIN}): ").strip()
    if raw.isdigit() and int(raw) > 0:
        return int(raw)
    return GAMES_TO_WIN


def askForWindowMode():
    print("Window mode:")
    print("1. Fullscreen")
    print("2. Windowed")
    choice = askForChoice("Enter your choice (1-2): ", range(1, 3))
    return pygame.FULLSCREEN | pygame.SCALED if choice == 1 else pygame.SCALED

def fit_name(name):
        surface = font_name.render(name, True, (200, 200, 200))
        while surface.get_width() > max_name_width and len(name) > 1:
            name = name[:-1]
            surface = font_name.render(name + "…", True, (200, 200, 200))
        return surface
mode = askForGameMode()
name1, name2 = askForPlayerNames(mode)
points_to_win = askForPointsToWin()
window_flags = askForWindowMode()


# ============================================================
# Game setup
# ============================================================
pygame.init()
screen = pygame.display.set_mode(SIZE, window_flags)
pygame.display.set_caption("Pong")
clock = pygame.time.Clock()
running = True
dt = 0

player1 = p.Player(name1, 0)
player2 = p.Player(name2, 1)
ball = b.Ball()

font_score = pygame.font.Font(None, 80)
font_name = pygame.font.Font(None, 36)


def resetGame():
    ball.reset()
    player1.reset()
    player2.reset()


def endGame(winner):
    print(f"{winner.name} won the game, {player1.score}-{player2.score}!")
    global running
    running = False


# ============================================================
# Main loop
# ============================================================
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            running = False

    screen.fill("black")

    # center line
    center_rect = pygame.Rect(SIZE[0] / 2 - 10, 0, 20, SIZE[1])
    pygame.draw.rect(screen, (170, 170, 170), center_rect)

    if mode == 1:
        keys = pygame.key.get_pressed()
        if keys[pygame.K_z]:
            player1.move(UPKEY * dt)
        if keys[pygame.K_s]:
            player1.move(DOWNKEY * dt)
        if keys[pygame.K_UP]:
            player2.move(UPKEY * dt)
        if keys[pygame.K_DOWN]:
            player2.move(DOWNKEY * dt)

    elif mode == 2:
        keys = pygame.key.get_pressed()
        if keys[pygame.K_z]:
            player1.move(UPKEY * dt)
        if keys[pygame.K_s]:
            player1.move(DOWNKEY * dt)

        move = aiMove(ball, player1, player2)
        if move == "UP":
            player2.move(UPKEY * dt)
        elif move == "DOWN":
            player2.move(DOWNKEY * dt)

    elif mode == 3:
        keys = pygame.key.get_pressed()
        if keys[pygame.K_z]:
            player1.move(UPKEY * dt)
        if keys[pygame.K_s]:
            player1.move(DOWNKEY * dt)

        move = computerMove(ball, player2)
        if move == "UP":
            player2.move(UPKEY * dt)
        elif move == "DOWN":
            player2.move(DOWNKEY * dt)

    elif mode == 4:
        move1 = computerMove(ball, player1)
        if move1 == "UP":
            player1.move(UPKEY * dt)
        elif move1 == "DOWN":
            player1.move(DOWNKEY * dt)

        move2 = aiMove(ball, player1, player2)
        if move2 == "UP":
            player2.move(UPKEY * dt)
        elif move2 == "DOWN":
            player2.move(DOWNKEY * dt)

    # ball physics
    wallTouched = ball.physics(dt, screen, player1, player2)
    if wallTouched == "RIGHT":
        player1.addScore(1)
        print(f"{player1.name} {player1.score} - {player2.score} {player2.name}")
        if player1.score >= points_to_win:
            endGame(player1)
            continue
        resetGame()

    elif wallTouched == "LEFT":
        player2.addScore(1)
        print(f"{player1.name} {player1.score} - {player2.score} {player2.name}")
        if player2.score >= points_to_win:
            endGame(player2)
            continue
        resetGame()

    # draw players and ball
    player1.draw(screen)
    player2.draw(screen)
    ball.draw(screen)


    # score, split into two independently-positioned halves so it can never
    # collide with the name labels regardless of digit count or name length
    score1_surface = font_score.render(str(player1.score), True, (255, 255, 255))
    score2_surface = font_score.render(str(player2.score), True, (255, 255, 255))
    screen.blit(score1_surface, (SIZE[0] // 2 - 100 - score1_surface.get_width(), 20))
    screen.blit(score2_surface, (SIZE[0] // 2 + 100, 20))

    # player names, anchored above each player's own paddle column,
    # truncated if still too wide for the available space
    max_name_width = player1.rect.width + RECT_PADDING + 400

    

    name1_surface = fit_name(player1.name)
    name2_surface = fit_name(player2.name)
    screen.blit(name1_surface, (SIZE[0] // 2 - 200 - name1_surface.get_width(), 30))
    screen.blit(name2_surface, (SIZE[0] // 2 + 200, 30))

    pygame.display.flip()

    # dt in seconds, used for framerate-independent physics
    dt = clock.tick(FPS) / 1000

pygame.quit()