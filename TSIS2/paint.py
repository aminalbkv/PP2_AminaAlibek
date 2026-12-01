
import pygame
from datetime import datetime

pygame.init()

WIDTH, HEIGHT = 1200, 800
TOOLBAR = 110

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TSIS 2 Paint")

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 20)

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

canvas = pygame.Surface((WIDTH, HEIGHT - TOOLBAR))
canvas.fill(WHITE)

tools = ["pencil", "line", "rectangle", "circle",
         "eraser", "fill", "text", "save"]

colors = [
    BLACK, (255, 0, 0), (0, 200, 0),
    (0, 0, 255), (255, 255, 0), (255, 0, 255)
]

tool = "pencil"
color = BLACK
size = 5
drawing = False
start = None
previous = None

def flood_fill(surface, pos, new_color):
    old_color = surface.get_at(pos)[:3]

    if old_color == new_color:
        return

    stack = [pos]
    w, h = surface.get_size()

    while stack:
        x, y = stack.pop()

        if not (0 <= x < w and 0 <= y < h):
            continue

        if surface.get_at((x, y))[:3] != old_color:
            continue

        surface.set_at((x, y), new_color)

        stack.extend([
            (x + 1, y), (x - 1, y),
            (x, y + 1), (x, y - 1)
        ])

def draw_shape(surface, selected, a, b, selected_color, brush_size):
    x1, y1 = a
    x2, y2 = b

    if selected == "line":
        pygame.draw.line(surface, selected_color, a, b, brush_size)

    elif selected == "rectangle":
        rect = pygame.Rect(
            min(x1, x2), min(y1, y2),
            abs(x2 - x1), abs(y2 - y1)
        )
        pygame.draw.rect(surface, selected_color, rect, brush_size)

    elif selected == "circle":
        radius = int(((x2-x1)**2 + (y2-y1)**2)**0.5)
        if radius > 0:
            pygame.draw.circle(surface, selected_color, a, radius, brush_size)

running = True

while running:
    mouse_x, mouse_y = pygame.mouse.get_pos()
    on_canvas = mouse_y >= TOOLBAR and mouse_x < WIDTH
    pos = (mouse_x, mouse_y - TOOLBAR)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                size = 3
            elif event.key == pygame.K_2:
                size = 7
            elif event.key == pygame.K_3:
                size = 15

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:

                mx, my = event.pos

                if my < 45:
                    index = mx // 120

                    if index < len(tools):
                        tool = tools[index]

                        if tool == "save":
                            name = datetime.now().strftime("paint_%Y%m%d_%H%M%S.png")
                            pygame.image.save(canvas, name)
                            tool = "pencil"

                elif my < TOOLBAR:
                    index = mx // 60

                    if index < len(colors):
                        color = colors[index]

                else:
                    p = (mx, my - TOOLBAR)

                    if tool == "fill":
                        flood_fill(canvas, p, color)

                    elif tool == "text":
                        image = font.render("Hello!", True, color)
                        canvas.blit(image, p)

                    else:
                        drawing = True
                        start = p
                        previous = p

                        if tool in ("pencil", "eraser"):
                            c = WHITE if tool == "eraser" else color
                            pygame.draw.circle(canvas, c, p, size)

        if event.type == pygame.MOUSEMOTION:
            if drawing and on_canvas:
                if tool in ("pencil", "eraser"):
                    c = WHITE if tool == "eraser" else color

                    pygame.draw.line(
                        canvas, c, previous, pos, size * 2
                    )
                    pygame.draw.circle(canvas, c, pos, size)
                    previous = pos

        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1 and drawing:
                drawing = False

                if tool in ("line", "rectangle", "circle"):
                    end = (
                        max(0, min(event.pos[0], WIDTH - 1)),
                        max(0, min(event.pos[1] - TOOLBAR, HEIGHT - TOOLBAR - 1))
                    )
                    draw_shape(canvas, tool, start, end, color, size)

    screen.fill((220, 220, 220))
    screen.blit(canvas, (0, TOOLBAR))

    # Shape preview
    if drawing and tool in ("line", "rectangle", "circle"):
        preview = canvas.copy()
        draw_shape(preview, tool, start, pos, color, size)
        screen.blit(preview, (0, TOOLBAR))

    # Toolbar
    for i, name in enumerate(tools):
        rect = pygame.Rect(i * 120, 5, 115, 35)
        bg = (150, 200, 255) if tool == name else (245, 245, 245)
        pygame.draw.rect(screen, bg, rect)
        pygame.draw.rect(screen, BLACK, rect, 1)
        label = font.render(name, True, BLACK)
        screen.blit(label, (rect.x + 8, rect.y + 7))

    # Colors
    for i, c in enumerate(colors):
        pygame.draw.rect(screen, c, (i * 60 + 5, 55, 45, 35))
        if color == c:
            pygame.draw.rect(screen, BLACK, (i * 60 + 3, 53, 49, 39), 2)

    info = font.render("Brush size: 1=3  2=7  3=15", True, BLACK)
    screen.blit(info, (420, 65))

    
    if on_canvas and tool in ("pencil", "eraser"):
        preview_color = WHITE if tool == "eraser" else color
        pygame.draw.circle(screen, preview_color, (mouse_x, mouse_y), size)
        pygame.draw.circle(screen, BLACK, (mouse_x, mouse_y), size, 1)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
