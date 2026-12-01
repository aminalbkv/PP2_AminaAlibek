import pygame

from racer import Racer, CAR_COLORS, DIFFICULTIES
from ui import draw_text, draw_button, draw_background

from persistence import (
    load_settings,
    save_settings,
    load_leaderboard,
    save_score
)

pygame.init()

WIDTH, HEIGHT = 400, 600

screen = pygame.display.set_mode((WIDTH, HEIGHT))

pygame.display.set_caption("TSIS 3 - Racer Game")

clock = pygame.time.Clock()

WHITE = (255, 255, 255)
GRAY = (170, 175, 185)
GREEN = (40, 220, 120)
RED = (240, 70, 70)

settings = load_settings()

game = Racer(screen, settings)

state = "menu"
username = ""

running = True


def cycle_option(current, options):

    index = options.index(current)

    return options[
        (index + 1) % len(options)
    ]


while running:

    click = None

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:
                click = event.pos

        if event.type == pygame.KEYDOWN:

            if state == "username":

                if event.key == pygame.K_BACKSPACE:

                    username = username[:-1]

                elif event.key == pygame.K_RETURN:

                    if username.strip():

                        game.reset()
                        state = "game"

                elif len(username) < 15:

                    if event.unicode.isprintable():

                        username += event.unicode

            if event.key == pygame.K_ESCAPE:

                state = "menu"

    # MAIN MENU
    if state == "menu":

        draw_background(screen, "RACER")

        draw_text(
            screen, "TSIS 3", 20, GRAY,
            200, 115
        )

        play = draw_button(
            screen, "Play", 80, 190
        )

        leaderboard = draw_button(
            screen, "Leaderboard", 80, 255
        )

        options = draw_button(
            screen, "Settings", 80, 320
        )

        quit_button = draw_button(
            screen, "Quit", 80, 385
        )

        if click:

            if play.collidepoint(click):

                username = ""
                state = "username"

            elif leaderboard.collidepoint(click):

                state = "leaderboard"

            elif options.collidepoint(click):

                state = "settings"

            elif quit_button.collidepoint(click):

                running = False

    # USERNAME ENTRY
    elif state == "username":

        draw_background(screen, "PLAYER NAME")

        draw_text(
            screen, "Enter your username",
            20, GRAY, 200, 150
        )

        pygame.draw.rect(
            screen,
            (60, 65, 80),
            (50, 200, 300, 55),
            border_radius=8
        )

        draw_text(
            screen,
            username + "|",
            23, WHITE, 200, 227
        )

        start = draw_button(
            screen, "Start Race", 80, 310
        )

        back = draw_button(
            screen, "Back", 80, 375
        )

        if click:

            if start.collidepoint(click):

                if username.strip():

                    game.reset()
                    state = "game"

            elif back.collidepoint(click):

                state = "menu"

    # GAME
    elif state == "game":

        game.update()
        game.draw()

        if game.game_over or game.finished:

            save_score(
                username,
                game.score,
                game.distance
            )

            state = "game_over"

    # SETTINGS
    elif state == "settings":

        draw_background(screen, "SETTINGS")

        sound_status = (
            "ON" if settings["sound"] else "OFF"
        )

        sound = draw_button(
            screen,
            f"Sound: {sound_status}",
            80, 160
        )

        color = draw_button(
            screen,
            f"Color: {settings['car_color']}",
            80, 230
        )

        difficulty = draw_button(
            screen,
            settings["difficulty"],
            80, 300
        )

        draw_text(
            screen, "Car preview",
            18, GRAY, 200, 380
        )

        preview = pygame.Rect(
            180, 400, 40, 70
        )

        game.draw_car(
            preview,
            CAR_COLORS[settings["car_color"]]
        )

        back = draw_button(
            screen, "Back", 80, 510
        )

        if click:

            if sound.collidepoint(click):

                settings["sound"] = (
                    not settings["sound"]
                )

            elif color.collidepoint(click):

                settings["car_color"] = cycle_option(
                    settings["car_color"],
                    list(CAR_COLORS.keys())
                )

            elif difficulty.collidepoint(click):

                settings["difficulty"] = cycle_option(
                    settings["difficulty"],
                    list(DIFFICULTIES.keys())
                )

            elif back.collidepoint(click):

                state = "menu"

            save_settings(settings)

    # LEADERBOARD
    elif state == "leaderboard":

        draw_background(screen, "LEADERBOARD")

        records = load_leaderboard()

        draw_text(
            screen, "#", 16, GRAY, 25, 130
        )

        draw_text(
            screen, "Name", 16, GRAY, 115, 130
        )

        draw_text(
            screen, "Score", 16, GRAY, 240, 130
        )

        draw_text(
            screen, "Distance", 16, GRAY, 335, 130
        )

        for index, record in enumerate(records[:10]):

            y = 165 + index * 32

            draw_text(
                screen, str(index + 1),
                17, WHITE, 25, y
            )

            draw_text(
                screen, record["name"][:12],
                15, WHITE, 115, y
            )

            draw_text(
                screen, str(record["score"]),
                17, WHITE, 240, y
            )

            draw_text(
                screen,
                f"{record['distance']}m",
                16, WHITE, 335, y
            )

        if not records:

            draw_text(
                screen, "No records yet",
                20, GRAY, 200, 280
            )

        back = draw_button(
            screen, "Back", 80, 520
        )

        if click and back.collidepoint(click):

            state = "menu"

    # GAME OVER / FINISH
    elif state == "game_over":

        title = (
            "RACE COMPLETE"
            if game.finished
            else "GAME OVER"
        )

        draw_background(screen, title)

        draw_text(
            screen, username,
            22, GRAY, 200, 130
        )

        draw_text(
            screen,
            f"Score: {game.score}",
            30, GREEN, 200, 195
        )

        draw_text(
            screen,
            f"Distance: {int(game.distance)} m",
            22, WHITE, 200, 250
        )

        draw_text(
            screen,
            f"Coins: {game.coins}",
            22, WHITE, 200, 295
        )

        retry = draw_button(
            screen, "Retry", 80, 370
        )

        menu = draw_button(
            screen, "Main Menu", 80, 435
        )

        if click:

            if retry.collidepoint(click):

                game.reset()
                state = "game"

            elif menu.collidepoint(click):

                state = "menu"

    pygame.display.flip()

    clock.tick(60)

pygame.quit()