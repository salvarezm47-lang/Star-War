import pygame
from constans import *


class Projectile:
    def __init__(self, x, y, has_powerup=False):
        self.rect = pygame.Rect(x, y, 4, 10)
        self.speed = 7
        self.has_powerup = has_powerup

    def move(self):
        self.rect.y -= self.speed

    def draw(self, screen):
        color = RED if self.has_powerup else YELLOW
        pygame.draw.rect(screen, color, self.rect)