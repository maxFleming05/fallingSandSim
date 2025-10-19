import pygame
import math
from baseParticle import SHADER_CACHE_SPECIFICS
from stationary import Rock, Wood
from fire import Fire
from sand import Gunpowder, Sand
from fluids import Acid, Water, Oil, Chaos, Void
import sharedData


class Config:
    GRID_WIDTH = 100
    GRID_HEIGHT = 100
    CELL_SIZE = 6
    WINDOW_WIDTH = GRID_WIDTH * CELL_SIZE
    WINDOW_HEIGHT = GRID_HEIGHT * CELL_SIZE
    EMPTY_COLOR = (0, 0, 0)
    MAX_BRUSH_SIZE = 20
    FPS = 60

class Sandbox:
    def __init__(self, use_shared_grid=False):
        pygame.init()
        self.grid = sharedData.getGrid() if use_shared_grid else self.create_empty_grid()
        self.brush_size = 1
        self.particle_type = "sand"
        self.use_shared_grid = use_shared_grid

        self.screen = None
        self.clock = pygame.time.Clock()
        self.running = True
        self.last_time = pygame.time.get_ticks()
        self.frame_count = 0

        self.font = pygame.font.SysFont(None, 24)  # For rendering FPS/frame count

        self.particle_classes = {
            "sand": Sand, "water": Water, "rock": Rock, "acid": Acid,
            "wood": Wood, "fire": Fire, "gunpowder": Gunpowder,
            "oil": Oil, "chaos": Chaos, "void": Void
        }

    def create_empty_grid(self):
        return [[None for _ in range(Config.GRID_WIDTH)] for _ in range(Config.GRID_HEIGHT)]

    def start_screen(self):
        pygame.init()
        self.screen = pygame.display.set_mode((Config.WINDOW_WIDTH, Config.WINDOW_HEIGHT))
        pygame.display.set_caption("Atlantis Sandbox")
        self.clock = pygame.time.Clock()

    def update_shaders(self):
        for value_list in SHADER_CACHE_SPECIFICS.values():
            for item in value_list:
                item.update()

    def draw_grid(self):
        self.screen.fill(Config.EMPTY_COLOR)
        for y, row in enumerate(self.grid):
            for x, particle in enumerate(row):
                if particle:
                    rect = pygame.Rect(x * Config.CELL_SIZE, y * Config.CELL_SIZE, Config.CELL_SIZE, Config.CELL_SIZE)
                    pygame.draw.rect(self.screen, particle.color, rect)

        # Draw FPS and Frame Count
        fps = self.clock.get_fps()
        info_surface = self.font.render(f" FPS: {fps:.1f}", True, (255, 255, 255))
        self.screen.blit(info_surface, (10, 10))

        pygame.display.flip()

    def create_particle(self, particle_type, x, y):
        particle_cls = self.particle_classes.get(particle_type)
        return particle_cls(x, y) if particle_cls else None

    def add_particle(self, x, y):
        if self.brush_size == 1:
            self.place_particle(x, y)
        else:
            for i in range(-self.brush_size, self.brush_size + 1):
                for j in range(-self.brush_size, self.brush_size + 1):
                    if math.hypot(i, j) <= self.brush_size:
                        self.place_particle(x + i, y + j)
        sharedData.setGrid(self.grid)

    def place_particle(self, x, y):
        if 0 <= x < Config.GRID_WIDTH and 0 <= y < Config.GRID_HEIGHT and self.grid[y][x] is None:
            self.grid[y][x] = self.create_particle(self.particle_type, x, y)

    def single_core_update(self):
        for y in range(Config.GRID_HEIGHT - 1, -1, -1):
            row_iter = range(Config.GRID_WIDTH) if y % 2 == 0 else range(Config.GRID_WIDTH - 1, -1, -1)
            for x in row_iter:
                particle = self.grid[y][x]
                if particle:
                    particle.update(self.grid)

    def handle_input(self):
        particle_keys = {
            pygame.K_s: "sand", pygame.K_w: "water", pygame.K_r: "rock",
            pygame.K_a: "acid", pygame.K_t: "wood", pygame.K_f: "fire",
            pygame.K_g: "gunpowder", pygame.K_o: "oil", pygame.K_c: "chaos",
            pygame.K_v: "void"
        }

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in particle_keys:
                    self.particle_type = particle_keys[event.key]
                elif event.key == pygame.K_UP:
                    self.brush_size = min(Config.MAX_BRUSH_SIZE, self.brush_size + 1)
                elif event.key == pygame.K_DOWN:
                    self.brush_size = max(1, self.brush_size - 1)

        if pygame.mouse.get_pressed()[0]:
            mx, my = pygame.mouse.get_pos()
            self.add_particle(mx // Config.CELL_SIZE, my // Config.CELL_SIZE)

    def run(self):
        self.start_screen()

        while self.running:
            self.frame_count += 1
            dt = (pygame.time.get_ticks() - self.last_time) / 1000.0
            self.last_time = pygame.time.get_ticks()

            self.handle_input()
            self.update_shaders()

            if self.use_shared_grid:
                self.grid = sharedData.getGrid()
            else:
                self.single_core_update()

            self.draw_grid()
            self.clock.tick(Config.FPS)

        pygame.quit()

if __name__ == "__main__":
    sandbox = Sandbox()
    sandbox.run()