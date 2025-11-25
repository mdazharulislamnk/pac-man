import pygame
import math
import random
import array

# --- Constants ---
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 700 # Increased height for UI
FPS = 60
BLOCK_SIZE = 20 
SPEED = 2

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)
PINK = (255, 105, 180)
CYAN = (0, 255, 255)
ORANGE = (255, 165, 0)
DARK_BLUE = (0, 0, 139) 
DOOR_COLOR = (255, 182, 193)
TEXT_COLOR = (255, 255, 255)

# Game States
STATE_MENU = 0
STATE_PLAYING = 1
STATE_GAMEOVER = 2
STATE_WIN = 3

# 1 = Wall
# 0 = Dot
# 8 = Power Pellet
# 9 = Ghost House Door
# 3 = Empty (Tunnel/Nothing)
# 2 = Player Spawn
TILE_MAP = [
    "1111111111111111111111111111",
    "1800000000000110000000000081",
    "1011110111110110111110111101",
    "1011110111110110111110111101",
    "1000000000000000000000000001",
    "1011110110111111110110111101",
    "1000000110000110000110000001",
    "1111110111113113111110111111",
    "1111110113333333333110111111",
    "1111110113111991113110111111",
    "3333330333133333313330333333", # Wider Tunnel Area
    "1111110113111111113110111111",
    "1111110113333333333110111111",
    "1111110110111111110110111111",
    "1000000000000110000000000001",
    "1011110111110110111110111101",
    "1000110000000220000000110001",
    "1110110110111111110110110111",
    "1000000110000110000110000001",
    "1811111111110110111111111181",
    "1000000000000110000000000001",
    "1111111111111111111111111111"
]

# Calculate map offset to center it
MAP_WIDTH = len(TILE_MAP[0]) * BLOCK_SIZE
MAP_HEIGHT = len(TILE_MAP) * BLOCK_SIZE
OFFSET_X = (SCREEN_WIDTH - MAP_WIDTH) // 2
OFFSET_Y = (SCREEN_HEIGHT - MAP_HEIGHT) // 2

# --- Sound Generation (Procedural) ---
def generate_sound(frequency=440, duration=0.1, wave_type="square", volume=0.1):
    sample_rate = 44100
    n_samples = int(sample_rate * duration)
    buf = array.array('h', [0] * n_samples)
    amplitude = int(32767 * volume)
    period = sample_rate // frequency if frequency > 0 else 1
    
    for i in range(n_samples):
        if wave_type == "square":
            val = amplitude if (i // (period // 2)) % 2 == 0 else -amplitude
        elif wave_type == "noise":
            val = random.randint(-amplitude, amplitude)
        elif wave_type == "sawtooth":
            val = int(amplitude * ((i % period) / period * 2 - 1))
        else:
            val = 0
        buf[i] = val
        
    return pygame.mixer.Sound(buf)

class Wall(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface([BLOCK_SIZE, BLOCK_SIZE])
        self.image.fill(BLUE)
        pygame.draw.rect(self.image, (0, 0, 150), (4, 4, BLOCK_SIZE-8, BLOCK_SIZE-8))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

class Door(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface([BLOCK_SIZE, BLOCK_SIZE])
        self.image.fill(BLACK)
        pygame.draw.line(self.image, DOOR_COLOR, (0, BLOCK_SIZE//2), (BLOCK_SIZE, BLOCK_SIZE//2), 4)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

class Dot(pygame.sprite.Sprite):
    def __init__(self, x, y, is_power=False):
        super().__init__()
        self.is_power = is_power
        size = 10 if is_power else 4
        self.image = pygame.Surface([size, size])
        self.image.fill(WHITE)
        # Make power pellets circular
        if is_power:
            pygame.draw.circle(self.image, WHITE, (size//2, size//2), size//2)
        
        self.rect = self.image.get_rect()
        self.rect.center = (x + BLOCK_SIZE // 2, y + BLOCK_SIZE // 2)

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y, walls, doors, chomp_sound):
        super().__init__()
        self.start_x = x
        self.start_y = y
        self.rect = pygame.Rect(x, y, BLOCK_SIZE, BLOCK_SIZE)
        self.image = pygame.Surface([BLOCK_SIZE, BLOCK_SIZE], pygame.SRCALPHA)
        
        self.change_x = 0
        self.change_y = 0
        self.walls = walls
        self.doors = doors
        self.direction = "stop"
        self.next_direction = "stop"
        self.frame_count = 0
        self.chomp_sound = chomp_sound
        self.chomp_timer = 0
        self.lives = 3
        self.score = 0
        
    def reset_position(self):
        self.rect.x = self.start_x
        self.rect.y = self.start_y
        self.change_x = 0
        self.change_y = 0
        self.direction = "stop"
        self.next_direction = "stop"

    def update(self):
        # 1. Try to switch to next_direction
        if self.next_direction != "stop":
            if (self.rect.x - OFFSET_X) % BLOCK_SIZE == 0 and (self.rect.y - OFFSET_Y) % BLOCK_SIZE == 0:
                prev_dx, prev_dy = self.change_x, self.change_y
                self.set_velocity(self.next_direction)
                
                self.rect.x += self.change_x
                self.rect.y += self.change_y
                
                if pygame.sprite.spritecollideany(self, self.walls) or pygame.sprite.spritecollideany(self, self.doors):
                    self.rect.x -= self.change_x
                    self.rect.y -= self.change_y
                    self.change_x, self.change_y = prev_dx, prev_dy
                else:
                    self.rect.x -= self.change_x
                    self.rect.y -= self.change_y
                    self.direction = self.next_direction
                    self.next_direction = "stop"

        # 2. Move
        self.rect.x += self.change_x
        self.check_collision_x()
        self.rect.y += self.change_y
        self.check_collision_y()

        # 3. Screen Wrap
        if self.rect.right <= 0:
            self.rect.left = SCREEN_WIDTH
        elif self.rect.left >= SCREEN_WIDTH:
            self.rect.right = 0

        # 4. Sound
        if self.change_x != 0 or self.change_y != 0:
            self.chomp_timer += 1
            if self.chomp_timer > 15:
                self.chomp_sound.play()
                self.chomp_timer = 0

        self.draw_pacman()

    def check_collision_x(self):
        hits = pygame.sprite.spritecollide(self, self.walls, False)
        hits.extend(pygame.sprite.spritecollide(self, self.doors, False))
        for block in hits:
            if self.change_x > 0:
                self.rect.right = block.rect.left
            elif self.change_x < 0:
                self.rect.left = block.rect.right

    def check_collision_y(self):
        hits = pygame.sprite.spritecollide(self, self.walls, False)
        hits.extend(pygame.sprite.spritecollide(self, self.doors, False))
        for block in hits:
            if self.change_y > 0:
                self.rect.bottom = block.rect.top
            elif self.change_y < 0:
                self.rect.top = block.rect.bottom

    def set_velocity(self, direction):
        if direction == "left":   self.change_x, self.change_y = -SPEED, 0
        elif direction == "right": self.change_x, self.change_y = SPEED, 0
        elif direction == "up":    self.change_x, self.change_y = 0, -SPEED
        elif direction == "down":  self.change_x, self.change_y = 0, SPEED

    def draw_pacman(self):
        self.image.fill((0,0,0,0))
        center = (BLOCK_SIZE // 2, BLOCK_SIZE // 2)
        radius = BLOCK_SIZE // 2 - 2
        
        self.frame_count += 1
        mouth_angle = 45 if (self.frame_count % 10 < 5) else 0

        pygame.draw.circle(self.image, YELLOW, center, radius)
        
        if mouth_angle > 0:
            points = [center]
            w, h = BLOCK_SIZE, BLOCK_SIZE
            if self.direction == "right" or self.direction == "stop":
                points.extend([(w, 0), (w, h)])
            elif self.direction == "left":
                points.extend([(0, 0), (0, h)])
            elif self.direction == "up":
                points.extend([(0, 0), (w, 0)])
            elif self.direction == "down":
                points.extend([(0, h), (w, h)])
            pygame.draw.polygon(self.image, (0,0,0,0), points)

    def queue_direction(self, direction):
        self.next_direction = direction
        if self.change_x == 0 and self.change_y == 0:
            prev_dx, prev_dy = self.change_x, self.change_y
            self.set_velocity(direction)
            self.rect.x += self.change_x
            self.rect.y += self.change_y
            if pygame.sprite.spritecollideany(self, self.walls) or pygame.sprite.spritecollideany(self, self.doors):
                 self.rect.x -= self.change_x
                 self.rect.y -= self.change_y
                 self.change_x, self.change_y = 0, 0
            else:
                 self.rect.x -= self.change_x
                 self.rect.y -= self.change_y
                 self.direction = direction
                 self.next_direction = "stop"

class Ghost(pygame.sprite.Sprite):
    def __init__(self, x, y, color, walls):
        super().__init__()
        self.start_x = x
        self.start_y = y
        self.rect = pygame.Rect(x, y, BLOCK_SIZE, BLOCK_SIZE)
        self.image = pygame.Surface([BLOCK_SIZE, BLOCK_SIZE], pygame.SRCALPHA)
        self.base_color = color
        self.walls = walls 
        self.direction = random.choice(["left", "right"])
        self.change_x = 0
        self.change_y = 0
        self.speed = SPEED
        self.frightened = False
        self.frightened_timer = 0
        self.draw_ghost()
    
    def reset_position(self):
        self.rect.x = self.start_x
        self.rect.y = self.start_y
        self.direction = "up"
        self.frightened = False
        self.draw_ghost()

    def draw_ghost(self):
        self.image.fill((0,0,0,0))
        color = DARK_BLUE if self.frightened else self.base_color
        
        center = (BLOCK_SIZE//2, BLOCK_SIZE//2 - 2)
        pygame.draw.circle(self.image, color, center, BLOCK_SIZE//2 - 2)
        pygame.draw.rect(self.image, color, (2, BLOCK_SIZE//2 - 2, BLOCK_SIZE-4, BLOCK_SIZE//2))
        
        if not self.frightened:
            pygame.draw.circle(self.image, WHITE, (BLOCK_SIZE//3, BLOCK_SIZE//3), 3)
            pygame.draw.circle(self.image, WHITE, (BLOCK_SIZE - BLOCK_SIZE//3, BLOCK_SIZE//3), 3)
            pygame.draw.circle(self.image, BLUE, (BLOCK_SIZE//3 + 1, BLOCK_SIZE//3), 1)
            pygame.draw.circle(self.image, BLUE, (BLOCK_SIZE - BLOCK_SIZE//3 - 1, BLOCK_SIZE//3), 1)
        else:
            pygame.draw.circle(self.image, (255, 200, 200), (BLOCK_SIZE//3, BLOCK_SIZE//3), 2)
            pygame.draw.circle(self.image, (255, 200, 200), (BLOCK_SIZE - BLOCK_SIZE//3, BLOCK_SIZE//3), 2)

    def update(self):
        if self.frightened:
            self.frightened_timer -= 1
            if self.frightened_timer <= 0:
                self.frightened = False
            self.draw_ghost()
        else:
            self.draw_ghost()

        self.move()
        
        if self.rect.right <= 0:
            self.rect.left = SCREEN_WIDTH
        elif self.rect.left >= SCREEN_WIDTH:
            self.rect.right = 0

    def move(self):
        current_speed = 1 if self.frightened else self.speed
        
        if self.direction == "left":   self.change_x, self.change_y = -current_speed, 0
        elif self.direction == "right": self.change_x, self.change_y = current_speed, 0
        elif self.direction == "up":    self.change_x, self.change_y = 0, -current_speed
        elif self.direction == "down":  self.change_x, self.change_y = 0, current_speed

        self.rect.x += self.change_x
        if pygame.sprite.spritecollideany(self, self.walls):
            self.rect.x -= self.change_x
            self.change_direction()
            
        self.rect.y += self.change_y
        if pygame.sprite.spritecollideany(self, self.walls):
            self.rect.y -= self.change_y
            self.change_direction()

        if (self.rect.x - OFFSET_X) % BLOCK_SIZE == 0 and (self.rect.y - OFFSET_Y) % BLOCK_SIZE == 0:
            if random.random() < 0.3:
                self.change_direction()

    def change_direction(self):
        options = ["left", "right", "up", "down"]
        random.shuffle(options)
        self.direction = options[0]

    def make_frightened(self):
        self.frightened = True
        self.frightened_timer = 600 
    
    def respawn(self):
        self.reset_position()

def draw_text_centered(screen, text, font, y_offset=0, color=WHITE):
    surface = font.render(text, True, color)
    x = SCREEN_WIDTH // 2 - surface.get_width() // 2
    y = SCREEN_HEIGHT // 2 - surface.get_height() // 2 + y_offset
    screen.blit(surface, (x, y))

def reset_game(player, ghost_list, dot_list, TILE_MAP, all_sprites, wall_list, door_list):
    """Resets the entire game state (dots, score, lives)."""
    player.score = 0
    player.lives = 3
    player.reset_position()
    
    # Re-create dots
    for dot in dot_list:
        dot.kill()
    
    for r, row in enumerate(TILE_MAP):
        for c, char in enumerate(row):
            x = c * BLOCK_SIZE + OFFSET_X
            y = r * BLOCK_SIZE + OFFSET_Y
            if char == "0":
                dot = Dot(x, y, False)
                dot_list.add(dot)
                all_sprites.add(dot)
            elif char == "8":
                dot = Dot(x, y, True)
                dot_list.add(dot)
                all_sprites.add(dot)

    for ghost in ghost_list:
        ghost.respawn()

def main():
    pygame.mixer.pre_init(44100, -16, 1, 512)
    pygame.init()
    
    screen = pygame.display.set_mode([SCREEN_WIDTH, SCREEN_HEIGHT])
    pygame.display.set_caption("Pac-Man By Azhar")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont('Arial', 24)
    big_font = pygame.font.SysFont('Arial', 48, bold=True)

    # Sounds
    try:
        chomp_sound = generate_sound(frequency=300, duration=0.05, wave_type="square", volume=0.05)
        death_sound = generate_sound(frequency=100, duration=0.5, wave_type="sawtooth", volume=0.1)
        eat_ghost_sound = generate_sound(frequency=800, duration=0.1, wave_type="square", volume=0.1)
        win_sound = generate_sound(frequency=600, duration=0.5, wave_type="square", volume=0.1)
    except:
        class DummySound:
            def play(self): pass
        chomp_sound = death_sound = eat_ghost_sound = win_sound = DummySound()

    # --- Sprite Groups ---
    all_sprites = pygame.sprite.Group()
    wall_list = pygame.sprite.Group()
    door_list = pygame.sprite.Group()
    dot_list = pygame.sprite.Group()
    ghost_list = pygame.sprite.Group()

    # --- Setup Map ---
    spawn_x, spawn_y = 0, 0
    
    for r, row in enumerate(TILE_MAP):
        for c, char in enumerate(row):
            x = c * BLOCK_SIZE + OFFSET_X
            y = r * BLOCK_SIZE + OFFSET_Y
            
            if char == "1":
                wall = Wall(x, y)
                wall_list.add(wall)
                all_sprites.add(wall)
            elif char == "0":
                dot = Dot(x, y, False)
                dot_list.add(dot)
                all_sprites.add(dot)
            elif char == "8":
                dot = Dot(x, y, True)
                dot_list.add(dot)
                all_sprites.add(dot)
            elif char == "9":
                door = Door(x, y)
                door_list.add(door)
                all_sprites.add(door)
            elif char == "2":
                spawn_x, spawn_y = x, y
    
    if spawn_x == 0: 
        spawn_x = 13 * BLOCK_SIZE + OFFSET_X
        spawn_y = 16 * BLOCK_SIZE + OFFSET_Y

    player = Player(spawn_x, spawn_y, wall_list, door_list, chomp_sound)
    all_sprites.add(player)

    ghost_colors = [RED, PINK, CYAN, ORANGE]
    start_positions = [(13, 9), (14, 9), (13, 10), (14, 10)] 
    
    for i in range(4):
        gx = start_positions[i][0] * BLOCK_SIZE + OFFSET_X
        gy = start_positions[i][1] * BLOCK_SIZE + OFFSET_Y
        ghost = Ghost(gx, gy, ghost_colors[i], wall_list)
        ghost_list.add(ghost)
        all_sprites.add(ghost)

    # --- Main Loop ---
    running = True
    game_state = STATE_MENU

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if game_state == STATE_MENU:
                    if event.key == pygame.K_SPACE:
                        game_state = STATE_PLAYING
                elif game_state == STATE_PLAYING:
                    if event.key == pygame.K_LEFT:   player.queue_direction("left")
                    elif event.key == pygame.K_RIGHT: player.queue_direction("right")
                    elif event.key == pygame.K_UP:    player.queue_direction("up")
                    elif event.key == pygame.K_DOWN:  player.queue_direction("down")
                elif game_state == STATE_GAMEOVER or game_state == STATE_WIN:
                    if event.key == pygame.K_r:
                        reset_game(player, ghost_list, dot_list, TILE_MAP, all_sprites, wall_list, door_list)
                        game_state = STATE_PLAYING
                    elif event.key == pygame.K_q:
                        running = False

        screen.fill(BLACK)

        if game_state == STATE_MENU:
            draw_text_centered(screen, "PAC-MAN BY AZHAR", big_font, -50, YELLOW)
            draw_text_centered(screen, "Press SPACE to Start", font, 50)
            
            # Simple demo animation
            demo_x = (pygame.time.get_ticks() // 5) % (SCREEN_WIDTH + 100) - 50
            pygame.draw.circle(screen, YELLOW, (demo_x, SCREEN_HEIGHT//2 + 100), 15)
            # Draw demo mouth
            if (pygame.time.get_ticks() // 200) % 2 == 0:
                 pygame.draw.polygon(screen, BLACK, [(demo_x, SCREEN_HEIGHT//2 + 100), (demo_x+20, SCREEN_HEIGHT//2+90), (demo_x+20, SCREEN_HEIGHT//2+110)])

        elif game_state == STATE_PLAYING:
            player.update()
            ghost_list.update()
            
            # Eat Dots
            dots_hit = pygame.sprite.spritecollide(player, dot_list, True)
            for dot in dots_hit:
                if dot.is_power:
                    player.score += 50
                    for ghost in ghost_list:
                        ghost.make_frightened()
                else:
                    player.score += 10
            
            if len(dot_list) == 0:
                game_state = STATE_WIN
                win_sound.play()

            # Ghost Collision
            ghost_hits = pygame.sprite.spritecollide(player, ghost_list, False)
            for ghost in ghost_hits:
                if ghost.frightened:
                    eat_ghost_sound.play()
                    player.score += 200
                    ghost.respawn()
                else:
                    death_sound.play()
                    player.lives -= 1
                    if player.lives > 0:
                        # Soft reset
                        player.reset_position()
                        for g in ghost_list:
                            g.reset_position()
                        pygame.time.delay(1000) # Pause briefly
                    else:
                        game_state = STATE_GAMEOVER

            # Draw Everything
            all_sprites.draw(screen)
            
            # UI
            score_text = font.render(f"Score: {player.score}", True, WHITE)
            screen.blit(score_text, (10, SCREEN_HEIGHT - 40))
            
            # Lives UI
            lives_text = font.render("Lives:", True, WHITE)
            screen.blit(lives_text, (SCREEN_WIDTH - 150, SCREEN_HEIGHT - 40))
            for i in range(player.lives):
                pygame.draw.circle(screen, YELLOW, (SCREEN_WIDTH - 80 + (i*25), SCREEN_HEIGHT - 28), 10)

        elif game_state == STATE_GAMEOVER:
            draw_text_centered(screen, "GAME OVER", big_font, -50, RED)
            draw_text_centered(screen, f"Final Score: {player.score}", font, 10)
            draw_text_centered(screen, "Press R to Retry or Q to Quit", font, 60)

        elif game_state == STATE_WIN:
            draw_text_centered(screen, "YOU WIN!", big_font, -50, YELLOW)
            draw_text_centered(screen, f"Final Score: {player.score}", font, 10)
            draw_text_centered(screen, "Press R to Play Again or Q to Quit", font, 60)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()