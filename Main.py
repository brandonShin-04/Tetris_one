# Example file showing a basic pygame "game loop"
from random import randrange
import pygame
from Board import Board
from Events import Events

# pygame setup
pygame.init()
screen = pygame.display.set_mode((1200, 675))
clock = pygame.time.Clock()
running = True

board = Board(pygame, screen)

events = Events(pygame, board, screen)



while running:
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_p:
                events.start = True
                events.update_timers()
                piece_index = randrange(7)
                board.initialize_piece(piece_index)

            if events.start:
                if event.key == pygame.K_s:
                    board.move_down()
                
                if event.key == pygame.K_d:
                    board.move_horizontal(1)
                
                if event.key == pygame.K_a:
                    board.move_horizontal(-1)

                if event.key == pygame.K_e:
                    board.rotate(True)

                if event.key == pygame.K_q:
                    board.rotate(False)

                if event.key == pygame.K_SPACE:
                    board.drop()
                    events.handle_lock_piece()
        else:
            events.handle_events(event)

    # fill the screen with a color to wipe away anything from last frame
    screen.fill("black")

    # RENDER YOUR GAME HERE
    board.draw_game(events.start)
    events.update_text()

    # flip() the display to put your work on screen
    pygame.display.flip()

    clock.tick(60)  # limits FPS to 60

pygame.quit()