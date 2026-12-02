"""Ghost Catcher - Webcam-based AR Ghost Catching Game

Milestone 5: Pickup and Collection
Integrates hand tracking with game mechanics for pinch-to-grab gameplay.
"""

import pygame
import sys
import cv2
import numpy as np
import os
from camera import CameraService
from tracking import HandTracker, HandSide, GestureState
from game import GameManager, GameState
from game.ghost_renderer import draw_ghost
import config


def main():
    """Main application entry point."""
    
    # Initialize camera
    print("Initializing camera...")
    camera = CameraService(
        camera_id=0,
        width=config.CAMERA_WIDTH,
        height=config.CAMERA_HEIGHT
    )
    
    if not camera.initialize():
        print("Failed to initialize camera. Please check your webcam connection.")
        return 1
    
    # Initialize hand tracker
    print("Initializing hand tracker...")
    model_path = os.path.join(config.MODELS_DIR, "hand_landmarker.task")
    
    if not os.path.exists(model_path):
        print(f"Error: Hand landmarker model not found at: {model_path}")
        print("Please ensure hand_landmarker.task is in the assets/models/ directory")
        camera.release()
        return 1
    
    tracker = HandTracker(model_path)
    
    if not tracker.initialize():
        print("Failed to initialize hand tracker")
        camera.release()
        return 1
    
    # Initialize Pygame
    print("Initializing Pygame...")
    pygame.init()
    
    # Create window
    screen = pygame.display.set_mode(
        (config.WINDOW_WIDTH, config.WINDOW_HEIGHT),
        pygame.RESIZABLE
    )
    pygame.display.set_caption("Ghost Catcher - Milestone 5: Pickup and Collection")
    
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
    
    print("\nMilestone 5: Pickup and Collection")
    print("\nControls:")
    print("  SPACE - Start Game")
    print("  P - Pause/Resume")
    print("  R - Restart")
    print("  ESC - Exit")
    print("  F11 - Toggle Fullscreen")
    print("  F3  - Toggle Debug Info")
    print("\nHand Gestures:")
    print("  Pinch - Grab Ghost (thumb + index finger)")
    print("  Hold Pinch - Carry Ghost")
    print("  Release - Drop Ghost in Container")
    print("\nGoal: Collect 10 ghosts in 60 seconds!\n")
    
    last_time = pygame.time.get_ticks()
    fps_history = []
    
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
                        
            elif event.type == pygame.VIDEORESIZE:
                if not fullscreen:
                    screen = pygame.display.set_mode(
                        (event.w, event.h),
                        pygame.RESIZABLE
                    )
        
        # Read camera frame
        success, mirrored_frame = camera.read_frame()
        
        if not success or mirrored_frame is None:
            print("Warning: Failed to read camera frame")
            continue
        
        # Un-mirror for MediaPipe processing
        unmirrored_frame = cv2.flip(mirrored_frame, 1)
        
        # Get window size
        window_size = screen.get_size()
        
        # Process hands
        detected_hands, debug_frame = tracker.process_frame(
            unmirrored_frame,
            window_size[0],
            window_size[1]
        )
        
        # Update game
        if game_manager.state == GameState.PLAYING:
            # Process hand interactions with ghosts
            for hand in detected_hands:
                if not hand.cursor_position:
                    continue
                
                hand_x, hand_y = hand.cursor_position
                
                # Check for pinch to grab
                if hand.gesture_state == "pinching" or hand.gesture_state == "holding":
                    # Look for ghost to grab
                    grabbed_ghost = None
                    
                    # First check if hand already owns a ghost
                    for ghost in game_manager.ghosts:
                        if ghost.is_owned() and ghost.owned_by_hand_id == hand.hand_id:
                            grabbed_ghost = ghost
                            break
                    
                    # If not holding, try to grab nearby ghost
                    if grabbed_ghost is None and hand.gesture_state == "pinching":
                        for ghost in game_manager.ghosts:
                            if ghost.alive and not ghost.is_owned():
                                if ghost.is_near(hand_x, hand_y, threshold=config.CATCH_DISTANCE):
                                    ghost.set_owner(hand.hand_id)
                                    grabbed_ghost = ghost
                                    break
                    
                    # Update ghost position if holding
                    if grabbed_ghost:
                        grabbed_ghost.x = hand_x
                        grabbed_ghost.y = hand_y
                
                # Check for release
                elif hand.gesture_state == "released" or hand.gesture_state == "open":
                    # Find ghost owned by this hand
                    for ghost in game_manager.ghosts:
                        if ghost.is_owned() and ghost.owned_by_hand_id == hand.hand_id:
                            # Try to collect
                            game_manager.collect_ghost(ghost)
                            break
            
            # Update game state
            game_manager.update(delta_time)
        
        # Mirror debug frame for display
        debug_frame = cv2.flip(debug_frame, 1)
        frame_rgb = cv2.cvtColor(debug_frame, cv2.COLOR_BGR2RGB)
        frame_surface = pygame.surfarray.make_surface(frame_rgb.swapaxes(0, 1))
        scaled_surface = pygame.transform.scale(frame_surface, window_size)
        
        # Draw to screen
        screen.blit(scaled_surface, (0, 0))
        
        # Draw game elements
        if game_manager.state != GameState.MENU:
            # Draw container
            game_manager.container.draw(screen)
            
            # Draw ghosts
            for ghost in game_manager.ghosts:
                draw_ghost(screen, ghost)
            
            # Draw hand cursors
            for hand in detected_hands:
                if hand.cursor_position:
                    # Check if hand is holding a ghost
                    holding_ghost = any(
                        g.is_owned() and g.owned_by_hand_id == hand.hand_id 
                        for g in game_manager.ghosts
                    )
                    
                    # Choose color and style
                    if hand.gesture_state in ("pinching", "holding"):
                        base_color = (0, 200, 0) if hand.side == HandSide.LEFT else (200, 0, 0)
                        pygame.draw.circle(screen, base_color, hand.cursor_position, 20)
                        pygame.draw.circle(screen, (255, 255, 255), hand.cursor_position, 10)
                        if holding_ghost:
                            pygame.draw.circle(screen, (255, 255, 0), hand.cursor_position, 25, 3)
                    else:
                        base_color = (0, 255, 0) if hand.side == HandSide.LEFT else (255, 0, 0)
                        pygame.draw.circle(screen, base_color, hand.cursor_position, 15, 3)
                        pygame.draw.circle(screen, (255, 255, 255), hand.cursor_position, 5)
            
            # Draw HUD
            if game_manager.state == GameState.PLAYING or game_manager.state == GameState.PAUSED:
                # Score
                score_text = font.render(f"Score: {game_manager.score}/10", True, (255, 255, 255))
                score_bg = score_text.get_rect(topleft=(20, 20))
                score_bg.inflate_ip(20, 10)
                pygame.draw.rect(screen, (0, 0, 0, 180), score_bg)
                screen.blit(score_text, (20, 20))
                
                # Timer
                remaining = game_manager.get_remaining_time()
                timer_color = (255, 100, 100) if remaining < 10 else (255, 255, 255)
                timer_text = font.render(f"Time: {remaining}s", True, timer_color)
                timer_pos = (window_size[0] - 150, 20)
                timer_bg = timer_text.get_rect(topleft=timer_pos)
                timer_bg.inflate_ip(20, 10)
                pygame.draw.rect(screen, (0, 0, 0, 180), timer_bg)
                screen.blit(timer_text, timer_pos)
                
                # Pause indicator
                if game_manager.state == GameState.PAUSED:
                    pause_text = large_font.render("PAUSED", True, (255, 255, 100))
                    pause_rect = pause_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2))
                    screen.blit(pause_text, pause_rect)
            
            # Draw victory/game over
            if game_manager.state == GameState.VICTORY:
                overlay = pygame.Surface(window_size, pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 180))
                screen.blit(overlay, (0, 0))
                
                victory_text = large_font.render("VICTORY!", True, (100, 255, 100))
                victory_rect = victory_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2 - 50))
                screen.blit(victory_text, victory_rect)
                
                score_text = font.render(f"Final Score: {game_manager.score}", True, (255, 255, 255))
                score_rect = score_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2 + 20))
                screen.blit(score_text, score_rect)
                
                restart_text = small_font.render("Press SPACE to play again", True, (200, 200, 200))
                restart_rect = restart_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2 + 70))
                screen.blit(restart_text, restart_rect)
                
            elif game_manager.state == GameState.GAME_OVER:
                overlay = pygame.Surface(window_size, pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 180))
                screen.blit(overlay, (0, 0))
                
                gameover_text = large_font.render("TIME'S UP!", True, (255, 100, 100))
                gameover_rect = gameover_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2 - 50))
                screen.blit(gameover_text, gameover_rect)
                
                score_text = font.render(f"Final Score: {game_manager.score}", True, (255, 255, 255))
                score_rect = score_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2 + 20))
                screen.blit(score_text, score_rect)
                
                restart_text = small_font.render("Press SPACE to try again", True, (200, 200, 200))
                restart_rect = restart_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2 + 70))
                screen.blit(restart_text, restart_rect)
        else:
            # Draw menu over camera feed
            overlay = pygame.Surface(window_size, pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            
            title_text = large_font.render("GHOST CATCHER", True, (255, 255, 255))
            title_rect = title_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2 - 100))
            screen.blit(title_text, title_rect)
            
            start_text = font.render("Press SPACE to Start", True, (200, 255, 200))
            start_rect = start_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2))
            screen.blit(start_text, start_rect)
            
            info_text = small_font.render("Collect 10 ghosts in 60 seconds!", True, (200, 200, 200))
            info_rect = info_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2 + 50))
            screen.blit(info_text, info_rect)
            
            gesture_text = small_font.render("Pinch to grab • Hold to carry • Release in container", True, (200, 200, 200))
            gesture_rect = gesture_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2 + 100))
            screen.blit(gesture_text, gesture_rect)
        
        # Draw debug info
        if show_debug and game_manager.state != GameState.MENU:
            current_fps = clock.get_fps()
            fps_history.append(current_fps)
            if len(fps_history) > 30:
                fps_history.pop(0)
            avg_fps = sum(fps_history) / len(fps_history) if fps_history else 0
            
            debug_lines = [
                f"FPS: {avg_fps:.1f}",
                f"Hands: {len(detected_hands)}",
                f"State: {game_manager.state.value.upper()}",
                f"Ghosts: {len(game_manager.ghosts)}",
                f"Active: {len(game_manager.get_active_ghosts())}",
                "",
            ]
            
            # Hand info
            for hand in detected_hands:
                if hand.is_visible:
                    side = "L" if hand.side == HandSide.LEFT else "R"
                    holding = "✓" if any(g.is_owned() and g.owned_by_hand_id == hand.hand_id for g in game_manager.ghosts) else " "
                    debug_lines.append(f"{side}: {hand.gesture_state.upper()} [{holding}]")
            
            debug_lines.append("")
            debug_lines.append("F3 - Toggle Debug")
            
            y_offset = window_size[1] - len(debug_lines) * 25 - 20
            for line in debug_lines:
                if line:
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
    tracker.close()
    camera.release()
    pygame.quit()
    return 0


if __name__ == "__main__":
    sys.exit(main())
