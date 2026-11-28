# Configuracion de la pantalla
WIDTH = 800
HEIGHT = 600

# Colores
BLACK = (0, 0, 0)
NEGRO = BLACK
WHITE = (255, 255, 255)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
GRAY = (180, 180, 180)
DARK_GRAY = (45, 45, 65)
GREEN = (50, 205, 50)

# Registro de usuarios, fondos y persistencia de partidas
USERS_FILE = "users.json"
REGISTER_BG_PATH = "assets/fondo_registro.png"
GAME_OVER_BG_PATH = "assets/game_over.png"

# Tamaños
PLAYER_SIZE = (80, 80)
ENEMY_SIZE = (60, 60)
METEOR_SIZE = {
    "grande": (80, 80),
    "mediano": (60, 60),
    "pequeño": (40, 40)
}

# Tiempos
SHOOT_DELAY = 250

# Sistema de vidas
INITIAL_LIVES = 3
INVULNERABILITY_TIME = 2000

# Power ups
POWERUP_SIZE = (30, 30)                  # Tamaño del power up
POWERUP_SPEED = 3                      # Velocidad de caida
POWERUP_DURATION = 5000                # Duracion de 5 segundos para disparo rapido
STAR_INVULNERABILITY_DURATION = 5000   # 5 segundos de invulnerabilidad con estrella amarilla