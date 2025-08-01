# Example file showing a basic pygame "game loop"
from random import randrange
import pygame
import torch
from Board import Board
from Events import Events
from tetrisNN import TetrisNN

# pygame setup
pygame.init()
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN | pygame.NOFRAME)
clock = pygame.time.Clock()
running = True

agents = [] # 
curAgent = 0 #current agent displayed
board = Board(pygame, *screen.get_size())

events = Events(pygame, board)

AI_MOVE_EVENT = pygame.USEREVENT + 3  # Unique event ID

# region UI components
# Slider settings
SLIDER_VALUES = [10, 30, 60, 200, 500]
slider_index = 2  # Default to 60
slider_rect = pygame.Rect(50, 50, 250, 10)
slider_knob_rect = pygame.Rect(900 + slider_index * 60, 95, 10, 20)
slider_dragging = False

# Number input box settings
number_input_rect = pygame.Rect(40, 120, 80, 32)
number_input_active = False
number_input_value = "1"
number_input_font = pygame.font.Font(None, 32)

def draw_slider(screen, index):
    pygame.draw.rect(screen, (180,180,180), slider_rect)
    for i, val in enumerate(SLIDER_VALUES):
        x = slider_rect.x + i * 60
        pygame.draw.circle(screen, (255,255,255), (x, slider_rect.y+5), 8)
        label = pygame.font.Font(None, 24).render(str(val), True, (255,255,255))
        screen.blit(label, (x-12, slider_rect.y+20))
    knob_x = slider_rect.x + index * 60
    pygame.draw.rect(screen, (255,0,0), (knob_x-5, slider_rect.y-5, 10, 20))

def draw_number_input(screen, value, active):
    pygame.draw.rect(screen, (255,255,255), number_input_rect, 2)
    color = (200, 200, 255) if active else (180, 180, 180)
    pygame.draw.rect(screen, color, number_input_rect)
    label = number_input_font.render(value, True, (0,0,0))
    screen.blit(label, (number_input_rect.x+5, number_input_rect.y+5))
    prompt = pygame.font.Font(None, 24).render("Number (1-10):", True, (255,255,255))
    screen.blit(prompt, (number_input_rect.x, number_input_rect.y-22))

# endregion 
while running:
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        # region AI settings UI
        if event.type == pygame.MOUSEBUTTONDOWN:
            if slider_rect.collidepoint(event.pos):
                slider_dragging = True
            if number_input_rect.collidepoint(event.pos):
                number_input_active = True
            else:
                number_input_active = False

        if event.type == pygame.MOUSEBUTTONUP:
            slider_dragging = False

        if event.type == pygame.MOUSEMOTION and slider_dragging:
            rel_x = event.pos[0] - slider_rect.x
            idx = min(max(int(rel_x / 60), 0), len(SLIDER_VALUES)-1)
            slider_index = idx

        if event.type == pygame.KEYDOWN:
            # Handle number input box
            if number_input_active:
                if event.key == pygame.K_BACKSPACE:
                    number_input_value = number_input_value[:-1]
                elif event.key == pygame.K_RETURN:
                    number_input_active = False
                elif event.unicode.isdigit():
                    if len(number_input_value) < 3:
                        number_input_value += event.unicode
                # Clamp value between 1 and 100
                try:
                    val = int(number_input_value) if number_input_value else 1
                    if val < 1:
                        number_input_value = "1"
                    elif val > 10:
                        number_input_value = "10"
                except ValueError:
                    number_input_value = "1"

        # endregion
                
            if not events.start and event.key == pygame.K_p:
                events.start = True
                events.update_timers()
                board.initialize_piece(True)
                
            if not events.start and event.key == pygame.K_o:
                events.start = True
                events.AI_setting = True
                events.AI_tick = SLIDER_VALUES[slider_index]  # Use slider value

                events.update_timers()
                board.initialize_piece(True)
                model = TetrisNN(202, 4)
                pygame.time.set_timer(AI_MOVE_EVENT, events.AI_tick)  # Trigger every 250 ms (0.25s)

            if events.start:
                if event.key == pygame.K_s:
                    board.move_down()
                
                if event.key == pygame.K_d:
                    board.move_horizontal(1)
                
                if event.key == pygame.K_a:
                    board.move_horizontal(-1)

                if event.key == pygame.K_e:
                    board.rotate(False)

                if event.key == pygame.K_q:
                    board.rotate(True)

                if event.key == pygame.K_SPACE:
                    board.drop()
                    events.handle_lock_piece()

            if event.key == pygame.K_r:
                # Reset game state
                board = Board(pygame, *screen.get_size())
                events = Events(pygame, board)
                model = None
                slider_index = 2  # Reset slider to default (60)
                number_input_value = "1"
                number_input_active = False
                pygame.time.set_timer(AI_MOVE_EVENT, 0)  # Stop AI timer

        if events.start and event.type == AI_MOVE_EVENT:
            state = model.get_game_state(board.get_board(), board.cur_piece[0][2], board.next_piece[0][2])

            with torch.no_grad():
                action_scores = model(state)

            action = torch.argmax(action_scores).item()
            
            if action == 0:
                board.drop()
                events.handle_lock_piece()

            if action == 1:
                board.move_horizontal(1)
    
            if action == 2:
                board.move_horizontal(-1)

            if action == 3:
                board.rotate(False)

        else:
            events.handle_events(event)
    


    # fill the screen with a color to wipe away anything from last frame
    screen.fill("black")

    # RENDER YOUR GAME HERE
    board.draw_game(events.start, screen)
    events.update_text(screen)
    draw_slider(screen, slider_index)
    draw_number_input(screen, number_input_value, number_input_active)

    # flip() the display to put your work on screen
    pygame.display.flip()

    clock.tick(120)  # limits FPS to 120

pygame.quit()