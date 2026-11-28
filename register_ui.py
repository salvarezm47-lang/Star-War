import hashlib
import json
import os
import re
import pygame
from constans import (
    BLACK,
    DARK_GRAY,
    GRAY,
    GREEN,
    HEIGHT,
    RED,
    REGISTER_BG_PATH,
    USERS_FILE,
    WHITE,
    WIDTH,
    YELLOW,
)

EMAIL_REGEX = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"


def hash_password(password):
    encoded = password.encode("utf-8")
    digest = hashlib.sha256(encoded).hexdigest()
    return digest


def is_valid_email(email):
    clean_email = email.strip().lower()
    if re.match(EMAIL_REGEX, clean_email):
        return True
    return False


def load_users(filepath=USERS_FILE):
    if not os.path.exists(filepath):
        return []

    file = open(filepath, "r", encoding="utf-8")
    content = file.read().strip()
    file.close()

    if content == "":
        return []

    data = json.loads(content)
    if isinstance(data, list):
        return data
    return []


def save_users(users, filepath=USERS_FILE):
    file = open(filepath, "w", encoding="utf-8")
    json.dump(users, file, indent=4, ensure_ascii=False)
    file.close()


# devuelve el diccionario del usuario si existe el correo, o None si no existe
def find_user_by_email(users, email):
    target_email = email.strip().lower()
    for user in users:
        stored_email = user.get("email", "").strip().lower()
        if stored_email == target_email:
            return user
    return None


def get_user_last_match(username, filepath=USERS_FILE):
    users = load_users(filepath)
    target_name = username.strip().lower()
    for user in users:
        stored_name = user.get("username", "").strip().lower()
        if stored_name == target_name:
            return user.get("last_match", None)
    return None


def update_user_last_match(username, match_stats, filepath=USERS_FILE):
    users = load_users(filepath)
    target_name = username.strip().lower()
    updated = False

    for user in users:
        stored_name = user.get("username", "").strip().lower()
        if stored_name == target_name:
            user["last_match"] = {
                "score": match_stats["score"],
                "elapsed_seconds": match_stats["elapsed_seconds"],
                "dodged_meteors": match_stats["dodged_meteors"],
                "destroyed_meteors": match_stats["destroyed_meteors"],
            }
            updated = True
            break

    if updated:
        save_users(users, filepath)


# limpia todos los usuarios de prueba en memoria y en el archivo JSON
def clear_users(users, filepath=USERS_FILE):
    users.clear()
    save_users(users, filepath)


# - registra un usuario nuevo o inicia sesion si el correo ya existe ---
def submit_user_form(users, username, email, password):
    clean_username = username.strip()
    clean_email = email.strip().lower()

    if not is_valid_email(clean_email):
        return False, False, None, "El formato del correo electronico no es valido."

    if len(password) < 4:
        return False, False, None, "La contraseña debe tener al menos 4 caracteres."

    existing_user = find_user_by_email(users, clean_email)
    if existing_user is not None:
        input_hash = hash_password(password)
        stored_hash = existing_user.get("password_hash", "")
        if input_hash == stored_hash:
            saved_username = existing_user.get("username", clean_username)
            return True, True, saved_username, f"Cuenta encontrada. Sesion iniciada como {saved_username}."
        return False, False, None, "Ese correo ya esta registrado y la contraseña no coincide."

    if len(clean_username) == 0:
        return False, False, None, "El nombre de usuario es obligatorio para crear cuenta."

    if len(clean_username) < 3:
        return False, False, None, "El nombre de usuario debe tener al menos 3 caracteres."

    new_user = {
        "username": clean_username,
        "email": clean_email,
        "password_hash": hash_password(password),
        "last_match": None,
    }
    users.append(new_user)
    save_users(users)
    return True, True, clean_username, "Registro exitoso. Presiona ENTER o clic en Jugar."
# ---  ---


def load_register_background(filepath=REGISTER_BG_PATH):
    if not os.path.exists(filepath):
        return None

    raw_img = pygame.image.load(filepath).convert()
    scaled_img = pygame.transform.scale(raw_img, (WIDTH, HEIGHT))
    return scaled_img


def draw_input_box(screen, font, label, value, rect, is_active, is_password=False):
    label_surface = font.render(label, True, WHITE)
    screen.blit(label_surface, (rect.x, rect.y - 24))

    border_color = YELLOW if is_active else GRAY
    pygame.draw.rect(screen, DARK_GRAY, rect)
    pygame.draw.rect(screen, border_color, rect, 2)

    if is_password:
        display_text = "*" * len(value)
    else:
        display_text = value

    text_surface = font.render(display_text, True, WHITE)
    screen.blit(text_surface, (rect.x + 10, rect.y + (rect.height - text_surface.get_height()) // 2))


def draw_register_screen(
    screen,
    bg_img,
    dim_overlay,
    title_font,
    font,
    small_font,
    username,
    email,
    password,
    active_field,
    fields,
    button_rect,
    clear_button_rect,  # CAMBIO: boton para limpiar usuarios de prueba
    start_button_rect,
    message,
    message_color,
    registered_ok,
):
    if bg_img is not None:
        screen.blit(bg_img, (0, 0))
        screen.blit(dim_overlay, (0, 0))
    else:
        screen.fill(BLACK)

    title = title_font.render("STAR WAR - REGISTRO", True, YELLOW)
    screen.blit(title, title.get_rect(center=(WIDTH // 2, 65)))

    subtitle = small_font.render("Crea tu cuenta o ingresa con tu correo y contraseña", True, WHITE)
    screen.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, 102)))

    draw_input_box(
        screen, font, "Nombre de usuario", username, fields["username"], active_field == "username", False
    )
    draw_input_box(
        screen, font, "Correo electronico", email, fields["email"], active_field == "email", False
    )
    draw_input_box(
        screen, font, "Contraseña", password, fields["password"], active_field == "password", True
    )

    pygame.draw.rect(screen, GREEN, button_rect)
    pygame.draw.rect(screen, WHITE, button_rect, 2)
    btn_text = font.render("Entrar / Registrar", True, BLACK)  # CAMBIO: etiqueta acorde a registro o ingreso
    screen.blit(btn_text, btn_text.get_rect(center=button_rect.center))

    # -dibuja el boton para limpiar usuarios de prueba ---
    pygame.draw.rect(screen, DARK_GRAY, clear_button_rect)
    pygame.draw.rect(screen, GRAY, clear_button_rect, 2)
    clear_text = small_font.render("Limpiar usuarios", True, WHITE)
    screen.blit(clear_text, clear_text.get_rect(center=clear_button_rect.center))
    # --- ---

    if registered_ok:
        pygame.draw.rect(screen, YELLOW, start_button_rect)
        pygame.draw.rect(screen, WHITE, start_button_rect, 2)
        start_text = font.render("Iniciar Juego (ENTER)", True, BLACK)
        screen.blit(start_text, start_text.get_rect(center=start_button_rect.center))

    # -- caja oscura detras del mensaje para mejorar legibilidad sobre la imagen ---
    if message != "":
        msg_surface = small_font.render(message, True, message_color)
        box_w = msg_surface.get_width() + 24
        box_h = msg_surface.get_height() + 12
        msg_box = pygame.Rect(WIDTH // 2 - box_w // 2, 452, box_w, box_h)
        pygame.draw.rect(screen, BLACK, msg_box)
        pygame.draw.rect(screen, GRAY, msg_box, 1)
        screen.blit(msg_surface, msg_surface.get_rect(center=msg_box.center))
    #  ---

    help_text = small_font.render("TAB: cambiar campo | Clic: seleccionar | ENTER: enviar/iniciar", True, WHITE)
    screen.blit(help_text, help_text.get_rect(center=(WIDTH // 2, HEIGHT - 30)))

    pygame.display.flip()


def run_register_form(screen, clock):
    title_font = pygame.font.Font(None, 48)
    font = pygame.font.Font(None, 28)
    small_font = pygame.font.Font(None, 22)

    bg_img = load_register_background()
    dim_overlay = pygame.Surface((WIDTH, HEIGHT))
    dim_overlay.set_alpha(120)
    dim_overlay.fill(BLACK)

    users = load_users()

    field_order = ["username", "email", "password"]
    active_index = 0

    values = {
        "username": "",
        "email": "",
        "password": "",
    }

    box_width = 420
    box_height = 38
    center_x = WIDTH // 2 - box_width // 2

    fields = {
        "username": pygame.Rect(center_x, 170, box_width, box_height),
        "email": pygame.Rect(center_x, 248, box_width, box_height),
        "password": pygame.Rect(center_x, 326, box_width, box_height),
    }

    button_rect = pygame.Rect(WIDTH // 2 - 205, 390, 210, 42)  # CAMBIO: acomodado junto al boton limpiar
    clear_button_rect = pygame.Rect(WIDTH // 2 + 20, 390, 185, 42)  # CAMBIO: rectangulo del boton limpiar
    start_button_rect = pygame.Rect(WIDTH // 2 - 130, 495, 260, 42)

    message = ""
    message_color = WHITE
    registered_ok = False
    current_user = None

    while True:
        clock.tick(60)
        active_field = field_order[active_index]

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    clicked_field = False
                    for i in range(len(field_order)):
                        fname = field_order[i]
                        if fields[fname].collidepoint(event.pos):
                            active_index = i
                            clicked_field = True
                            break

                    if not clicked_field and button_rect.collidepoint(event.pos):
                        ok, can_start, resolved_user, msg = submit_user_form(
                            users, values["username"], values["email"], values["password"]
                        )  # CAMBIO: usa submit_user_form
                        message = msg
                        if ok:
                            message_color = GREEN
                            registered_ok = can_start
                            current_user = resolved_user
                        else:
                            message_color = RED
                            registered_ok = False

                    # -- limpia usuarios al hacer clic en "Limpiar usuarios" ---
                    if not clicked_field and clear_button_rect.collidepoint(event.pos):
                        clear_users(users)
                        registered_ok = False
                        current_user = None
                        message = "Usuarios de prueba eliminados. Ya puedes registrar de nuevo."
                        message_color = YELLOW
                    # --- ---

                    if registered_ok and start_button_rect.collidepoint(event.pos):
                        return current_user

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_TAB:
                    active_index = (active_index + 1) % len(field_order)
                elif event.key == pygame.K_BACKSPACE:
                    current_text = values[active_field]
                    values[active_field] = current_text[:-1]
                elif event.key == pygame.K_RETURN:
                    if registered_ok:
                        return current_user
                    ok, can_start, resolved_user, msg = submit_user_form(
                        users, values["username"], values["email"], values["password"]
                    )  # usa submit_user_form
                    message = msg
                    if ok:
                        message_color = GREEN
                        registered_ok = can_start
                        current_user = resolved_user
                    else:
                        message_color = RED
                        registered_ok = False
                else:
                    if event.unicode and event.unicode.isprintable():
                        if len(values[active_field]) < 40:
                            values[active_field] += event.unicode

        draw_register_screen(
            screen,
            bg_img,
            dim_overlay,
            title_font,
            font,
            small_font,
            values["username"],
            values["email"],
            values["password"],
            active_field,
            fields,
            button_rect,
            clear_button_rect,  # pasa el boton limpiar al dibujado
            start_button_rect,
            message,
            message_color,
            registered_ok,
        )