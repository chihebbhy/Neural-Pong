import math
import pygame
from settings import BALL_MAX_SPEED, WIDTH, HEIGHT, BALL_RADIUS, BALL_POSITION, random_ball_velocity, BALL_COLOR
class Ball:
    def __init__(self,color=BALL_COLOR):
        self.pos = BALL_POSITION.copy()
        self.color = color
        self.velocity = random_ball_velocity()
        self.radius = BALL_RADIUS
    def physics(self,dt,screen,player1,player2):
        self.pos += self.velocity * dt

        # returns 0 if no wall, 1 if bottom wall, 2 if right, 3 if top, 4 if left
        wall = ball_touches_wall(self,WIDTH, HEIGHT)
        if(wall == 1): # bottom
            self.pos.y = HEIGHT - self.radius
            self.velocity.y *= -1
        if(wall == 2): # right
            return "RIGHT"
        if(wall == 3): # top
            self.pos.y = self.radius
            self.velocity.y *= -1
        if(wall == 4): # left
            return "LEFT"

        # check if ball touches player1 or player2
        if self.velocity.x < 0:
            touch1 = circle_touches_rect(player1.rect,self.pos,self.radius)
            if(touch1 is not None):
                if touch1 == "top":
                    self.pos.y = player1.rect.top - self.radius
                    self.velocity.y *= -1
                    return "P1_EDGE"
                elif touch1 == "bottom":
                    self.pos.y = player1.rect.bottom + self.radius
                    self.velocity.y *= -1
                    return "P1_EDGE"
                else:
                    offset = (self.pos.y - player1.rect.centery) / (player1.height / 2)
                    offset = max(-1, min(1, offset))
                    speed = self.velocity.length()
                    max_bounce_angle = 60
                    angle = offset * max_bounce_angle
                    angle_rad = math.radians(angle)
                    self.velocity.x = abs(speed * math.cos(angle_rad))  # bounces back toward the right
                    self.velocity.y = speed * math.sin(angle_rad)
                    self.pos.x = player1.rect.right + self.radius
                    if(self.velocity.length() * 1.05 < BALL_MAX_SPEED):
                        self.velocity *= 1.05
                    return "P1_HIT"

        elif self.velocity.x > 0:
            touch2 = circle_touches_rect(player2.rect, self.pos, self.radius)

            if touch2 is not None:
                if touch2 == "top":
                    self.pos.y = player2.rect.top - self.radius
                    self.velocity.y *= -1
                    return "P2_EDGE"
                elif touch2 == "bottom":
                    self.pos.y = player2.rect.bottom + self.radius
                    self.velocity.y *= -1
                    return "P2_EDGE"
                else:
                    # --- new angle-based bounce ---
                    offset = (self.pos.y - player2.rect.centery) / (player2.height / 2)
                    offset = max(-1, min(1, offset))  # clamp in case of overlap edge cases

                    speed = self.velocity.length()  # preserve current speed magnitude
                    max_bounce_angle = 60  # degrees, tweak to taste — higher = more extreme angles possible

                    angle = offset * max_bounce_angle
                    angle_rad = math.radians(angle)

                    self.velocity.x = -abs(speed * math.cos(angle_rad))  # bounces back toward the left (away from player2)
                    self.velocity.y = speed * math.sin(angle_rad)

                    self.pos.x = player2.rect.left - self.radius
                    if(self.velocity.length() * 1.05 < BALL_MAX_SPEED):
                        self.velocity *= 1.05
                    return "P2_HIT"
        return None  # no wall or paddle collision
    def reset(self):
        self.pos = BALL_POSITION.copy()
        self.velocity = random_ball_velocity()
    def draw(self,screen):
        pygame.draw.circle(screen,self.color, ( int(self.pos.x) , int(self.pos.y) ) , self.radius)

def ball_touches_wall(ball, width, height):
    # Check bottom
    if ball.pos.y + ball.radius > height:
        return 1
    # Check right
    if ball.pos.x + ball.radius > width:
        return 2 
    # Check top
    if ball.pos.y - ball.radius < 0:
        return 3
    # Check left
    if ball.pos.x - ball.radius < 0 :
        return 4
    return 0

def circle_touches_rect(rect, circle_pos, radius):
    cx, cy = circle_pos

    # Closest point on rectangle to circle center
    closest_x = max(rect.left, min(cx, rect.right))
    closest_y = max(rect.top, min(cy, rect.bottom))

    dx = cx - closest_x
    dy = cy - closest_y
    distance_sq = dx * dx + dy * dy

    # No collision
    if distance_sq > radius * radius:
        return None

    # Circle center is inside rectangle
    if rect.left < cx < rect.right and rect.top < cy < rect.bottom:
        # Find the nearest edge
        distances = {
            "left": cx - rect.left,
            "right": rect.right - cx,
            "top": cy - rect.top,
            "bottom": rect.bottom - cy
        }
        return min(distances, key=distances.get)

    # Collision with outside edge/corner
    if distance_sq == 0:
        return "inside"

    # Use collision direction
    if abs(dx) > abs(dy):
        return "right" if dx > 0 else "left"
    else:
        return "bottom" if dy > 0 else "top"