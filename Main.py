# Example file showing a basic pygame "game loop"
from random import randrange
import pygame
import torch
from Board import Board
from Events import Events
from tetrisNN import TetrisNN

# pygame setup
pygame.init()
screen = pygame.display.set_mode((1200, 675))
clock = pygame.time.Clock()
running = True

board = Board(pygame, screen)


events = Events(pygame, board, screen)

tickRate = 60

AI_MOVE_EVENT = pygame.USEREVENT + 3  # Unique event ID





while running:
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if event.type == pygame.KEYDOWN:
            if not events.start and event.key == pygame.K_p:
                events.start = True
                
            
            if not events.start and event.key == pygame.K_o:
                events.start = True
                events.update_timers()
                board.initialize_piece(True)
                model = TetrisNN(202, 4)
                pygame.time.set_timer(AI_MOVE_EVENT, 250)  # Trigger every 250 ms (0.25s)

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
    board.draw_game(events.start)
    events.update_text()

    # flip() the display to put your work on screen
    pygame.display.flip()

    clock.tick(120)  # limits FPS to 120

pygame.quit()