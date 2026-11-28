import os  #  importado para verificar si existe la imagen de fondo de Game Over
import sys
import random
import pygame
from constans import *
from weapons import Projectile
from enemies import Meteor, Enemy
from powerups import PowerUp
#  importacion de funciones de registro y comparacion de partidas ---
from register_ui import get_user_last_match, run_register_form, update_user_last_match
# ---  ---


# recibe screen, clock y username ya inicializados desde main()
def init_game(screen, clock, username):
    player_img = pygame.image.load("assets/nave.png").convert_alpha()
    meteor_img = pygame.image.load("assets/meteorito.png").convert_alpha()
    enemy_img = pygame.image.load("assets/enemigo.png").convert_alpha()
    background_img = pygame.image.load("assets/espacio.png").convert()

    # Estrella roja (disparo rapido) y estrella amarilla (invulnerabilidad 5s)
    red_star_img = pygame.image.load("assets/power.up rojo.png").convert_alpha()
    yellow_star_img = pygame.image.load("assets/power.up amarillo.png").convert_alpha()
    red_star_img = pygame.transform.scale(red_star_img, POWERUP_SIZE)
    yellow_star_img = pygame.transform.scale(yellow_star_img, POWERUP_SIZE)
    red_star_hud_img = pygame.transform.scale(red_star_img, (28, 28))
    yellow_star_hud_img = pygame.transform.scale(yellow_star_img, (28, 28))

    player_img = pygame.transform.scale(player_img, PLAYER_SIZE)
    background_img = pygame.transform.scale(background_img, (WIDTH, HEIGHT))

    player = pygame.Rect(
        WIDTH // 2 - PLAYER_SIZE[0] // 2,
        HEIGHT - PLAYER_SIZE[1] - 10,
        PLAYER_SIZE[0],
        PLAYER_SIZE[1]
    )

    initial_enemy = Enemy(WIDTH // 2 - ENEMY_SIZE[0] // 2, 50, enemy_img)

    state = {
        "screen": screen,
        "clock": clock,
        "username": username,  #guarda el nombre del usuario registrado en el estado del juego
        "font": pygame.font.Font(None, 22),
        "player_img": player_img,
        "meteor_img": meteor_img,
        "enemy_img": enemy_img,
        "background_img": background_img,
        "red_star_img": red_star_img,
        "yellow_star_img": yellow_star_img,
        "red_star_hud_img": red_star_hud_img,
        "yellow_star_hud_img": yellow_star_hud_img,
        "player": player,
        "meteors": [],
        "proyectiles": [],
        "powerups": [],
        "enemies": [initial_enemy],
        "enemy_proyectiles": [],
        "score": 0,
        "dodged_meteors": 0,
        "destroyed_meteors": 0,
        "lives": INITIAL_LIVES,
        "last_hit_time": 0,
        "is_invulnerable": False,
        "star_invulnerable": False,
        "star_invulnerable_start": 0,
        "has_powerup": False,
        "powerup_start_time": 0,
        "last_shot": pygame.time.get_ticks(),
        "start_time": pygame.time.get_ticks(),
        "paused": False,
        "running": True,
        "quit_requested": False,
    }
    return state


def try_shoot(state, current_time):
    if state["paused"]:
        return

    if state["has_powerup"]:
        shoot_delay = 0
        max_projectiles = 20
    else:
        shoot_delay = SHOOT_DELAY
        max_projectiles = 5

    if current_time - state["last_shot"] >= shoot_delay and len(state["proyectiles"]) < max_projectiles:
        player = state["player"]
        state["proyectiles"].append(
            Projectile(player.centerx - 2, player.top, state["has_powerup"])
        )
        state["last_shot"] = current_time


def handle_events(state, current_time):
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            state["running"] = False
            state["quit_requested"] = True
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_p:
                state["paused"] = not state["paused"]

            if event.key == pygame.K_SPACE:
                try_shoot(state, current_time)


def move_player(player):
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and player.left > 0:
        player.x -= 5
    if keys[pygame.K_RIGHT] and player.right < WIDTH:
        player.x += 5
    if keys[pygame.K_UP] and player.top > 0:
        player.y -= 5
    if keys[pygame.K_DOWN] and player.bottom < HEIGHT:
        player.y += 5


def handle_continuous_fire(state, current_time):
    keys = pygame.key.get_pressed()
    if keys[pygame.K_SPACE]:
        try_shoot(state, current_time)


def spawn_entities(state):
    if len(state["meteors"]) < 7:
        size = random.choice(["grande", "mediano", "pequeño"])
        meteor = Meteor(
            random.randint(0, WIDTH - METEOR_SIZE[size][0]),
            -METEOR_SIZE[size][1],
            size,
            state["meteor_img"]
        )
        state["meteors"].append(meteor)

    if len(state["powerups"]) == 0 and random.random() < 0.002:
        powerup = PowerUp(
            random.randint(0, WIDTH - POWERUP_SIZE[0]),
            -POWERUP_SIZE[1]
        )
        powerup.kind = random.choice(["rapid_fire", "invulnerability"])
        state["powerups"].append(powerup)


def apply_player_hit(state, current_time):
    if state["star_invulnerable"]:
        return

    state["lives"] -= 1
    state["last_hit_time"] = current_time
    state["is_invulnerable"] = True
    if state["lives"] <= 0:
        state["running"] = False


def update_powerups(state, current_time):
    player = state["player"]
    for powerup in state["powerups"][:]:
        powerup.move()
        if powerup.rect.top > HEIGHT:
            state["powerups"].remove(powerup)
            continue

        if player.colliderect(powerup.rect):
            kind = getattr(powerup, "kind", "rapid_fire")
            if kind == "invulnerability":
                state["star_invulnerable"] = True
                state["star_invulnerable_start"] = current_time
            else:
                state["has_powerup"] = True
                state["powerup_start_time"] = current_time
            state["powerups"].remove(powerup)

    if state["has_powerup"] and current_time - state["powerup_start_time"] > POWERUP_DURATION:
        state["has_powerup"] = False

    if state["star_invulnerable"] and current_time - state["star_invulnerable_start"] > STAR_INVULNERABILITY_DURATION:
        state["star_invulnerable"] = False


def update_enemies_and_projectiles(state, current_time):
    player = state["player"]

    for enemy in state["enemies"][:]:
        enemy.move()
        if enemy.should_shoot(current_time):
            state["enemy_proyectiles"].append(
                Projectile(enemy.rect.centerx - 2, enemy.rect.bottom, False)
            )

    for projectile in state["proyectiles"][:]:
        projectile.move()
        if projectile.rect.bottom < 0:
            state["proyectiles"].remove(projectile)
            continue

        for enemy in state["enemies"][:]:
            if enemy.rect.colliderect(projectile.rect):
                state["enemies"].remove(enemy)
                if projectile in state["proyectiles"]:
                    state["proyectiles"].remove(projectile)
                state["score"] += 150
                new_enemy = Enemy(
                    random.randint(50, WIDTH - ENEMY_SIZE[0] - 50),
                    50,
                    state["enemy_img"]
                )
                state["enemies"].append(new_enemy)
                break

    for projectile in state["enemy_proyectiles"][:]:
        projectile.rect.y += projectile.speed * 2
        if projectile.rect.top > HEIGHT:
            state["enemy_proyectiles"].remove(projectile)
        elif player.colliderect(projectile.rect) and not state["is_invulnerable"]:
            state["enemy_proyectiles"].remove(projectile)
            apply_player_hit(state, current_time)


def update_meteors(state, current_time):
    player = state["player"]

    for meteor in state["meteors"][:]:
        meteor.move()
        if meteor.rect.top > HEIGHT:
            state["meteors"].remove(meteor)
            state["dodged_meteors"] += 1
            continue

        hit_by_projectile = False
        for projectile in state["proyectiles"][:]:
            if meteor.rect.colliderect(projectile.rect):
                state["proyectiles"].remove(projectile)
                if meteor in state["meteors"]:
                    state["meteors"].remove(meteor)
                state["score"] += meteor.get_points()
                state["destroyed_meteors"] += 1
                state["meteors"].extend(meteor.split())
                hit_by_projectile = True
                break

        if hit_by_projectile:
            continue

        if player.colliderect(meteor.rect) and not state["is_invulnerable"]:
            apply_player_hit(state, current_time)
            if meteor in state["meteors"]:
                state["meteors"].remove(meteor)
            if not state["running"]:
                break


def update_game(state, current_time):
    move_player(state["player"])
    handle_continuous_fire(state, current_time)
    spawn_entities(state)
    update_powerups(state, current_time)
    update_enemies_and_projectiles(state, current_time)
    update_meteors(state, current_time)

    if state["is_invulnerable"] and current_time - state["last_hit_time"] > INVULNERABILITY_TIME:
        state["is_invulnerable"] = False


def draw_game(state, current_time):
    screen = state["screen"]
    font = state["font"]

    screen.blit(state["background_img"], (0, 0))

    for enemy in state["enemies"]:
        enemy.draw(screen)

    for projectile in state["enemy_proyectiles"]:
        projectile.draw(screen)

    for powerup in state["powerups"]:
        kind = getattr(powerup, "kind", "rapid_fire")
        star_img = state["yellow_star_img"] if kind == "invulnerability" else state["red_star_img"]
        screen.blit(star_img, powerup.rect)

    invuln_active = state["is_invulnerable"] or state["star_invulnerable"]
    if not invuln_active or (current_time // 200) % 2:
        screen.blit(state["player_img"], state["player"])

    for meteor in state["meteors"]:
        meteor.draw(screen)

    for projectile in state["proyectiles"]:
        projectile.draw(screen)

    elapsed_time = (current_time - state["start_time"]) // 1000
    minutes = elapsed_time // 60
    seconds = elapsed_time % 60

    #  muestra el nombre del jugador en el HUD y desplaza las demas lineas hacia abajo
    screen.blit(font.render(f"Jugador: {state['username']}", True, YELLOW), (10, 10))
    screen.blit(font.render(f"Puntuacion: {state['score']}", True, WHITE), (10, 35))
    screen.blit(font.render(f"Tiempo: {minutes:02d}:{seconds:02d}", True, WHITE), (10, 60))
    screen.blit(font.render(f"Meteoritos esquivados: {state['dodged_meteors']}", True, WHITE), (10, 85))
    screen.blit(font.render(f"Meteoritos destruidos: {state['destroyed_meteors']}", True, WHITE), (10, 110))
    screen.blit(font.render(f"Vidas: {state['lives']}", True, WHITE), (10, 135))

    hud_y = 160  #  ajustado para no superponerse con la linea de vidas
    if state["has_powerup"]:
        screen.blit(state["red_star_hud_img"], (10, hud_y))
        screen.blit(font.render("¡ DISPARO RAPIDO ACTIVO!", True, RED), (44, hud_y + 6))
        hud_y += 32

    if state["star_invulnerable"]:
        screen.blit(state["yellow_star_hud_img"], (10, hud_y))
        screen.blit(font.render("¡ INVULNERABLE (5s)!", True, YELLOW), (44, hud_y + 6))

    pygame.display.flip()
    return minutes, seconds


# --- funciones auxiliares para formato de tiempo/diferencias y fondo de Game Over ---
def format_seconds_mm_ss(total_seconds):
    safe_seconds = max(0, int(total_seconds))
    mins = safe_seconds // 60
    secs = safe_seconds % 60
    return f"{mins:02d}:{secs:02d}"


def format_signed_diff(diff_value):
    if diff_value > 0:
        return f"+{diff_value}"
    return str(diff_value)


def load_game_over_background(filepath=GAME_OVER_BG_PATH):
    if not os.path.exists(filepath):
        return None
    raw_img = pygame.image.load(filepath).convert()
    return pygame.transform.scale(raw_img, (WIDTH, HEIGHT))
# --- FIN  ---


# recibe elapsed_seconds y previous_match; usa imagen de fondo sin texto ,
# compara toda la partida anterior del usuario y permite reiniciar con R o salir con C
def show_game_over(state, elapsed_seconds, previous_match):
    screen = state["screen"]
    clock = state["clock"]
    game_over = True
    action = "quit"  #  indica si el jugador eligio reiniciar ("restart") o salir ("quit")

    bg_img = load_game_over_background()  # CAMBIO: carga la imagen de fondo de Game Over
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(150)  #  oscurece ligeramente el fondo para mejorar legibilidad del texto
    overlay.fill(BLACK)

    # se elimino game_over_font y el renderizado del texto "Game over" encima de la imagen
    stats_font = pygame.font.Font(None, 30)
    small_font = pygame.font.Font(None, 24)

    current_time_str = format_seconds_mm_ss(elapsed_seconds)

    while game_over:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                action = "quit"
                game_over = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:  # tecla R para volver a jugar
                    action = "restart"
                    game_over = False
                elif event.key == pygame.K_c:
                    action = "quit"
                    game_over = False

        #  dibuja la imagen de fondo en vez de solo un rectangulo negro ---
        if bg_img is not None:
            screen.blit(bg_img, (0, 0))
            screen.blit(overlay, (0, 0))
        else:
            screen.fill(BLACK)
        # --- FIN  ---

        player_text = stats_font.render(f"Jugador: {state['username']}", True, YELLOW)  #  muestra usuario
        final_score = stats_font.render(f"Puntuacion Final: {state['score']}", True, WHITE)
        time_played = stats_font.render(f"Tiempo Jugado: {current_time_str}", True, WHITE)
        meteors_dodged = stats_font.render(f"Meteoritos esquivados: {state['dodged_meteors']}", True, WHITE)
        meteors_destroyed = stats_font.render(f"Meteoritos destruidos: {state['destroyed_meteors']}", True, WHITE)

        screen.blit(player_text, (40, 45))
        screen.blit(final_score, (40, 80))
        screen.blit(time_played, (40, 115))
        screen.blit(meteors_dodged, (40, 150))
        screen.blit(meteors_destroyed, (40, 185))

        # - comparacion con toda la partida anterior del mismo usuario ---
        if previous_match is None:
            header_cmp = stats_font.render("Comparacion partida anterior: Primera partida registrada", True, YELLOW)
            screen.blit(header_cmp, (40, 245))
            no_prev = small_font.render("No hay partida previa de este usuario para comparar.", True, GRAY)
            screen.blit(no_prev, (40, 280))
        else:
            prev_score = previous_match.get("score", 0)
            prev_sec = previous_match.get("elapsed_seconds", 0)
            prev_dodged = previous_match.get("dodged_meteors", 0)
            prev_destroyed = previous_match.get("destroyed_meteors", 0)

            diff_score = state["score"] - prev_score
            diff_sec = elapsed_seconds - prev_sec
            diff_dodged = state["dodged_meteors"] - prev_dodged
            diff_destroyed = state["destroyed_meteors"] - prev_destroyed

            header_cmp = stats_font.render("Comparacion con tu partida anterior:", True, YELLOW)
            screen.blit(header_cmp, (40, 245))

            line_score = small_font.render(
                f"Puntos: {state['score']} vs {prev_score} ({format_signed_diff(diff_score)})",
                True,
                WHITE,
            )
            line_time = small_font.render(
                f"Tiempo: {current_time_str} vs {format_seconds_mm_ss(prev_sec)} ({format_signed_diff(diff_sec)}s)",
                True,
                WHITE,
            )
            line_dodged = small_font.render(
                f"Esquivados: {state['dodged_meteors']} vs {prev_dodged} ({format_signed_diff(diff_dodged)})",
                True,
                WHITE,
            )
            line_destroyed = small_font.render(
                f"Destruidos: {state['destroyed_meteors']} vs {prev_destroyed} ({format_signed_diff(diff_destroyed)})",
                True,
                WHITE,
            )

            screen.blit(line_score, (40, 280))
            screen.blit(line_time, (40, 310))
            screen.blit(line_dodged, (40, 340))
            screen.blit(line_destroyed, (40, 370))
        # ---  ---

        instruccion_text = stats_font.render("Presiona R para jugar otra vez | C para salir", True, YELLOW)  # CAMBIO: incluye R
        instruccion_rect = instruccion_text.get_rect(center=(WIDTH // 2, HEIGHT - 45))
        screen.blit(instruccion_text, instruccion_rect)

        pygame.display.flip()
        clock.tick(60)

    return action  # devuelve si se reinicia o se sale


def main():
    # - inicializa ventana y ejecuta primero el formulario de registro ---
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Star war")
    clock = pygame.time.Clock()

    registered_username = run_register_form(screen, clock)
    if registered_username is None:
        pygame.quit()
        sys.exit(0)
    # ---  ---

    # -bucle externo para reiniciar partidas con R y guardar estadisticas ---
    while True:
        state = init_game(screen, clock, registered_username)
        elapsed_seconds = 0

        while state["running"]:
            current_time = pygame.time.get_ticks()
            state["clock"].tick(60)

            handle_events(state, current_time)
            if state["quit_requested"]:
                break

            if state["paused"]:
                pause_text = state["font"].render("JUEGO PAUSADO - Presiona P para continuar", True, WHITE)
                text_rect = pause_text.get_rect(center=(WIDTH / 2, HEIGHT / 2))
                state["screen"].blit(pause_text, text_rect)
                pygame.display.flip()
                continue

            update_game(state, current_time)
            if not state["running"]:
                elapsed_seconds = (current_time - state["start_time"]) // 1000
                break

            _, _ = draw_game(state, current_time)
            elapsed_seconds = (current_time - state["start_time"]) // 1000

        if state["quit_requested"]:
            break

        if state["lives"] <= 0:
            previous_match = get_user_last_match(registered_username)
            match_stats = {
                "score": state["score"],
                "elapsed_seconds": elapsed_seconds,
                "dodged_meteors": state["dodged_meteors"],
                "destroyed_meteors": state["destroyed_meteors"],
            }
            action = show_game_over(state, elapsed_seconds, previous_match)
            update_user_last_match(registered_username, match_stats)

            if action == "restart":
                continue
            break
    # -----

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()