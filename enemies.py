import math
import pygame
from constans import *


class Enemy:
    def __init__(self, x, y, image):
        self.rect = pygame.Rect(x, y, ENEMY_SIZE[0], ENEMY_SIZE[1])
        self.img = pygame.transform.scale(image, ENEMY_SIZE)
        self.speed = 3
        self.direction = 1  # 1 para derecha, -1 para izquierda
        self.last_shot = pygame.time.get_ticks()  #  llamados con () para guardar el tiempo actual en ms
        self.shoot_delay = 2000  # 2 segundos entre disparos

    def move(self):
        self.rect.x += self.speed * self.direction
        if self.rect.right > WIDTH - 20:
            self.direction = -1
        elif self.rect.left < 20:
            self.direction = 1

    def should_shoot(self, current_time):
        if current_time - self.last_shot > self.shoot_delay:
            self.last_shot = current_time
            return True
        return False

    def draw(self, screen):
        screen.blit(self.img, self.rect)


class Meteor:
    def __init__(self, x, y, size, image):
        self.size = size
        self.base_img = image
        self.rect = pygame.Rect(x, y, METEOR_SIZE[size][0], METEOR_SIZE[size][1])
        self.img = pygame.transform.scale(image, METEOR_SIZE[size])
        self.initial_x = x
        self.time = 0

        self.speed = {
            "grande": 2,
            "mediano": 3,
            "pequeño": 5
        }[size]

        self.zigzag_amplitude = {
            "grande": 2.0,
            "mediano": 2.5,
            "pequeño": 3.0
        }[size]

    def move(self):
        self.rect.y += self.speed
        self.time += 0.1
        offset = math.sin(self.time) * self.zigzag_amplitude
        self.rect.x = self.initial_x + (offset * 10)

    def draw(self, screen):
        screen.blit(self.img, self.rect)

    def split(self):
        if self.size == "grande":
            return [
                Meteor(self.rect.x - 20, self.rect.y, "mediano", self.base_img),
                Meteor(self.rect.x + 20, self.rect.y, "mediano", self.base_img)
            ]
        elif self.size == "mediano":
            return [
                Meteor(self.rect.x - 15, self.rect.y, "pequeño", self.base_img),
                Meteor(self.rect.x + 15, self.rect.y, "pequeño", self.base_img)
            ]
        return []

    def get_points(self):
        return {
            "grande": 100,
            "mediano": 50,
            "pequeño": 10
        }[self.size]

        