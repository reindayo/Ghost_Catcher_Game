"""Ghost Catcher - Webcam-based AR Ghost Catching Game

Milestone 4: Game Environment (Mouse Simulation Mode)
Displays game environment with mouse control for testing without hand tracking.
"""

import pygame
import sys
from game import GameManager, GameState
from game.ghost_renderer import draw_ghost
import config


def main():
    """Main application entry point for Milestone 4."""
    
    # Initialize Pygame
    print("Initializing Pygame...")
    pygame.init()
    
    # Create window
    screen = pygame.display.set_mode(
        (config.WINDOW_WIDTH, config.WINDOW_HEIGHT),
        pygame.RESIZABLE
    )
    pygame.display.set_caption("Ghost Catcher - Milestone 4: Game Environment (Mouse Mode)")
    
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 32)
    small_font = pygame.font.Font(None, 24)
    large_font = pygame.font.Font(None, 72)
    
    # Game manager
    game_manager = GameManager(
        config.WINDOW_WIDTH,
        config.WINDOW_HEIGHT,
        game_duration=config.GAME_DURATION,
        collection_target=10,
        initial_ghosts=5,
        max_ghosts=8
    )
    
    running = True
    fullscreen = False
    show_debug = True
    
    # Mouse simulation state
    mouse_holding_ghost = None
    
    print("\nMilestone 4: Game Environment (Mouse Simulation)")
    print("\nControls:")
    print("  SPACE - Start Game")
    print("  P - Pause/Resume")
    print("  R - Restart")
    print("  ESC - Exit")
    print("  F11 - Toggle Fullscreen")
    print("  F3  - Toggle Debug Info")
    print("\nMouse Controls:")
    print("  Left Click - Grab/Release Ghost")
    print("  Drag - Move Ghost to Container")
    print("\nGoal: Collect 10 ghosts in 60 seconds!\n")
    
    last_time = pygame.time.get_ticks()
    
    # Main loop
    while running:
        current_time = pygame.time.get_ticks()
        delta_time = (current_time - last_time) / 1000.0
        last_time = current_time
        
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    if game_manager.state == GameState.MENU:
                        game_manager.start_game()
                    elif game_manager.is_game_over():
                        game_manager = GameManager(
                            config.WINDOW_WIDTH,
                            config.WINDOW_HEIGHT,
                            game_duration=config.GAME_DURATION,
                            collection_target=10,
                            initial_ghosts=5,
                            max_ghosts=8
                        )
                        game_manager.start_game()
                elif event.key == pygame.K_p:
                    if game_manager.state == GameState.PLAYING:
                        game_manager.pause_game()
                    elif game_manager.state == GameState.PAUSED:
                        game_manager.resume_game()
                elif event.key == pygame.K_r:
                    game_manager = GameManager(
                        config.WINDOW_WIDTH,
                        config.WINDOW_HEIGHT,
                        game_duration=config.GAME_DURATION,
                        collection_target=10,
                        initial_ghosts=5,
                        max_ghosts=8
                    )
                elif event.key == pygame.K_F11:
                    fullscreen = not fullscreen
                    if fullscreen:
                        screen = pygame.display.set_mode(
                            (config.WINDOW_WIDTH, config.WINDOW_HEIGHT),
                            pygame.FULLSCREEN
                        )
                    else:
                        screen = pygame.display.set_mode(
                            (config.WINDOW_WIDTH, config.WINDOW_HEIGHT),
                            pygame.RESIZABLE
                        )
                elif event.key == pygame.K_F3:
                    show_debug = not show_debug
                    
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    mouse_pos = pygame.mouse.get_pos()
                    
                    if mouse_holding_ghost is None:
                        # Try to grab a ghost
                        for ghost in game_manager.ghosts:
                            if ghost.alive and not ghost.is_owned():
                                if ghost.is_near(mouse_pos[0], mouse_pos[1], threshold=ghost.size):
                                    ghost.set_owner(999)  # Mouse hand ID
                                    mouse_holding_ghost = ghost
                                    break
                    else:
                        # Try to release ghost
                        ghost = mouse_holding_ghost
                        game_manager.collect_ghost(ghost)
                        mouse_holding_ghost = None
                        
            elif event.type == pygame.VIDEORESIZE:
                if not fullscreen:
                    screen = pygame.display.set_mode(
                        (event.w, event.h),
                        pygame.RESIZABLE
                    )
        
        # Update game
        if game_manager.state == GameState.PLAYING:
            game_manager.update(delta_time)
            
            # Update mouse-held ghost position
            if mouse_holding_ghost and mouse_holding_ghost.alive:
                mouse_pos = pygame.mouse.get_pos()
                mouse_holding_ghost.x = mouse_pos[0]
                mouse_holding_ghost.y = mouse_pos[1]
        
        # Clear screen
        screen.fill((20, 20, 40))  # Dark blue background
        
        # Draw game elements
        if game_manager.state != GameState.MENU:
            # Draw container
            game_manager.container.draw(screen)
            
            # Draw ghosts
            for ghost in game_manager.ghosts:
                draw_ghost(screen, ghost)
            
            # Draw HUD
            if game_manager.state == GameState.PLAYING or game_manager.state == GameState.PAUSED:
                # Score
                score_text = font.render(f"Score: {game_manager.score}/10", True, (255, 255, 255))
                screen.blit(score_text, (20, 20))
                
                # Timer
                remaining = game_manager.get_remaining_time()
                timer_color = (255, 100, 100) if remaining < 10 else (255, 255, 255)
                timer_text = font.render(f"Time: {remaining}s", True, timer_color)
                screen.blit(timer_text, (config.WINDOW_WIDTH - 150, 20))
                
                # Pause indicator
                if game_manager.state == GameState.PAUSED:
                    pause_text = large_font.render("PAUSED", True, (255, 255, 100))
                    pause_rect = pause_text.get_rect(center=(config.WINDOW_WIDTH // 2, config.WINDOW_HEIGHT // 2))
                    screen.blit(pause_text, pause_rect)
            
            # Draw victory/game over
            if game_manager.state == GameState.VICTORY:
                victory_text = large_font.render("VICTORY!", True, (100, 255, 100))
                victory_rect = victory_text.get_rect(center=(config.WINDOW_WIDTH // 2, config.WINDOW_HEIGHT // 2 - 50))
                screen.blit(victory_text, victory_rect)
                
                score_text = font.render(f"Final Score: {game_manager.score}", True, (255, 255, 255))
                score_rect = score_text.get_rect(center=(config.WINDOW_WIDTH // 2, config.WINDOW_HEIGHT // 2 + 20))
                screen.blit(score_text, score_rect)
                
                restart_text = small_font.render("Press SPACE to play again", True, (200, 200, 200))
                restart_rect = restart_text.get_rect(center=(config.WINDOW_WIDTH // 2, config.WINDOW_HEIGHT // 2 + 70))
                screen.blit(restart_text, restart_rect)
                
            elif game_manager.state == GameState.GAME_OVER:
                gameover_text = large_font.render("TIME'S UP!", True, (255, 100, 100))
                gameover_rect = gameover_text.get_rect(center=(config.WINDOW_WIDTH // 2, config.WINDOW_HEIGHT // 2 - 50))
                screen.blit(gameover_text, gameover_rect)
                
                score_text = font.render(f"Final Score: {game_manager.score}", True, (255, 255, 255))
                score_rect = score_text.get_rect(center=(config.WINDOW_WIDTH // 2, config.WINDOW_HEIGHT // 2 + 20))
                screen.blit(score_text, score_rect)
                
                restart_text = small_font.render("Press SPACE to try again", True, (200, 200, 200))
                restart_rect = restart_text.get_rect(center=(config.WINDOW_WIDTH // 2, config.WINDOW_HEIGHT // 2 + 70))
                screen.blit(restart_text, restart_rect)
        else:
            # Draw menu
            title_text = large_font.render("GHOST CATCHER", True, (255, 255, 255))
            title_rect = title_text.get_rect(center=(config.WINDOW_WIDTH // 2, config.WINDOW_HEIGHT // 2 - 100))
            screen.blit(title_text, title_rect)
            
            start_text = font.render("Press SPACE to Start", True, (200, 255, 200))
            start_rect = start_text.get_rect(center=(config.WINDOW_WIDTH // 2, config.WINDOW_HEIGHT // 2))
            screen.blit(start_text, start_rect)
            
            info_text = small_font.render("Collect 10 ghosts in 60 seconds!", True, (200, 200, 200))
            info_rect = info_text.get_rect(center=(config.WINDOW_WIDTH // 2, config.WINDOW_HEIGHT // 2 + 50))
            screen.blit(info_text, info_rect)
            
            mouse_text = small_font.render("Mouse Mode: Click to grab/release ghosts", True, (200, 200, 200))
            mouse_rect = mouse_text.get_rect(center=(config.WINDOW_WIDTH // 2, config.WINDOW_HEIGHT // 2 + 100))
            screen.blit(mouse_text, mouse_rect)
        
        # Draw debug info
        if show_debug and game_manager.state != GameState.MENU:
            debug_lines = [
                f"FPS: {clock.get_fps():.1f}",
                f"State: {game_manager.state.value.upper()}",
                f"Ghosts: {len(game_manager.ghosts)}",
                f"Active: {len(game_manager.get_active_ghosts())}",
                f"Holding: {'Yes' if mouse_holding_ghost else 'No'}",
                "",
                "F3 - Toggle Debug"
            ]
            
            y_offset = config.WINDOW_HEIGHT - 200
            for line in debug_lines:
                text = small_font.render(line, True, (100, 255, 100))
                bg_rect = text.get_rect(topleft=(10, y_offset))
                bg_rect.inflate_ip(10, 4)
                pygame.draw.rect(screen, (0, 0, 0, 180), bg_rect)
                screen.blit(text, (10, y_offset))
                y_offset += 25
        
        # Update display
        pygame.display.flip()
        clock.tick(config.FPS)
    
    # Cleanup
    print("\nShutting down...")
    pygame.quit()
    return 0


if __name__ == "__main__":
    sys.exit(main())
