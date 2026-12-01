import pygame
from ball import draw_ball, RADIUS, STEP

pygame.init()

WIDTH, HEIGHT = 600, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

x, y = WIDTH // 2, HEIGHT // 2

running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                x -= STEP
            if event.key == pygame.K_RIGHT:
                x += STEP
            if event.key == pygame.K_UP:
                y -= STEP
            if event.key == pygame.K_DOWN:
                y += STEP

    if x - RADIUS > WIDTH:
        x = -RADIUS
    if x + RADIUS < 0:
        x = WIDTH + RADIUS
    if y - RADIUS > HEIGHT:
        y = -RADIUS
    if y + RADIUS < 0:
        y = HEIGHT + RADIUS

    screen.fill((255, 255, 255))
    draw_ball(screen, x, y)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()