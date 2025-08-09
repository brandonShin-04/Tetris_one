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
                board.initialize_piece(True)

            if events.start:
                if event.key == pygame.K_s:
                    board.move_down(board.cur_piece)
                
                if event.key == pygame.K_d:
                    board.move_horizontal(board.cur_piece, 1)
                
                if event.key == pygame.K_a:
                    board.move_horizontal(board.cur_piece, -1)

                if event.key == pygame.K_e:
                    board.rotate(board.cur_piece, False, True)

                if event.key == pygame.K_q:
                    board.rotate(board.cur_piece, True, True)

                if event.key == pygame.K_SPACE:
                    board.drop(board.cur_piece)
                    events.handle_lock_piece()
        else:
            events.handle_events(event)

    # fill the screen with a c¡olor to wipe away anything from last frame
    screen.fill("black")

    # RENDER YOUR GAME HERE
    board.draw_game(events.start)
    events.update_text()

    # flip() the display to put your work on screen
    pygame.display.flip()

    clock.tick(60)  # limits FPS to 60

pygame.quit()