# Example file showing a basic pygame "game loop"
from random import randrange
import pygame
import torch
from AIAgent import AIAgent
from Board import Board
from Events import Events
from tetrisNN import TetrisNN

# pygame setup
pygame.init()
screen = pygame.display.set_mode((1200, 675))
clock = pygame.time.Clock()
running = True

agents, curAgent, AI_mode = [], 0, False 

#player params
board, events, playerMode = None, None, False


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
number_input_value = "5"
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
        
        # region AI settings UI events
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
            
            #region real player settings
            if not events and event.key == pygame.K_p:
                board = Board(pygame, *screen.get_size())  
                events = Events(pygame, board)

                board.initialize_piece(True)
                events.start = True
                events.update_timers()

                playerMode = True

            if playerMode and events.start:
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
            
            #endregion 
            
            if not events and event.key == pygame.K_o:
                #create n agents
                for i in range(int(number_input_value)):
                    agents.append(AIAgent(pygame, *screen.get_size(), i+1, 0, SLIDER_VALUES[slider_index]))

                pygame.time.set_timer(AI_MOVE_EVENT, SLIDER_VALUES[slider_index] + 50)
                AI_mode = True
            
            if AI_mode and event.key == pygame.K_RIGHT:
                curAgent = (curAgent + 1) % len(agents)


            if event.key == pygame.K_r:
                # Reset entire main state
                agents.clear()
                curAgent = 0
                AI_mode = False
                board, events, playerMode = None, None, False
                model = None
                slider_index = 2
                number_input_value = "1"
                number_input_active = False
                pygame.time.set_timer(AI_MOVE_EVENT, 0)
                # Optionally, clear the screen immediately
                screen.fill("black")
                pygame.display.flip()
                continue  # Skip further processing for this event

        if event.type == AI_MOVE_EVENT:
            i = 0
            for agent in agents:
                i += agent.step()
            
            if i == len(agents):
                pass
                
            
        else:
            if events:
                events.handle_events(event)
            
            if AI_mode:
                for agent in agents:
                    agent.handle_events(event)
    


    # fill the screen with a color to wipe away anything from last frame
    screen.fill("black")

    # RENDER YOUR GAME HERE
    if playerMode:
        board.draw_game(events.start, screen)
        events.update_text(screen)
    elif AI_mode:
        agents[curAgent].render(screen)
    else:
        draw_slider(screen, slider_index)
        draw_number_input(screen, number_input_value, number_input_active)

    # flip() the display to put your work on screen
    pygame.display.flip()

    clock.tick(120)  # limits FPS to 120

pygame.quit()