import pygame
import sys
import random
import math
import time

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Constants
WIDTH, HEIGHT = 800, 600
PADDLE_WIDTH, PADDLE_HEIGHT = 15, 100
BALL_SIZE = 15
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
FPS = 60
WINNING_SCORE = 5

# Create the screen
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pong")
clock = pygame.time.Clock()

# Sound generation functions
def generate_beep(frequency=440, duration=0.1, volume=0.5):
    """Generate a beep sound programmatically"""
    sample_rate = 44100
    samples = int(sample_rate * duration)
    sound_data = bytearray()
    
    for i in range(samples):
        # Simple sine wave
        value = int(32767 * volume * math.sin(2 * math.pi * frequency * i / sample_rate))
        # Convert to 16-bit little-endian
        sound_data.extend([value & 0xFF, (value >> 8) & 0xFF])
    
    return pygame.mixer.Sound(buffer=bytes(sound_data))

# Create sounds
paddle_sound = generate_beep(880, 0.1, 0.3)    # High beep
wall_sound = generate_beep(660, 0.15, 0.2)     # Medium beep  
score_sound = generate_beep(440, 0.2, 0.4)     # Low beep
win_sound = generate_beep(220, 0.5, 0.5)       # Long low beep
countdown_sound = generate_beep(523, 0.1, 0.3) # Countdown beep

# Background music (simple looping beep)
def play_background_music():
    """Play simple background beeps"""
    try:
        # Create a simple melody
        music_timer = pygame.USEREVENT + 1
        pygame.time.set_timer(music_timer, 500)  # Beep every 500ms
        return music_timer
    except:
        return None

def stop_background_music(music_timer):
    """Stop the background music"""
    if music_timer:
        pygame.time.set_timer(music_timer, 0)

# Paddle class
class Paddle:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, PADDLE_WIDTH, PADDLE_HEIGHT)
        self.speed = 7
        self.score = 0
    
    def move(self, up=True):
        if up:
            self.rect.y -= self.speed
        else:
            self.rect.y += self.speed
        
        # Keep paddle on screen
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > HEIGHT:
            self.rect.bottom = HEIGHT
    
    def draw(self):
        # Draw paddle in RED
        pygame.draw.rect(screen, RED, self.rect)
    
    def reset(self):
        self.rect.y = HEIGHT // 2 - PADDLE_HEIGHT // 2
        self.score = 0

# Ball class
class Ball:
    def __init__(self):
        self.reset()
        self.waiting = False
        self.wait_start_time = 0
    
    def reset(self):
        self.rect = pygame.Rect(WIDTH // 2 - BALL_SIZE // 2, HEIGHT // 2 - BALL_SIZE // 2, BALL_SIZE, BALL_SIZE)
        self.dx = 0  # Start with ball stopped
        self.dy = 0
        self.last_hit = None
        self.waiting = True
        self.wait_start_time = time.time()
    
    def start_ball(self):
        """Start the ball movement after delay"""
        # Choose random direction but ensure it's not too slow
        self.dx = random.choice([-5, 5])
        self.dy = random.choice([-4, -3, 3, 4])  # Ensure some vertical movement
        self.waiting = False
    
    def move(self, left_paddle, right_paddle):
        # If ball is waiting after reset, don't move it
        if self.waiting:
            # Check if 1 second has passed
            if time.time() - self.wait_start_time >= 1.0:
                self.start_ball()
            return
        
        # Move the ball
        self.rect.x += self.dx
        self.rect.y += self.dy
        
        # Ball collision with top and bottom
        if self.rect.top <= 0 or self.rect.bottom >= HEIGHT:
            wall_sound.play()
            self.dy *= -1
        
        # Ball collision with paddles
        if self.rect.colliderect(left_paddle.rect):
            self.dx = abs(self.dx)  # Ensure ball goes right
            paddle_sound.play()
            self.last_hit = "left"
            # Add some randomness
            self.dy += random.uniform(-1.0, 1.0)
            
            # Limit maximum speed
            if abs(self.dy) > 8:
                self.dy = 8 if self.dy > 0 else -8
            if abs(self.dx) < 6:  # Ensure minimum speed
                self.dx = 6 if self.dx > 0 else -6
                
        elif self.rect.colliderect(right_paddle.rect):
            self.dx = -abs(self.dx)  # Ensure ball goes left
            paddle_sound.play()
            self.last_hit = "right"
            # Add some randomness
            self.dy += random.uniform(-1.0, 1.0)
            
            # Limit maximum speed
            if abs(self.dy) > 8:
                self.dy = 8 if self.dy > 0 else -8
            if abs(self.dx) < 6:  # Ensure minimum speed
                self.dx = 6 if self.dx > 0 else -6
        
        # Ball goes out of bounds
        if self.rect.left <= 0:
            score_sound.play()
            right_paddle.score += 1
            self.reset()
        elif self.rect.right >= WIDTH:
            score_sound.play()
            left_paddle.score += 1
            self.reset()
    
    def draw(self):
        # Draw ball in GREEN
        pygame.draw.ellipse(screen, GREEN, self.rect)
        
    def draw_countdown(self):
        """Draw countdown timer when ball is waiting"""
        if self.waiting:
            elapsed = time.time() - self.wait_start_time
            remaining = max(0, 1.0 - elapsed)
            
            # Draw countdown text
            font = pygame.font.Font(None, 100)
            countdown_text = font.render(str(int(remaining) + 1), True, BLUE)
            screen.blit(countdown_text, (WIDTH // 2 - countdown_text.get_width() // 2, 
                                        HEIGHT // 2 - countdown_text.get_height() // 2))
            
            # Play countdown sound on second changes
            if int(elapsed) != getattr(self, 'last_second', -1):
                self.last_second = int(elapsed)
                if remaining > 0:
                    countdown_sound.play()

def check_winner(left_paddle, right_paddle):
    if left_paddle.score >= WINNING_SCORE:
        return "Left Player"
    elif right_paddle.score >= WINNING_SCORE:
        return "Right Player"
    return None

def show_game_over(winner):
    win_sound.play()
    
    screen.fill(BLACK)
    font_large = pygame.font.Font(None, 100)
    font_medium = pygame.font.Font(None, 50)
    font_small = pygame.font.Font(None, 36)
    
    game_over_text = font_large.render("GAME OVER", True, RED)
    winner_text = font_medium.render(f"{winner} Wins!", True, WHITE)
    restart_text = font_small.render("Press R to Restart or Q to Quit", True, GREEN)
    
    screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 100))
    screen.blit(winner_text, (WIDTH//2 - winner_text.get_width()//2, HEIGHT//2))
    screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 100))
    
    pygame.display.flip()
    
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return "restart"
                elif event.key == pygame.K_q:
                    pygame.quit()
                    sys.exit()

def show_start_screen():
    screen.fill(BLACK)
    font_large = pygame.font.Font(None, 100)
    font_medium = pygame.font.Font(None, 50)
    font_small = pygame.font.Font(None, 36)
    
    title_text = font_large.render("PONG", True, WHITE)
    start_text = font_medium.render("First to 5 points wins!", True, GREEN)
    controls_text = font_small.render("Left: W/S | Right: UP/DOWN", True, WHITE)
    delay_text = font_small.render("1-second delay after each score", True, BLUE)
    colors_text = font_small.render("Red Paddles vs Green Ball", True, RED)
    begin_text = font_small.render("Press SPACE to Start", True, GREEN)
    
    screen.blit(title_text, (WIDTH//2 - title_text.get_width()//2, HEIGHT//2 - 150))
    screen.blit(start_text, (WIDTH//2 - start_text.get_width()//2, HEIGHT//2 - 50))
    screen.blit(controls_text, (WIDTH//2 - controls_text.get_width()//2, HEIGHT//2 + 20))
    screen.blit(delay_text, (WIDTH//2 - delay_text.get_width()//2, HEIGHT//2 + 60))
    screen.blit(colors_text, (WIDTH//2 - colors_text.get_width()//2, HEIGHT//2 + 100))
    screen.blit(begin_text, (WIDTH//2 - begin_text.get_width()//2, HEIGHT//2 + 140))
    
    pygame.display.flip()
    
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    waiting = False

def reset_game(left_paddle, right_paddle, ball):
    left_paddle.reset()
    right_paddle.reset()
    ball.reset()

def main_game():
    left_paddle = Paddle(20, HEIGHT // 2 - PADDLE_HEIGHT // 2)
    right_paddle = Paddle(WIDTH - 20 - PADDLE_WIDTH, HEIGHT // 2 - PADDLE_HEIGHT // 2)
    ball = Ball()
    
    font = pygame.font.Font(None, 74)
    font_small = pygame.font.Font(None, 24)
    
    # Start background music
    music_timer = play_background_music()
    
    show_start_screen()
    
    # Start the ball immediately after start screen
    ball.start_ball()
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                if music_timer:
                    stop_background_music(music_timer)
                pygame.quit()
                sys.exit()
            # Background music beeps
            if music_timer and event.type == music_timer:
                generate_beep(330, 0.05, 0.1).play()
        
        keys = pygame.key.get_pressed()
        
        # Allow paddle movement even during countdown
        if keys[pygame.K_w]:
            left_paddle.move(up=True)
        if keys[pygame.K_s]:
            left_paddle.move(up=False)
        if keys[pygame.K_UP]:
            right_paddle.move(up=True)
        if keys[pygame.K_DOWN]:
            right_paddle.move(up=False)
        
        # Update ball (includes countdown logic)
        ball.move(left_paddle, right_paddle)
        
        winner = check_winner(left_paddle, right_paddle)
        if winner:
            if music_timer:
                stop_background_music(music_timer)
            action = show_game_over(winner)
            if action == "restart":
                reset_game(left_paddle, right_paddle, ball)
                music_timer = play_background_music()
                # Start the ball after restart
                ball.start_ball()
                continue
        
        # Draw everything
        screen.fill(BLACK)
        pygame.draw.aaline(screen, WHITE, (WIDTH // 2, 0), (WIDTH // 2, HEIGHT))
        
        # Draw paddles (RED) and ball (GREEN)
        left_paddle.draw()
        right_paddle.draw()
        ball.draw()
        
        # Draw countdown if ball is waiting
        if ball.waiting:
            ball.draw_countdown()
        
        # Draw scores in white
        left_score_text = font.render(str(left_paddle.score), True, WHITE)
        right_score_text = font.render(str(right_paddle.score), True, WHITE)
        screen.blit(left_score_text, (WIDTH // 4, 20))
        screen.blit(right_score_text, (3 * WIDTH // 4, 20))
        
        # Draw game info
        if ball.waiting:
            info_text = font_small.render("Get ready! Ball starts in...", True, GREEN)
            screen.blit(info_text, (WIDTH//2 - info_text.get_width()//2, HEIGHT//2 + 50))
        
        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main_game()