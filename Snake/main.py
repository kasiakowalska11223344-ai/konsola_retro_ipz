"""Entry point for the Snake arcade game."""

import pygame

from arcade_api import ArcadeApiClient, CreditApiError
from board import draw_board
from fonts import load_game_font
from food import draw_food, spawn_food
from leaderboard import (
    load_leaderboard,
    qualifies_for_leaderboard,
    save_score,
)
from settings import FPS, KEY_DIRECTIONS, WINDOW_WIDTH, WINDOW_HEIGHT
from snake import Snake
from sounds import SoundEffects
from ui import (
    draw_credit_notice,
    draw_game_over,
    draw_initials_entry,
    draw_leaderboard_result,
    draw_quit_confirmation,
    draw_save_prompt,
    show_score,
)

QUIT_KEYS = (pygame.K_ESCAPE, pygame.K_RETURN)
CONFIRM_KEY = pygame.K_SPACE
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def fit_viewport(display_size, canvas_size):
    """Return a centered viewport that preserves the game's aspect ratio."""
    display_width, display_height = display_size
    canvas_width, canvas_height = canvas_size

    if display_width * canvas_height <= display_height * canvas_width:
        width = display_width
        height = max(1, width * canvas_height // canvas_width)
    else:
        height = display_height
        width = max(1, height * canvas_width // canvas_height)

    return (
        (display_width - width) // 2,
        (display_height - height) // 2,
        width,
        height,
    )


def present_frame(screen):
    """Scale the logical game canvas onto the actual fullscreen display."""
    display = pygame.display.get_surface()
    if display is None:
        return

    viewport = pygame.Rect(fit_viewport(display.get_size(), screen.get_size()))

    # Black letterbox/pillarbox bars on monitors with a different aspect ratio.
    display.fill((0, 0, 0))

    if viewport.size == screen.get_size():
        display.blit(screen, viewport.topleft)
    else:
        # Nearest-neighbor scaling preserves the pixel-art style. Scale directly
        # into the display region to avoid allocating a large surface every frame.
        pygame.transform.scale(screen, viewport.size, display.subsurface(viewport))

    pygame.display.flip()


def confirm_quit(screen, title_font, body_font, clock):
    """Pause the current screen and ask for confirmation before exiting.

    Return True only for a confirmed exit or an operating-system close event.
    Returning False restores the underlying screen without changing its state.
    """
    background = screen.copy()
    selection = "NO"

    while True:
        clock.tick(FPS)
        screen.blit(background, (0, 0))
        draw_quit_confirmation(
            screen, selection, title_font, body_font
        )
        present_frame(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return True
            if event.type != pygame.KEYDOWN:
                continue

            if event.key in QUIT_KEYS:
                # Pressing the quit button again cancels, never confirms.
                screen.blit(background, (0, 0))
                present_frame(screen)
                return False

            if event.key == CONFIRM_KEY:
                if selection == "YES":
                    return True
                screen.blit(background, (0, 0))
                present_frame(screen)
                return False

            direction = KEY_DIRECTIONS.get(event.key)
            if direction == "LEFT":
                selection = "YES"
            elif direction == "RIGHT":
                selection = "NO"


def wait_for_game_over(screen, score, message, title_font, body_font, clock):
    """Show the result for two seconds, excluding time in the quit dialog."""
    start_time = pygame.time.get_ticks()

    while pygame.time.get_ticks() - start_time < 2000:
        clock.tick(FPS)
        draw_game_over(screen, score, message, title_font, body_font)
        present_frame(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN and event.key in QUIT_KEYS:
                pause_started = pygame.time.get_ticks()
                if confirm_quit(screen, title_font, body_font, clock):
                    return False
                # The result screen timer also pauses while the dialog is open.
                start_time += pygame.time.get_ticks() - pause_started
                break

    return True


def ask_to_save_score(screen, entries, score, qualifies, title_font, body_font, clock):
    """Let the player choose YES or NO with the joystick, then confirm with SPACE."""
    selection = "YES"

    while True:
        clock.tick(FPS)
        draw_save_prompt(
            screen, entries, score, selection, qualifies, title_font, body_font
        )
        present_frame(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"
            if event.type != pygame.KEYDOWN:
                continue

            if event.key in QUIT_KEYS:
                if confirm_quit(screen, title_font, body_font, clock):
                    return "QUIT"
                # Ignore remaining events from the batch that opened the dialog.
                break

            if event.key == CONFIRM_KEY:
                return selection

            direction = KEY_DIRECTIONS.get(event.key)
            if direction in ("LEFT", "RIGHT"):
                selection = "NO" if selection == "YES" else "YES"


def enter_initials(screen, entries, score, title_font, body_font, clock):
    """Use joystick directions to select three letters; SPACE saves them."""
    initials = ["A", "A", "A"]
    selected_index = 0

    while True:
        clock.tick(FPS)
        draw_initials_entry(
            screen,
            entries,
            score,
            initials,
            selected_index,
            title_font,
            body_font,
        )
        present_frame(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type != pygame.KEYDOWN:
                continue

            if event.key in QUIT_KEYS:
                if confirm_quit(screen, title_font, body_font, clock):
                    return None
                break

            if event.key == CONFIRM_KEY:
                return "".join(initials)

            direction = KEY_DIRECTIONS.get(event.key)
            if direction == "LEFT":
                selected_index = max(0, selected_index - 1)
            elif direction == "RIGHT":
                selected_index = min(2, selected_index + 1)
            elif direction == "UP":
                current = ALPHABET.index(initials[selected_index])
                initials[selected_index] = ALPHABET[(current + 1) % len(ALPHABET)]
            elif direction == "DOWN":
                current = ALPHABET.index(initials[selected_index])
                initials[selected_index] = ALPHABET[(current - 1) % len(ALPHABET)]


def choose_next_round(screen, entries, heading, title_font, body_font, clock, arcade_api):
    """Show final scores and offer another attempt only with a spare credit."""
    credits = None
    next_refresh = 0

    while True:
        clock.tick(FPS)
        now = pygame.time.get_ticks()
        if now >= next_refresh:
            try:
                credits = arcade_api.get_credits()
            except CreditApiError:
                credits = None
            # Refresh only on this static menu, not during gameplay.
            next_refresh = pygame.time.get_ticks() + 1000

        draw_leaderboard_result(
            screen, entries, heading, title_font, body_font,
            credits=credits, free_play=not arcade_api.enabled,
        )
        present_frame(screen)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type != pygame.KEYDOWN:
                continue
            # Red exits directly: the round is already over.
            if event.key in QUIT_KEYS:
                return False
            if event.key == CONFIRM_KEY and (
                    not arcade_api.enabled or (credits is not None and credits > 0)
            ):
                # The next round still requires an authoritative successful POST.
                return True


def run_round(screen, clock, sound_effects, score_font, title_font, body_font):
    """Run one round and return (score, end_message, quit_requested)."""
    snake = Snake(sound_effects)
    food_position = spawn_food(snake.body)
    score = 0

    # Draw the starting board before accepting input so the quit dialog
    # always has a complete game frame behind it, even before the first move.
    draw_board(screen)
    snake.draw(screen)
    draw_food(screen, food_position)
    show_score(screen, score, score_font)
    present_frame(screen)

    while True:
        delta_time = min(clock.tick(FPS) / 1000.0, 0.1)

        dialog_opened = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return score, None, True

            if event.type == pygame.KEYDOWN:
                # BUTTON_1_2 (RETURN) or ESC opens the quit dialog.
                if event.key in QUIT_KEYS:
                    if confirm_quit(
                            screen, title_font, body_font, clock
                    ):
                        return score, None, True
                    dialog_opened = True
                    break

                # Joystick/keyboard directions are handled by the Snake class.
                if event.key in KEY_DIRECTIONS:
                    snake.request_direction(KEY_DIRECTIONS[event.key])

        # Do not advance the snake or its collision timers on the frame
        # that opened a dialog. The next frame gets a fresh delta_time.
        if dialog_opened:
            clock.tick()
            continue

        ate_food, end_message = snake.update(delta_time, food_position)
        if end_message is not None:
            return score, end_message, False

        if ate_food:
            score += 10
            sound_effects.play_eat_fruit()
            food_position = spawn_food(snake.body)

            if food_position is None:
                return score, "You Win!", False

        draw_board(screen)
        snake.draw(screen)
        draw_food(screen, food_position)
        show_score(screen, score, score_font)
        present_frame(screen)


def wait_for_credit_notice(screen, title_font, body_font, clock, heading, detail):
    """No paid round is allowed after a refused or uncertain credit request."""
    while True:
        clock.tick(FPS)
        draw_credit_notice(screen, heading, detail, title_font, body_font)
        present_frame(screen)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN and (
                    event.key in QUIT_KEYS or event.key == CONFIRM_KEY
            ):
                return


def main():
    pygame.init()
    pygame.display.set_caption("Snake")

    score_font = load_game_font(16)
    title_font = load_game_font(18)
    body_font = load_game_font(12)

    # Use the monitor's native desktop resolution for the real display.
    pygame.display.set_mode((0, 0), pygame.FULLSCREEN)

    # All game logic and UI still use the fixed 1280 x 720 coordinate system.
    # The canvas is scaled only when a completed frame is presented.
    screen = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT)).convert()
    pygame.mouse.set_visible(False)

    clock = pygame.time.Clock()
    sound_effects = SoundEffects()
    arcade_api = ArcadeApiClient()
    running = True

    try:
        # Each iteration purchases one attempt before gameplay starts.
        # Death and quitting do not send a second debit.
        while running:
            try:
                authorized = arcade_api.start_session()
            except CreditApiError as error:
                print(f"Arcade credit error: {error}")
                wait_for_credit_notice(
                    screen, title_font, body_font, clock,
                    "CREDIT API ERROR", "PAYMENT NOT VERIFIED. CHECK WITH OPERATOR."
                )
                return

            if not authorized:
                wait_for_credit_notice(
                    screen, title_font, body_font, clock,
                    "CREDIT NOT AVAILABLE", "INSERT A TOKEN AT THE LAUNCHER."
                )
                return

            score, end_message, quit_requested = run_round(
                screen, clock, sound_effects, score_font, title_font, body_font
            )

            arcade_api.finish_round()

            if quit_requested:
                break

            if end_message is None:
                break

            if end_message == "Game Over!":
                sound_effects.play_game_over()

            if not wait_for_game_over(
                    screen, score, end_message, title_font, body_font, clock
            ):
                break

            entries = load_leaderboard()
            qualifies = qualifies_for_leaderboard(score, entries)

            choice = ask_to_save_score(
                screen,
                entries,
                score,
                qualifies,
                title_font,
                body_font,
                clock,
            )
            if choice == "QUIT":
                break

            heading = "SCORE NOT SAVED"

            if choice == "YES":
                if qualifies:
                    initials = enter_initials(
                        screen,
                        entries,
                        score,
                        title_font,
                        body_font,
                        clock,
                    )
                    if initials is None:
                        break

                    try:
                        saved, entries = save_score(initials, score)
                        heading = "SCORE SAVED!" if saved else "SCORE NOT SAVED"
                    except OSError as error:
                        print(f"Could not save leaderboard: {error}")
                        heading = "SAVE FAILED"
                else:
                    heading = "SCORE DID NOT QUALIFY"

            # Saving or declining does not spend any credits. A deliberate blue
            # button press on the final screen can start a separately paid round.
            running = choose_next_round(
                screen, entries, heading, title_font, body_font, clock, arcade_api
            )

    finally:
        pygame.mouse.set_visible(True)
        pygame.quit()


if __name__ == "__main__":
    main()
