import pygame

RED = (255, 0, 0)
RADIUS = 25
STEP = 20

def draw_ball(screen, x, y):
    pygame.draw.circle(screen, RED, (x, y), RADIUS)