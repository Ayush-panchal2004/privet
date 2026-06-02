import pygame
import math
import random

# Constants
WIDTH, HEIGHT = 1200, 800
FPS = 60
BG_COLOR = (10, 10, 30)
WHITE = (255, 255, 255)
GOLD = (255, 215, 0)
RED = (255, 50, 50)
GREEN = (50, 255, 50) # Detector flash color

# Physics Constants
# Scaled for the "zoomed out" view
COULOMB_K = 80000   # Interaction strength
DT = 0.5            # Time step

class GoldNucleus:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 4 # Smaller radius for zoomed out view
        self.color = GOLD

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        # Draw a glow effect
        pygame.draw.circle(screen, (255, 215, 0, 50), (int(self.x), int(self.y)), self.radius * 3, 1)

class DetectorScreen:
    def __init__(self, x, y, radius):
        self.x = x
        self.y = y
        self.radius = radius
        self.flashes = [] # List of (x, y, timer)

    def check_collision(self, particle):
        # Check if particle is outside the detector radius
        dx = particle.x - self.x
        dy = particle.y - self.y
        dist_sq = dx**2 + dy**2
        
        # If particle hits the screen (approximate circle check)
        if dist_sq >= self.radius**2:
            # Calculate exact impact point
            dist = math.sqrt(dist_sq)
            impact_x = self.x + (dx / dist) * self.radius
            impact_y = self.y + (dy / dist) * self.radius
            
            self.flashes.append([impact_x, impact_y, 30]) # 30 frames duration
            return True
        return False

    def draw(self, screen):
        # Draw the circular detector screen (arc)
        # We draw a full circle for simplicity as the detector surrounds the experiment
        pygame.draw.circle(screen, (100, 100, 100), (int(self.x), int(self.y)), self.radius, 2)

        # Draw flashes
        for flash in self.flashes:
            fx, fy, timer = flash
            alpha = int((timer / 30) * 255)
            # Draw a fading flash
            s = pygame.Surface((20, 20), pygame.SRCALPHA)
            pygame.draw.circle(s, (50, 255, 50, alpha), (10, 10), 6)
            screen.blit(s, (int(fx) - 10, int(fy) - 10))
            
            flash[2] -= 1 # Decrease timer
        
        # Remove expired flashes
        self.flashes = [f for f in self.flashes if f[2] > 0]

class AlphaParticle:
    def __init__(self, x, y, vx, vy):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.radius = 2 # Smaller particle
        self.color = RED
        self.trail = []
        self.max_trail_length = 150 # Longer trail for zoomed out view

    def update(self, nucleus):
        # Calculate distance to nucleus
        dx = self.x - nucleus.x
        dy = self.y - nucleus.y
        dist_sq = dx**2 + dy**2
        dist = math.sqrt(dist_sq)

        # Avoid division by zero and extreme forces at very close range
        if dist < 2:
            dist = 2
            dist_sq = 4

        # Coulomb Force: F = k * q1 * q2 / r^2
        force_magnitude = COULOMB_K / dist_sq
        
        # Force components
        fx = force_magnitude * (dx / dist)
        fy = force_magnitude * (dy / dist)

        # Update velocity
        self.vx += fx * DT
        self.vy += fy * DT

        # Update position
        self.x += self.vx * DT
        self.y += self.vy * DT

        # Update trail
        self.trail.append((int(self.x), int(self.y)))
        if len(self.trail) > self.max_trail_length:
            self.trail.pop(0)

    def draw(self, screen):
        # Draw trail
        if len(self.trail) > 1:
            pygame.draw.lines(screen, (200, 100, 100), False, self.trail, 1)
        
        # Draw particle
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Rutherford Gold Foil Experiment Simulation - Zoomed Out")
    clock = pygame.time.Clock()

    center_x, center_y = WIDTH // 2, HEIGHT // 2
    nucleus = GoldNucleus(center_x, center_y)
    detector = DetectorScreen(center_x, center_y, 350) # 350px radius screen
    particles = []

    running = True
    spawn_timer = 0

    while running:
        screen.fill(BG_COLOR)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    particles = [] # Reset
                    detector.flashes = []
                if event.key == pygame.K_SPACE:
                    # Spawn a burst
                    for _ in range(10):
                         y = random.randint(center_y - 20, center_y + 20)
                         particles.append(AlphaParticle(center_x - 400, y, 12, 0))

        # Spawn new particles periodically
        spawn_timer += 1
        if spawn_timer > 5: # Faster spawn rate
            # Spawn from the left, aiming towards the center but with some spread
            # Impact parameter b varies
            y = random.randint(center_y - 80, center_y + 80)
            particles.append(AlphaParticle(center_x - 400, y, 10 + random.random() * 4, 0))
            spawn_timer = 0

        # Update and draw nucleus
        nucleus.draw(screen)
        
        # Draw detector
        detector.draw(screen)

        # Update and draw particles
        for p in particles[:]:
            p.update(nucleus)
            
            # Check collision with detector
            if detector.check_collision(p):
                particles.remove(p)
                continue

            p.draw(screen)
            
            # Remove particles that are far off screen (fallback)
            if p.x > WIDTH + 100 or p.x < -100 or p.y > HEIGHT + 100 or p.y < -100:
                particles.remove(p)

        # UI Info
        font = pygame.font.SysFont("Arial", 18)
        text = font.render("Press SPACE to spawn burst, R to reset", True, WHITE)
        screen.blit(text, (10, 10))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()
