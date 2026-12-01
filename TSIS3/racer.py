import pygame
import random
import math
from array import array

WIDTH, HEIGHT = 400, 600
FINISH = 2000

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (65, 65, 65)
GREEN = (40, 130, 60)
RED = (220, 40, 40)

CAR_COLORS = {
    "Blue": (30, 120, 255),
    "Red": (220, 40, 40),
    "Green": (40, 200, 100),
    "Pink": (255, 120, 180)
}

COIN_COLORS = {
    1: (184, 115, 51),
    2: (192, 192, 192),
    3: (255, 215, 0)
}

POWER_COLORS = {
    "Nitro": (40, 200, 255),
    "Shield": (80, 120, 255),
    "Repair": (40, 220, 100)
}

DIFFICULTIES = {
    "Easy": 3,
    "Normal": 5,
    "Hard": 7
}

LANES = [100, 200, 300]


class Racer:

    def __init__(self, screen, settings):

        self.screen = screen
        self.settings = settings

        self.font = pygame.font.SysFont("Arial", 17)
        self.coin_font = pygame.font.SysFont(
            "Arial", 16, bold=True
        )

        self.sound = None

        if pygame.mixer.get_init():
            try:
                rate, _, channels = pygame.mixer.get_init()

                samples = array("h")

                for i in range(int(rate * 0.12)):
                    value = int(
                        5000 * math.sin(
                            2 * math.pi * 700 * i / rate
                        )
                    )

                    samples.extend([value] * channels)

                self.sound = pygame.mixer.Sound(
                    buffer=samples.tobytes()
                )

            except pygame.error:
                pass

        self.reset()

    def reset(self):

        self.player = pygame.Rect(180, 500, 40, 70)

        self.enemies = []
        self.obstacles = []
        self.powerups = []

        self.coins = 0
        self.coin_score = 0
        self.bonus = 0
        self.score = 0
        self.distance = 0

        self.enemy_speed = DIFFICULTIES[
            self.settings["difficulty"]
        ]

        self.road_speed = 5
        self.road_offset = 0

        self.active_power = None
        self.power_end = 0
        self.slow_end = 0
        self.boost_end = 0

        self.enemy_timer = 0
        self.obstacle_timer = 0
        self.power_timer = 0

        self.checkpoint = 0
        self.checkpoint_end = 0

        self.game_over = False
        self.finished = False

        self.coin, self.coin_weight = self.generate_coin()

    def play_sound(self):

        if self.settings["sound"] and self.sound:
            self.sound.play()

    def generate_coin(self):

        rect = pygame.Rect(
            random.randint(65, 310),
            -random.randint(30, 200),
            24, 24
        )

        weight = random.choice([1, 2, 3])

        return rect, weight

    def safe_spawn(self, width, height):

        objects = [
            item["rect"]
            for item in self.enemies
            + self.obstacles
            + self.powerups
        ]

        # Leave at least one lane free
        blocked = set()

        for lane in LANES:
            zone = pygame.Rect(
                lane - 45, -160, 90, 300
            )

            if any(zone.colliderect(r) for r in objects):
                blocked.add(lane)

        if len(blocked) >= 2:
            return None

        lanes = LANES.copy()
        random.shuffle(lanes)

        for lane in lanes:

            rect = pygame.Rect(
                lane - width // 2,
                -height - 20,
                width,
                height
            )

            safe_area = rect.inflate(30, 160)

            if lane not in blocked and not any(
                safe_area.colliderect(other)
                for other in objects + [self.player]
            ):
                return rect

        return None

    def spawn_enemy(self):

        rect = self.safe_spawn(40, 70)

        if rect:
            self.enemies.append({
                "rect": rect,
                "color": random.choice([
                    RED,
                    (255, 160, 30),
                    (160, 80, 220)
                ])
            })

    def spawn_obstacle(self):

        rect = self.safe_spawn(65, 30)

        if rect:

            kind = random.choice([
                "Barrier",
                "Oil",
                "Bump",
                "Moving",
                "Boost"
            ])

            self.obstacles.append({
                "rect": rect,
                "type": kind,
                "direction": 1,
                "origin": rect.x
            })

    def spawn_powerup(self):

        rect = self.safe_spawn(30, 30)

        if rect:
            self.powerups.append({
                "rect": rect,
                "type": random.choice([
                    "Nitro", "Shield", "Repair"
                ]),
                "created": pygame.time.get_ticks()
            })

    def activate_power(self, kind):

        now = pygame.time.get_ticks()

        self.active_power = None
        self.bonus += 50

        if kind == "Nitro":

            self.active_power = "Nitro"
            self.power_end = now + 4000

        elif kind == "Shield":

            self.active_power = "Shield"

        elif kind == "Repair":

            targets = [
                item for item in self.obstacles
                if item["type"] != "Boost"
            ]

            if targets:
                nearest = min(
                    targets,
                    key=lambda item: abs(
                        item["rect"].centery
                        - self.player.centery
                    )
                )

                self.obstacles.remove(nearest)

            self.slow_end = 0

        self.play_sound()

    def collision(self):

        if self.active_power == "Shield":

            self.active_power = None
            self.play_sound()

        else:
            self.game_over = True

    def update(self):

        if self.game_over or self.finished:
            return

        now = pygame.time.get_ticks()

        # Player movement from Practice 11
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT]:
            self.player.x = max(
                60, self.player.x - 5
            )

        if keys[pygame.K_RIGHT]:
            self.player.x = min(
                300, self.player.x + 5
            )

        # Nitro timeout
        if self.active_power == "Nitro":
            if now >= self.power_end:
                self.active_power = None

        # Road speed
        speed = self.road_speed

        if self.active_power == "Nitro":
            speed += 5

        if now < self.boost_end:
            speed += 3

        if now < self.slow_end:
            speed = max(2, speed - 3)

        self.road_offset = (
            self.road_offset + speed
        ) % 100

        # Distance and difficulty
        self.distance += speed / 15

        level = int(self.distance // 400)

        difficulty = DIFFICULTIES[
            self.settings["difficulty"]
        ]

        enemy_interval = max(
            450, 1700 - level * 220
            - (difficulty - 5) * 100
        )

        obstacle_interval = max(
            650, 2300 - level * 300
            - (difficulty - 5) * 100
        )

        # Spawn traffic
        if now - self.enemy_timer > enemy_interval:

            self.spawn_enemy()
            self.enemy_timer = now

        # Spawn obstacles
        if now - self.obstacle_timer > obstacle_interval:

            self.spawn_obstacle()
            self.obstacle_timer = now

        # Spawn power-ups
        if now - self.power_timer > 6500:

            self.spawn_powerup()
            self.power_timer = now

        # Enemy movement
        for enemy in self.enemies[:]:

            rect = enemy["rect"]

            rect.y += self.enemy_speed + level

            if rect.top > HEIGHT:
                self.enemies.remove(enemy)

            elif self.player.colliderect(rect):

                self.collision()
                self.enemies.remove(enemy)

                if self.game_over:
                    break

        # Obstacle movement
        if not self.game_over:
            for obstacle in self.obstacles[:]:

                rect = obstacle["rect"]
                kind = obstacle["type"]

                rect.y += speed

                if kind == "Moving":

                    rect.x += obstacle["direction"] * 2

                    if abs(
                        rect.x - obstacle["origin"]
                    ) >= 12:

                        obstacle["direction"] *= -1

                if rect.top > HEIGHT:

                    self.obstacles.remove(obstacle)

                elif self.player.colliderect(rect):

                    if kind in ["Oil", "Bump"]:

                        self.slow_end = now + 2000

                    elif kind == "Boost":

                        self.boost_end = now + 2000
                        self.bonus += 20

                    else:

                        self.collision()

                    self.obstacles.remove(obstacle)

                    if self.game_over:
                        break

        # Power-up movement
        if not self.game_over:
            for power in self.powerups[:]:

                rect = power["rect"]
                rect.y += speed

                if (
                    rect.top > HEIGHT
                    or now - power["created"] > 7000
                ):

                    self.powerups.remove(power)

                elif self.player.colliderect(rect):

                    self.activate_power(power["type"])
                    self.powerups.remove(power)

        # Coin system from Practice 11
        if not self.game_over:

            self.coin.y += speed

            if self.coin.top > HEIGHT:

                self.coin, self.coin_weight = (
                    self.generate_coin()
                )

            if self.player.colliderect(self.coin):

                self.coins += 1
                self.coin_score += self.coin_weight

                if self.coins % 5 == 0:
                    self.enemy_speed += 1

                self.coin, self.coin_weight = (
                    self.generate_coin()
                )

                self.play_sound()

        # Checkpoints every 500 meters
        new_checkpoint = int(self.distance // 500)

        if new_checkpoint > self.checkpoint:

            self.checkpoint = new_checkpoint
            self.checkpoint_end = now + 2000
            self.bonus += 100

        # Final score
        self.score = (
            self.coin_score * 10
            + int(self.distance)
            + self.bonus
        )

        # Finish
        if self.distance >= FINISH:

            self.distance = FINISH

            if not self.game_over:
                self.finished = True

    def draw_car(self, car, color):

        pygame.draw.rect(
            self.screen, color, car,
            border_radius=8
        )

        pygame.draw.rect(
            self.screen, WHITE,
            (car.x + 7, car.y + 12, 26, 15)
        )

        pygame.draw.rect(
            self.screen, BLACK,
            (car.x + 7, car.y + 45, 26, 12)
        )

        for y in [car.y + 10, car.y + 48]:

            pygame.draw.rect(
                self.screen, BLACK,
                (car.x - 4, y, 6, 15)
            )

            pygame.draw.rect(
                self.screen, BLACK,
                (car.right - 2, y, 6, 15)
            )

    def text(self, text, x, y, color=WHITE):

        image = self.font.render(
            text, True, color
        )

        self.screen.blit(image, (x, y))

    def draw(self):

        self.screen.fill(GREEN)

        pygame.draw.rect(
            self.screen, GRAY,
            (50, 0, 300, HEIGHT)
        )

        # Road borders
        for x in [55, 345]:

            pygame.draw.line(
                self.screen, WHITE,
                (x, 0), (x, HEIGHT), 4
            )

        # Three lanes
        for x in [150, 250]:

            for y in range(-100, HEIGHT, 100):

                pygame.draw.rect(
                    self.screen, WHITE,
                    (x, y + self.road_offset, 5, 50)
                )

        # Draw obstacles
        for obstacle in self.obstacles:

            rect = obstacle["rect"]
            kind = obstacle["type"]

            if kind == "Oil":

                pygame.draw.ellipse(
                    self.screen, BLACK, rect
                )

            elif kind == "Boost":

                pygame.draw.rect(
                    self.screen,
                    (30, 220, 120), rect
                )

                self.text(
                    "BOOST", rect.x + 5, rect.y + 5
                )

            elif kind == "Bump":

                pygame.draw.rect(
                    self.screen,
                    (240, 200, 30), rect
                )

                self.text(
                    "SLOW", rect.x + 8, rect.y + 5,
                    BLACK
                )

            else:

                pygame.draw.rect(
                    self.screen,
                    (240, 120, 30), rect
                )

                for x in range(rect.x, rect.right, 15):

                    pygame.draw.line(
                        self.screen, WHITE,
                        (x, rect.y),
                        (min(x + 10, rect.right),
                         rect.bottom),
                        4
                    )

        # Draw enemies
        for enemy in self.enemies:

            self.draw_car(
                enemy["rect"], enemy["color"]
            )

        # Draw power-ups
        for power in self.powerups:

            rect = power["rect"]
            kind = power["type"]

            pygame.draw.rect(
                self.screen,
                POWER_COLORS[kind],
                rect,
                border_radius=6
            )

            self.text(
                kind[0], rect.x + 9, rect.y + 5
            )

        # Draw coin
        pygame.draw.circle(
            self.screen,
            COIN_COLORS[self.coin_weight],
            self.coin.center,
            12
        )

        coin_text = self.coin_font.render(
            str(self.coin_weight), True, BLACK
        )

        self.screen.blit(
            coin_text,
            coin_text.get_rect(
                center=self.coin.center
            )
        )

        # Draw player
        self.draw_car(
            self.player,
            CAR_COLORS[self.settings["car_color"]]
        )

        if self.active_power == "Shield":

            pygame.draw.ellipse(
                self.screen,
                (80, 180, 255),
                self.player.inflate(20, 20),
                3
            )

        # Information panel
        pygame.draw.rect(
            self.screen,
            (22, 26, 35),
            (0, 0, WIDTH, 105)
        )

        self.text(f"Score: {self.score}", 10, 8)

        self.text(f"Coins: {self.coins}", 290, 8)

        self.text(
            f"Distance: {int(self.distance)} m",
            10, 32
        )

        self.text(
            f"Left: {max(0, FINISH - int(self.distance))} m",
            260, 32
        )

        now = pygame.time.get_ticks()

        power_text = "None"

        if self.active_power == "Nitro":

            remaining = max(
                0, (self.power_end - now) / 1000
            )

            power_text = f"Nitro {remaining:.1f}s"

        elif self.active_power == "Shield":

            power_text = "Shield (until hit)"

        self.text(
            f"Power: {power_text}",
            10, 57
        )

        self.text(
            f"Level: {int(self.distance // 400) + 1}",
            300, 57
        )

        # Progress bar
        pygame.draw.rect(
            self.screen,
            (80, 80, 90),
            (10, 87, 380, 8)
        )

        pygame.draw.rect(
            self.screen,
            (40, 220, 120),
            (10, 87,
             min(380, int(380 * self.distance / FINISH)),
             8)
        )

        # Checkpoint message
        if now < self.checkpoint_end:

            self.text(
                "CHECKPOINT +100",
                125, 130,
                (255, 215, 0)
            )