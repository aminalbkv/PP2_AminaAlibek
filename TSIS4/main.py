import pygame
import json
import math
from array import array
from pathlib import Path

from game import SnakeGame, WIDTH, HEIGHT
from db import (
    get_player_id,
    save_result,
    get_personal_best,
    get_leaderboard
)

pygame.mixer.pre_init(44100, -16, 1, 512)
pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TSIS4 - Snake Game")

clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 22)
small_font = pygame.font.SysFont("Arial", 16)
title_font = pygame.font.SysFont("Arial", 46, bold=True)

BACKGROUND = (17, 29, 25)
GREEN = (80, 200, 120)
WHITE = (240, 240, 240)
BUTTON = (36, 65, 49)
HOVER = (50, 95, 65)

SETTINGS_PATH = Path(__file__).parent / "settings.json"


# Load settings
def load_settings():
    defaults = {
        "snake_color": [76, 185, 108],
        "grid": True,
        "sound": True
    }

    try:
        with open(SETTINGS_PATH, "r") as file:
            defaults.update(json.load(file))
    except (FileNotFoundError, ValueError):
        pass

    return defaults


# Save settings
def save_settings():
    with open(SETTINGS_PATH, "w") as file:
        json.dump(settings, file, indent=4)


settings = load_settings()


# Generate simple game sounds
def make_sound(frequency):
    if not pygame.mixer.get_init():
        return None

    samples = array("h", [
        int(5000 * math.sin(2 * math.pi * frequency * i / 44100))
        for i in range(4410)
    ])

    return pygame.mixer.Sound(buffer=samples)


sounds = {
    "eat": make_sound(700),
    "poison": make_sound(200),
    "power": make_sound(1000),
    "game_over": make_sound(120)
}


def play_sound(name):
    if settings["sound"] and sounds.get(name):
        sounds[name].play()


# Draw centered text
def draw_text(text, y, color=WHITE, used_font=font):
    image = used_font.render(str(text), True, color)
    rect = image.get_rect(center=(WIDTH // 2, y))
    screen.blit(image, rect)


# Draw button
def button(text, x, y, w=260, h=48):
    rect = pygame.Rect(x, y, w, h)

    color = HOVER if rect.collidepoint(
        pygame.mouse.get_pos()
    ) else BUTTON

    pygame.draw.rect(
        screen, color, rect,
        border_radius=10
    )

    image = font.render(text, True, WHITE)
    screen.blit(image, image.get_rect(center=rect.center))

    return rect


# Application variables
state = "menu"
username = ""
player_id = None
personal_best = 0
game = None
leaderboard = []
error = ""

running = True
center_x = WIDTH // 2 - 130


# Start new game
def start_game():
    global game, state, player_id, personal_best, error

    if not username.strip():
        error = "Please enter your username!"
        return

    try:
        player_id = get_player_id(username.strip())
        personal_best = get_personal_best(player_id)

        game = SnakeGame(settings, personal_best)

        state = "playing"
        error = ""

    except Exception as exc:
        error = "Database error. Check terminal."
        print(exc)


# Finish game and save result
def finish_game():
    global state, personal_best, error

    error = ""

    try:
        save_result(player_id, game.score, game.level)
        personal_best = get_personal_best(player_id)

    except Exception as exc:
        error = "Result could not be saved."
        print(exc)

    personal_best = max(personal_best, game.score)
    state = "game_over"


# Main application loop
while running:

    screen.fill(BACKGROUND)

    click = None

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                click = event.pos

        if event.type == pygame.KEYDOWN:

            if state == "menu":

                if event.key == pygame.K_BACKSPACE:
                    username = username[:-1]

                elif event.key == pygame.K_RETURN:
                    start_game()

                elif event.unicode.isprintable():
                    if len(username) < 50:
                        username += event.unicode

            elif state == "playing":

                if event.key == pygame.K_ESCAPE:
                    finish_game()
                else:
                    game.handle_key(event.key)

    # MAIN MENU
    if state == "menu":

        draw_text("SNAKE GAME", 65, GREEN, title_font)
        draw_text("Enter your username", 130)

        input_rect = pygame.Rect(
            center_x, 155, 260, 45
        )

        pygame.draw.rect(
            screen, BUTTON, input_rect,
            border_radius=8
        )

        pygame.draw.rect(
            screen, GREEN, input_rect,
            2, border_radius=8
        )

        draw_text(username[-22:] or "Type here...", 177)

        play = button("Play", center_x, 230)
        leaders = button("Leaderboard", center_x, 290)
        options = button("Settings", center_x, 350)
        quit_btn = button("Quit", center_x, 410)

        draw_text(error, 490, (255, 100, 100), small_font)

        if click:

            if play.collidepoint(click):
                start_game()

            elif leaders.collidepoint(click):
                try:
                    leaderboard = get_leaderboard()
                    state = "leaderboard"
                    error = ""
                except Exception as exc:
                    error = "Database error."
                    print(exc)

            elif options.collidepoint(click):
                state = "settings"

            elif quit_btn.collidepoint(click):
                running = False

    # GAMEPLAY
    elif state == "playing":

        result = game.update()

        if result:
            play_sound(result)

        game.draw(screen, font)

        if game.game_over:
            finish_game()

    # GAME OVER SCREEN
    elif state == "game_over":

        draw_text(
            "GAME OVER", 80,
            (255, 100, 100), title_font
        )

        draw_text(f"Final Score: {game.score}", 165)
        draw_text(f"Level Reached: {game.level}", 210)
        draw_text(f"Personal Best: {personal_best}", 255, GREEN)

        retry = button("Retry", center_x, 320)
        menu = button("Main Menu", center_x, 380)

        draw_text(error, 460, (255, 100, 100), small_font)

        if click:

            if retry.collidepoint(click):
                start_game()

            elif menu.collidepoint(click):
                state = "menu"
                error = ""

    # LEADERBOARD SCREEN
    elif state == "leaderboard":

        draw_text("LEADERBOARD", 45, GREEN, title_font)

        headers = ["Rank", "Username", "Score", "Level", "Date"]
        positions = [25, 90, 310, 400, 480]

        for header, x in zip(headers, positions):
            image = font.render(header, True, GREEN)
            screen.blit(image, (x, 95))

        for i, row in enumerate(leaderboard):

            name, score, level, date = row

            values = [
                str(i + 1),
                name[:20],
                str(score),
                str(level),
                date.strftime("%d.%m.%Y")
            ]

            y = 135 + i * 32

            pygame.draw.rect(
                screen, BUTTON,
                (15, y - 3, WIDTH - 30, 29),
                border_radius=5
            )

            for value, x in zip(values, positions):
                image = small_font.render(value, True, WHITE)
                screen.blit(image, (x, y))

        if not leaderboard:
            draw_text("No results yet", 250)

        back = button("Back", center_x, 510)

        if click and back.collidepoint(click):
            state = "menu"

    # SETTINGS SCREEN
    elif state == "settings":

        draw_text("SETTINGS", 50, GREEN, title_font)

        grid_btn = button(
            "Grid: " + ("ON" if settings["grid"] else "OFF"),
            center_x, 100
        )

        sound_btn = button(
            "Sound: " + ("ON" if settings["sound"] else "OFF"),
            center_x, 160
        )

        draw_text("Snake Color (RGB)", 240)

        channels = ["Red", "Green", "Blue"]

        for i, channel in enumerate(channels):

            y = 275 + i * 55
            value = settings["snake_color"][i]

            image = font.render(
                f"{channel}: {value}", True, WHITE
            )

            screen.blit(image, (110, y))

            slider_rect = pygame.Rect(280, y, 255, 22)

            pygame.draw.rect(
                screen, (70, 80, 75), slider_rect,
                border_radius=5
            )

            color = [0, 0, 0]
            color[i] = 255

            pygame.draw.rect(
                screen, color,
                (280, y, value, 22),
                border_radius=5
            )

            pygame.draw.circle(
                screen, WHITE,
                (280 + value, y + 11), 7
            )

            if pygame.mouse.get_pressed()[0]:

                mx, my = pygame.mouse.get_pos()

                if slider_rect.inflate(12, 10).collidepoint(mx, my):
                    settings["snake_color"][i] = max(
                        0, min(255, mx - 280)
                    )
                    save_settings()

        # Color preview
        pygame.draw.rect(
            screen,
            settings["snake_color"],
            (WIDTH // 2 - 45, 440, 90, 35),
            border_radius=8
        )

        save_btn = button("Save & Back", center_x, 510)

        if click:

            if grid_btn.collidepoint(click):
                settings["grid"] = not settings["grid"]
                save_settings()

            elif sound_btn.collidepoint(click):
                settings["sound"] = not settings["sound"]
                save_settings()

            elif save_btn.collidepoint(click):
                save_settings()
                state = "menu"

    pygame.display.flip()
    clock.tick(60)

pygame.quit()