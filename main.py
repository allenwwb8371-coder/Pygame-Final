import math
import random

import pygame

# ======================================================
# COP SURVIVOR
# ======================================================

pygame.init()

# ======================================================
# WINDOW
# ======================================================

WIDTH = 1280
HEIGHT = 720

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cop Survivor")

clock = pygame.time.Clock()

# ======================================================
# COLORS
# ======================================================

WHITE = (255, 255, 255)
BLACK = (10, 10, 15)
RED = (255, 70, 70)
GREEN = (50, 255, 100)
BLUE = (50, 140, 255)
YELLOW = (255, 230, 0)
CYAN = (0, 255, 255)

# ======================================================
# LOAD IMAGES
# ======================================================

player_img_original = pygame.image.load("hunter.webp").convert_alpha()
enemy_img_original = pygame.image.load("images.jpeg").convert_alpha()
enemy_img_type2 = pygame.image.load("giraffe.jpeg").convert_alpha()
enemy_img_type3 = pygame.image.load("a1.jpg").convert_alpha()
background_img = pygame.image.load("background.jpg").convert()
background_img = pygame.transform.scale(background_img, (WIDTH, HEIGHT))
player_img_original = pygame.transform.scale(player_img_original, (90, 90))

# ======================================================
# FONTS
# ======================================================

font_big = pygame.font.SysFont("consolas", 72)
font = pygame.font.SysFont("consolas", 34)
font_small = pygame.font.SysFont("consolas", 22)

# ======================================================
# STARFIELD BACKGROUND
# ======================================================

stars = []

for _ in range(250):
    stars.append(
        [
            random.randint(0, WIDTH),
            random.randint(0, HEIGHT),
            random.randint(1, 3),
            random.randint(1, 3),
        ]
    )

# ======================================================
# PARTICLES
# ======================================================

particles = []


class Particle:
    def __init__(self, x, y, color):

        self.x = x
        self.y = y

        self.color = color

        self.radius = random.randint(2, 6)

        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(1, 8)

        self.dx = math.cos(angle) * speed
        self.dy = math.sin(angle) * speed

        self.life = random.randint(20, 50)

    def update(self):

        self.x += self.dx
        self.y += self.dy

        self.radius *= 0.95

        self.life -= 1

    def draw(self):

        if self.life > 0:
            pygame.draw.circle(
                screen, self.color, (int(self.x), int(self.y)), max(1, int(self.radius))
            )


# ======================================================
# BULLETS
# ======================================================

bullets = []


class Bullet:
    def __init__(self, x, y, angle):

        self.x = x
        self.y = y

        speed = 18

        self.dx = math.cos(angle) * speed
        self.dy = math.sin(angle) * speed

        self.radius = 5

    def update(self):

        self.x += self.dx
        self.y += self.dy

    def draw(self):

        pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), self.radius)


# ======================================================
# PLAYER
# ======================================================


class Player:
    def __init__(self):

        self.x = WIDTH // 2
        self.y = HEIGHT // 2

        self.radius = 40

        self.speed = 6

        self.health = 100
        self.max_health = 100

        self.angle = 0

        self.shoot_cooldown = 0

    def update(self):

        keys = pygame.key.get_pressed()

        dx = 0
        dy = 0

        if keys[pygame.K_w]:
            dy -= self.speed

        if keys[pygame.K_s]:
            dy += self.speed

        if keys[pygame.K_a]:
            dx -= self.speed

        if keys[pygame.K_d]:
            dx += self.speed

        self.x += dx
        self.y += dy

        self.x = max(0, min(WIDTH, self.x))
        self.y = max(0, min(HEIGHT, self.y))

        mx, my = pygame.mouse.get_pos()

        self.angle = math.atan2(my - self.y, mx - self.x)

        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

    def shoot(self):

        if self.shoot_cooldown == 0:
            bullets.append(Bullet(self.x, self.y, self.angle))

            self.shoot_cooldown = 8

            for _ in range(12):
                particles.append(Particle(self.x, self.y, CYAN))

    def draw(self):

        rotated = pygame.transform.rotate(
            player_img_original, -math.degrees(self.angle)
        )

        rect = rotated.get_rect(center=(self.x, self.y))

        # glow ring
        pygame.draw.circle(screen, CYAN, (int(self.x), int(self.y)), 55, 2)

        screen.blit(rotated, rect)


# ======================================================
# ENEMIES
# ======================================================

enemies = []


class Enemy:
    def __init__(self):

        side = random.choice(["top", "bottom", "left", "right"])

        if side == "top":
            self.x = random.randint(0, WIDTH)
            self.y = -100

        elif side == "bottom":
            self.x = random.randint(0, WIDTH)
            self.y = HEIGHT + 100

        elif side == "left":
            self.x = -100
            self.y = random.randint(0, HEIGHT)

        else:
            self.x = WIDTH + 100
            self.y = random.randint(0, HEIGHT)

        self.type = random.choice([1, 2, 3])

        # ALL ENEMIES SAME SIZE
        self.radius = 45

        if self.type == 1:
            self.speed = random.uniform(1.5, 3.5)
            self.health = 90

            image_source = enemy_img_original

        elif self.type == 2:
            self.speed = random.uniform(3.5, 5.5)
            self.health = 60

            image_source = enemy_img_type2

        else:
            self.speed = random.uniform(0.8, 2.0)
            self.health = 180

            image_source = enemy_img_type3

        self.image = pygame.transform.scale(image_source, (90, 90))

    def update(self, player):

        angle = math.atan2(player.y - self.y, player.x - self.x)

        self.x += math.cos(angle) * self.speed
        self.y += math.sin(angle) * self.speed

    def draw(self):

        rect = self.image.get_rect(center=(self.x, self.y))

        screen.blit(self.image, rect)

        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.radius, 2)


# ======================================================
# KILL QUOTES
# ======================================================

KILL_QUOTES = {
    1: ["DIE", "GET REKT", "LOL", "EZ"],
    2: ["BOOM", "DESTROYED", "OUCH", "SKILL ISSUE"],
    3: ["OBLITERATED", "NO CHANCE", "GONE", "UNINSTALLED"],
}

current_quote = ""
quote_timer = 0

# ======================================================
# GAME STATE
# ======================================================

player = Player()

score = 0
wave = 1

spawn_timer = 0

running = True

# ======================================================
# MAIN LOOP
# ======================================================

while running:
    clock.tick(60)

    # ==================================================
    # EVENTS
    # ==================================================

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                player.shoot()

    # ==================================================
    # UPDATE
    # ==================================================

    if player.health > 0:
        player.update()

        # enemy spawning
        spawn_timer += 1

        if spawn_timer > max(10, 55 - wave * 2):
            enemies.append(Enemy())

            spawn_timer = 0

        # bullets
        for bullet in bullets[:]:
            bullet.update()

            if bullet.x < 0 or bullet.x > WIDTH or bullet.y < 0 or bullet.y > HEIGHT:
                bullets.remove(bullet)

        # enemies
        for enemy in enemies[:]:
            enemy.update(player)

            # collision with player
            dist = math.hypot(player.x - enemy.x, player.y - enemy.y)

            if dist < player.radius + enemy.radius:
                player.health -= 1

            # bullet collision
            for bullet in bullets[:]:
                dist = math.hypot(bullet.x - enemy.x, bullet.y - enemy.y)

                if dist < bullet.radius + enemy.radius:
                    enemy.health -= 200

                    if bullet in bullets:
                        bullets.remove(bullet)

                    for _ in range(15):
                        particles.append(Particle(enemy.x, enemy.y, RED))

                    # enemy dead
                    if enemy.health <= 0:
                        score += 100
                        current_quote = random.choice(KILL_QUOTES[enemy.type])

                        quote_timer = 120

                        for _ in range(40):
                            particles.append(Particle(enemy.x, enemy.y, WHITE))

                        enemies.remove(enemy)

                        if score % 100 == 0:
                            wave += 1

                        break

    # particles
    for particle in particles[:]:
        particle.update()

        if particle.life <= 0:
            particles.remove(particle)

    # ==================================================
    # DRAW
    # ==================================================

    # DRAW

    screen.blit(background_img, (0, 0))

    # stars
    for star in stars:
        pygame.draw.circle(screen, WHITE, (star[0], star[1]), star[2])

        star[1] += star[3]

        if star[1] > HEIGHT:
            star[0] = random.randint(0, WIDTH)
            star[1] = 0

    # particles
    for particle in particles:
        particle.draw()

    # bullets
    for bullet in bullets:
        bullet.draw()

    # enemies
    for enemy in enemies:
        enemy.draw()

    # player
    player.draw()

    # ==================================================
    # UI
    # ==================================================

    score_text = font.render(f"SCORE: {score}", True, WHITE)

    wave_text = font.render(f"WAVE: {wave}", True, WHITE)

    screen.blit(score_text, (20, 20))
    screen.blit(wave_text, (20, 60))

    # health bar background
    pygame.draw.rect(screen, RED, (20, 110, 320, 30))

    # health bar
    pygame.draw.rect(
        screen, GREEN, (20, 110, 320 * (player.health / player.max_health), 30)
    )

    hp_text = font_small.render(f"HP: {player.health}", True, BLACK)

    screen.blit(hp_text, (30, 116))

    # ==================================================
    # KILL QUOTE DISPLAY
    # ==================================================

    if quote_timer > 0:
        quote_timer -= 1

        glow = font.render(current_quote, True, WHITE)

        quote = font.render(current_quote, True, RED)

        screen.blit(glow, (WIDTH // 2 - glow.get_width() // 2 + 2, HEIGHT - 100 + 2))

        screen.blit(quote, (WIDTH // 2 - quote.get_width() // 2, HEIGHT - 100))

    # ==================================================
    # GAME OVER
    # ==================================================

    if player.health <= 0:
        game_over = font_big.render("GAME OVER", True, RED)

        retry = font.render("Close the window to quit", True, WHITE)

        screen.blit(
            game_over, (WIDTH // 2 - game_over.get_width() // 2, HEIGHT // 2 - 70)
        )

        screen.blit(retry, (WIDTH // 2 - retry.get_width() // 2, HEIGHT // 2 + 20))

    pygame.display.flip()

pygame.quit()
