import pygame
import random

CELL = 20
COLS = 35
ROWS = 25

WIDTH = COLS * CELL
HEIGHT = ROWS * CELL + 100

FOOD_TYPES = [
    (1, (80, 220, 100), 10000),
    (3, (255, 190, 50), 7000),
    (5, (190, 100, 255), 5000)
]

POWER_COLORS = {
    "Speed Boost": (255, 140, 0),
    "Slow Motion": (80, 180, 255),
    "Shield": (240, 240, 255)
}


class SnakeGame:

    def __init__(self, settings, best):
        self.settings = settings
        self.best = best

        self.snake = [(10, 12), (9, 12), (8, 12)]
        self.direction = (1, 0)
        self.next_direction = self.direction

        self.score = 0
        self.level = 1
        self.eaten = 0
        self.game_over = False

        self.obstacles = set()
        self.food = None
        self.poison = None
        self.power = None

        self.effect = None
        self.effect_end = 0
        self.shield = False

        self.last_move = pygame.time.get_ticks()
        self.next_power = self.last_move + 5000
        self.next_poison = self.last_move + 3000

        self.spawn_food()

    def free_cell(self):
        occupied = set(self.snake) | self.obstacles

        if self.food:
            occupied.add(self.food["pos"])

        if self.poison:
            occupied.add(self.poison)

        if self.power:
            occupied.add(self.power["pos"])

        cells = [
            (x, y)
            for x in range(COLS)
            for y in range(ROWS)
            if (x, y) not in occupied
        ]

        return random.choice(cells) if cells else None

    def spawn_food(self):
        self.food = None
        pos = self.free_cell()

        if pos is None:
            self.game_over = True
            return

        points, color, duration = random.choice(FOOD_TYPES)

        self.food = {
            "pos": pos,
            "points": points,
            "color": color,
            "expires": pygame.time.get_ticks() + duration
        }

    def spawn_power(self):
        pos = self.free_cell()

        if pos is not None:
            self.power = {
                "pos": pos,
                "type": random.choice(list(POWER_COLORS)),
                "expires": pygame.time.get_ticks() + 8000
            }

    def spawn_obstacles(self):
        self.obstacles.clear()

        # Separate obstacles with free space around them
        candidates = [
            (x, y)
            for x in range(2, COLS - 2, 3)
            for y in range(2, ROWS - 2, 3)
        ]

        random.shuffle(candidates)

        for x, y in candidates:
            if len(self.obstacles) >= self.level * 2:
                break

            # Keep obstacles away from the snake
            if any(
                abs(x - sx) + abs(y - sy) <= 3
                for sx, sy in self.snake
            ):
                continue

            if self.food and (x, y) == self.food["pos"]:
                continue

            if (x, y) == self.poison:
                continue

            if self.power and (x, y) == self.power["pos"]:
                continue

            self.obstacles.add((x, y))

    def handle_key(self, key):
        directions = {
            pygame.K_UP: (0, -1),
            pygame.K_DOWN: (0, 1),
            pygame.K_LEFT: (-1, 0),
            pygame.K_RIGHT: (1, 0)
        }

        if key in directions:
            new = directions[key]

            if new != (-self.direction[0], -self.direction[1]):
                self.next_direction = new

    def get_speed(self):
        speed = 7 + (self.level - 1) * 2

        if self.effect == "Speed Boost":
            speed += 5

        elif self.effect == "Slow Motion":
            speed = max(3, speed - 4)

        return speed

    def update(self):
        if self.game_over:
            return None

        now = pygame.time.get_ticks()

        # Food timer
        if self.food and now >= self.food["expires"]:
            self.spawn_food()

        if self.game_over:
            return None

        # Poison spawn
        if self.poison is None and now >= self.next_poison:
            self.poison = self.free_cell()

        # Power-up timer
        if self.power and now >= self.power["expires"]:
            self.power = None
            self.next_power = now + 4000

        if self.power is None and now >= self.next_power:
            self.spawn_power()

        # Effect timer
        if self.effect and now >= self.effect_end:
            self.effect = None

        # Control movement speed
        if now - self.last_move < 1000 / self.get_speed():
            return None

        self.last_move = now
        self.direction = self.next_direction

        x, y = self.snake[0]
        dx, dy = self.direction
        head = (x + dx, y + dy)

        growing = self.food and head == self.food["pos"]
        body = self.snake if growing else self.snake[:-1]

        wall_hit = not (
            0 <= head[0] < COLS and
            0 <= head[1] < ROWS
        )

        self_hit = head in body
        obstacle_hit = head in self.obstacles

        # Collision
        if wall_hit or self_hit or obstacle_hit:

            if self.shield:
                self.shield = False

                if wall_hit:
                    head = (
                        head[0] % COLS,
                        head[1] % ROWS
                    )

                if head in self.obstacles:
                    self.obstacles.remove(head)

                if head in self.snake:
                    index = self.snake.index(head)
                    self.snake = self.snake[:index]

                if not self.snake:
                    self.snake = [(x, y)]

            else:
                self.game_over = True
                return "game_over"

        self.snake.insert(0, head)

        # Normal food
        if self.food and head == self.food["pos"]:
            self.score += self.food["points"]
            self.eaten += 1

            self.spawn_food()

            if self.eaten % 5 == 0:
                self.level += 1

                if self.level >= 3:
                    self.spawn_obstacles()

            return "eat"

        # Normal movement
        self.snake.pop()

        # Poison food
        if head == self.poison:
            self.snake = self.snake[:-2]
            self.poison = None
            self.next_poison = now + 5000

            if len(self.snake) <= 1:
                self.game_over = True
                return "game_over"

            return "poison"

        # Collect power-up
        if self.power and head == self.power["pos"]:
            kind = self.power["type"]

            if kind == "Shield":
                self.shield = True
            else:
                self.effect = kind
                self.effect_end = now + 5000

            self.power = None
            self.next_power = now + 5000

            return "power"

        return None

    def draw(self, screen, font):
        screen.fill((17, 29, 25))

        # Game information
        lines = [
            f"Score: {self.score}     Level: {self.level}",
            f"Personal Best: {max(self.best, self.score)}"
        ]

        effect_text = self.effect or "None"

        if self.effect:
            seconds = max(
                0,
                (self.effect_end - pygame.time.get_ticks() + 999) // 1000
            )
            effect_text += f" ({seconds}s)"

        if self.shield:
            effect_text += " | Shield ON"

        lines.append(f"Power: {effect_text}")

        for i, line in enumerate(lines):
            text = font.render(line, True, (240, 240, 240))
            screen.blit(text, (15, 8 + i * 28))

        # Game field
        pygame.draw.rect(
            screen, (25, 42, 34),
            (0, 100, WIDTH, ROWS * CELL)
        )

        if self.settings["grid"]:
            for x in range(COLS):
                for y in range(ROWS):
                    pygame.draw.rect(
                        screen,
                        (39, 58, 48),
                        (x * CELL, y * CELL + 100, CELL, CELL),
                        1
                    )

        # Obstacles
        for x, y in self.obstacles:
            pygame.draw.rect(
                screen, (120, 130, 125),
                (x * CELL + 1, y * CELL + 101, 18, 18),
                border_radius=3
            )

        # Food
        if self.food:
            x, y = self.food["pos"]

            pygame.draw.circle(
                screen,
                self.food["color"],
                (x * CELL + 10, y * CELL + 110),
                8
            )

        # Poison
        if self.poison:
            x, y = self.poison

            pygame.draw.circle(
                screen, (150, 20, 40),
                (x * CELL + 10, y * CELL + 110),
                9
            )

        # Power-up
        if self.power:
            x, y = self.power["pos"]

            pygame.draw.rect(
                screen,
                POWER_COLORS[self.power["type"]],
                (x * CELL + 2, y * CELL + 102, 16, 16),
                border_radius=4
            )

        # Snake
        for i, (x, y) in enumerate(self.snake):
            color = self.settings["snake_color"]

            pygame.draw.rect(
                screen, color,
                (x * CELL + 1, y * CELL + 101, 18, 18),
                border_radius=5
            )

            if i == 0:
                pygame.draw.rect(
                    screen, (230, 255, 230),
                    (x * CELL + 1, y * CELL + 101, 18, 18),
                    2, border_radius=5
                )