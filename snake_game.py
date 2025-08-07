import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)

# Screen settings
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
GRID_SIZE = 20
GRID_WIDTH = WINDOW_WIDTH // GRID_SIZE
GRID_HEIGHT = WINDOW_HEIGHT // GRID_SIZE

# Game speed
FPS = 10

class Snake:
    def __init__(self):
        self.positions = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = (0, -1)  # Start moving up
        self.grow_pending = False
        
    def get_head_position(self):
        return self.positions[0]
    
    def move(self):
        head_x, head_y = self.get_head_position()
        new_head = (head_x + self.direction[0], head_y + self.direction[1])
        
        # Check wall collision (teleport to other side)
        new_head = (new_head[0] % GRID_WIDTH, new_head[1] % GRID_HEIGHT)
        
        # Add new head
        self.positions.insert(0, new_head)
        
        # If not growing, remove tail
        if not self.grow_pending:
            self.positions.pop()
        else:
            self.grow_pending = False
    
    def grow(self):
        self.grow_pending = True
    
    def check_collision(self):
        # Check collision with itself
        head = self.get_head_position()
        return head in self.positions[1:]
    
    def change_direction(self, direction):
        # Don't allow reverse direction
        if (direction[0] * -1, direction[1] * -1) != self.direction:
            self.direction = direction
    
    def draw(self, surface):
        for i, position in enumerate(self.positions):
            x = position[0] * GRID_SIZE
            y = position[1] * GRID_SIZE
            rect = pygame.Rect(x, y, GRID_SIZE, GRID_SIZE)
            
            # Draw snake head differently
            if i == 0:
                pygame.draw.rect(surface, YELLOW, rect)
                pygame.draw.rect(surface, BLACK, rect, 2)
            else:
                pygame.draw.rect(surface, GREEN, rect)
                pygame.draw.rect(surface, BLACK, rect, 1)

class Food:
    def __init__(self):
        self.position = self.randomize_position()
        self.color = RED
        
    def randomize_position(self):
        return (random.randint(0, GRID_WIDTH - 1), 
                random.randint(0, GRID_HEIGHT - 1))
    
    def draw(self, surface):
        x = self.position[0] * GRID_SIZE
        y = self.position[1] * GRID_SIZE
        rect = pygame.Rect(x, y, GRID_SIZE, GRID_SIZE)
        pygame.draw.rect(surface, self.color, rect)
        pygame.draw.rect(surface, BLACK, rect, 2)

class Game:
    def __init__(self):
        self.snake = Snake()
        self.food = Food()
        self.score = 0
        self.high_score = self.load_high_score()
        self.game_over = False
        self.paused = False
        
        # Font for text
        self.font = pygame.font.Font(None, 36)
        self.big_font = pygame.font.Font(None, 72)
    
    def load_high_score(self):
        try:
            with open("high_score.txt", "r") as file:
                return int(file.read())
        except:
            return 0
    
    def save_high_score(self):
        with open("high_score.txt", "w") as file:
            file.write(str(self.high_score))
    
    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if self.game_over:
                if event.key == pygame.K_SPACE:
                    self.restart_game()
                elif event.key == pygame.K_ESCAPE:
                    return False
            elif self.paused:
                if event.key == pygame.K_p:
                    self.paused = False
            else:
                if event.key == pygame.K_UP or event.key == pygame.K_w:
                    self.snake.change_direction((0, -1))
                elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                    self.snake.change_direction((0, 1))
                elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                    self.snake.change_direction((-1, 0))
                elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                    self.snake.change_direction((1, 0))
                elif event.key == pygame.K_p:
                    self.paused = True
                elif event.key == pygame.K_ESCAPE:
                    return False
        return True
    
    def update(self):
        if not self.game_over and not self.paused:
            self.snake.move()
            
            # Check collision with food
            if self.snake.get_head_position() == self.food.position:
                self.snake.grow()
                self.score += 10
                
                # Update high score
                if self.score > self.high_score:
                    self.high_score = self.score
                
                # Create new food (ensure it doesn't overlap with snake)
                while True:
                    self.food.position = self.food.randomize_position()
                    if self.food.position not in self.snake.positions:
                        break
            
            # Check collision
            if self.snake.check_collision():
                self.game_over = True
                self.save_high_score()
    
    def restart_game(self):
        self.snake = Snake()
        self.food = Food()
        self.score = 0
        self.game_over = False
        self.paused = False
    
    def draw_grid(self, surface):
        # Draw grid
        for x in range(0, WINDOW_WIDTH, GRID_SIZE):
            pygame.draw.line(surface, GRAY, (x, 0), (x, WINDOW_HEIGHT))
        for y in range(0, WINDOW_HEIGHT, GRID_SIZE):
            pygame.draw.line(surface, GRAY, (0, y), (WINDOW_WIDTH, y))
    
    def draw_ui(self, surface):
        # Draw score
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        surface.blit(score_text, (10, 10))
        
        # Draw high score
        high_score_text = self.font.render(f"High Score: {self.high_score}", True, WHITE)
        surface.blit(high_score_text, (10, 50))
        
        # Draw instructions
        if not self.game_over and not self.paused:
            instruction_text = self.font.render("P: Pause | ESC: Exit", True, WHITE)
            surface.blit(instruction_text, (10, WINDOW_HEIGHT - 40))
    
    def draw_pause_screen(self, surface):
        # Draw pause screen
        pause_text = self.big_font.render("PAUSED", True, WHITE)
        text_rect = pause_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
        surface.blit(pause_text, text_rect)
        
        continue_text = self.font.render("Press P to continue", True, WHITE)
        continue_rect = continue_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 60))
        surface.blit(continue_text, continue_rect)
    
    def draw_game_over_screen(self, surface):
        # Draw game over screen
        game_over_text = self.big_font.render("GAME OVER", True, RED)
        text_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 60))
        surface.blit(game_over_text, text_rect)
        
        score_text = self.font.render(f"Your Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
        surface.blit(score_text, score_rect)
        
        restart_text = self.font.render("Press SPACE to play again", True, WHITE)
        restart_rect = restart_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 40))
        surface.blit(restart_text, restart_rect)
        
        exit_text = self.font.render("Press ESC to exit", True, WHITE)
        exit_rect = exit_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 80))
        surface.blit(exit_text, exit_rect)
    
    def draw(self, surface):
        # Draw background
        surface.fill(BLACK)
        
        # Draw grid
        self.draw_grid(surface)
        
        # Draw food and snake
        self.food.draw(surface)
        self.snake.draw(surface)
        
        # Draw UI
        self.draw_ui(surface)
        
        # Draw special screens
        if self.paused:
            self.draw_pause_screen(surface)
        elif self.game_over:
            self.draw_game_over_screen(surface)

def main():
    # Setup screen
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Snake Game")
    clock = pygame.time.Clock()
    
    # Create game
    game = Game()
    
    # Start screen
    screen.fill(BLACK)
    title_font = pygame.font.Font(None, 72)
    subtitle_font = pygame.font.Font(None, 36)
    
    title_text = title_font.render("SNAKE GAME", True, GREEN)
    title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 100))
    screen.blit(title_text, title_rect)
    
    instructions = [
        "Use arrow keys or WASD to control",
        "P: Pause game",
        "ESC: Exit game",
        "",
        "Press any key to start..."
    ]
    
    for i, instruction in enumerate(instructions):
        text = subtitle_font.render(instruction, True, WHITE)
        text_rect = text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 20 + i * 40))
        screen.blit(text, text_rect)
    
    pygame.display.flip()
    
    # Wait for player to press key
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                waiting = False
    
    # Main game loop
    running = True
    while running:
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                running = game.handle_input(event)
        
        # Update game
        game.update()
        
        # Draw game
        game.draw(screen)
        pygame.display.flip()
        
        # Control FPS
        clock.tick(FPS)
    
    # Save high score before exit
    game.save_high_score()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
