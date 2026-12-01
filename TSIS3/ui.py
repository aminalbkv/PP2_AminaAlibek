import pygame

WHITE = (255, 255, 255)
DARK = (22, 26, 35)
BLUE = (40, 120, 240)
LIGHT_BLUE = (75, 155, 255)
GRAY = (170, 175, 185)


def draw_text(screen, text, size, color, x, y):
    font = pygame.font.SysFont(
        "Arial", size, bold=True
    )

    image = font.render(text, True, color)

    rect = image.get_rect(center=(x, y))

    screen.blit(image, rect)


def draw_button(screen, text, x, y,
                width=240, height=45):

    rect = pygame.Rect(x, y, width, height)

    mouse = pygame.mouse.get_pos()

    color = (
        LIGHT_BLUE
        if rect.collidepoint(mouse)
        else BLUE
    )

    pygame.draw.rect(
        screen, color, rect,
        border_radius=10
    )

    draw_text(
        screen, text, 22, WHITE,
        rect.centerx, rect.centery
    )

    return rect


def draw_background(screen, title):
    screen.fill(DARK)

    draw_text(
        screen, title, 36, WHITE,
        screen.get_width() // 2, 70
    )