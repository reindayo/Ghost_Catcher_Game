"""Ghost Catcher - Webcam-based AR Ghost Catching Game

Milestone 7: Polish and Optimization
Final polished version with enhanced visuals and effects.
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
from game.effects import ParticleSystem, GhostTrail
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
    pygame.display.set_caption("Ghost Catcher 👻")
    
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 32)
    small_font = pygame.font.Font(None, 24)
    large_font = pygame.font.Font(None, 72)
    title_font = pygame.font.Font(None, 96)
    
    # Game manager
    game_manager = GameManager(
        config.WINDOW_WIDTH,
        config.WINDOW_HEIGHT,
        game_duration=config.GAME_DURATION,
        collection_target=10,
        initial_ghosts=5,
        max_ghosts=8
    )
    
    # Visual effects
    particle_system = ParticleSystem()
    ghost_trails = {}  # ghost_id -> GhostTrail
    
    running = True
    fullscreen = False
    show_debug = False  # Start with debug off for cleaner look
    
    print("\n" + "="*50)
    print("👻 GHOST CATCHER - Ready to Play! 👻")
    print("="*50)
    print("\nControls:")
    print("  SPACE - Start Game")
    print("  P - Pause/Resume")
    print("  R - Restart")
    print("  ESC - Exit")
    print("  F11 - Toggle Fullscreen")
    print("  F3  - Toggle Debug Info")
    print("\nHand Gestures:")
    print("  👌 Pinch - Grab Ghost")
    print("  ✊ Hold - Carry Ghost")
    print("  ✋ Release - Drop in Container")
    print("\n🎯 Goal: Collect 10 ghosts in 60 seconds!")
    print("="*50 + "\n")
    
    last_time = pygame.time.get_ticks()
    fps_history = []
    
    # Track previous hand states for effects
    prev_hand_states = {}
    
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
                        particle_system.clear()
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
                        particle_system.clear()
                        ghost_trails.clear()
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
                    particle_system.clear()
                    ghost_trails.clear()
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
                prev_state = prev_hand_states.get(hand.hand_id, "open")
                
                # Check for pinch to grab
                if hand.gesture_state in ("pinching", "holding"):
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
                                    # Emit grab effect
                                    particle_system.emit_grab_effect(hand_x, hand_y)
                                    # Create trail for this ghost
                                    if ghost.ghost_id not in ghost_trails:
                                        ghost_trails[ghost.ghost_id] = GhostTrail()
                                    break
                    
                    # Update ghost position and trail if holding
                    if grabbed_ghost:
                        grabbed_ghost.x = hand_x
                        grabbed_ghost.y = hand_y
                        
                        # Update trail
                        if grabbed_ghost.ghost_id in ghost_trails:
                            ghost_trails[grabbed_ghost.ghost_id].add_point(hand_x, hand_y)
                
                # Check for release
                elif hand.gesture_state in ("released", "open"):
                    # Find ghost owned by this hand
                    for ghost in game_manager.ghosts:
                        if ghost.is_owned() and ghost.owned_by_hand_id == hand.hand_id:
                            # Try to collect
                            success = game_manager.collect_ghost(ghost)
                            
                            if success:
                                # Emit collection effect
                                particle_system.emit_collection_effect(int(ghost.x), int(ghost.y))
                            
                            # Clear trail
                            if ghost.ghost_id in ghost_trails:
                                ghost_trails[ghost.ghost_id].clear()
                                del ghost_trails[ghost.ghost_id]
                            break
                
                # Update previous state
                prev_hand_states[hand.hand_id] = hand.gesture_state
            
            # Update game state
            game_manager.update(delta_time)
            
            # Update particle system
            particle_system.update(delta_time)
            
            # Clean up trails for dead ghosts
            ghost_trails = {gid: trail for gid, trail in ghost_trails.items() 
                          if any(g.ghost_id == gid and g.alive for g in game_manager.ghosts)}
        
        # Mirror debug frame for display
        debug_frame = cv2.flip(debug_frame, 1)
        frame_rgb = cv2.cvtColor(debug_frame, cv2.COLOR_BGR2RGB)
        frame_surface = pygame.surfarray.make_surface(frame_rgb.swapaxes(0, 1))
        scaled_surface = pygame.transform.scale(frame_surface, window_size)
        
        # Draw to screen
        screen.blit(scaled_surface, (0, 0))
        
        # Draw game elements
        if game_manager.state != GameState.MENU:
            # Draw ghost trails
            for ghost in game_manager.ghosts:
                if ghost.is_owned() and ghost.ghost_id in ghost_trails:
                    ghost_trails[ghost.ghost_id].draw(screen, ghost.color)
            
            # Draw container
            game_manager.container.draw(screen)
            
            # Draw ghosts
            for ghost in game_manager.ghosts:
                draw_ghost(screen, ghost)
            
            # Draw particle effects
            particle_system.draw(screen)
            
            # Draw hand cursors with enhanced visuals
            for hand in detected_hands:
                if hand.cursor_position:
                    # Check if hand is holding a ghost
                    holding_ghost = any(
                        g.is_owned() and g.owned_by_hand_id == hand.hand_id 
                        for g in game_manager.ghosts
                    )
                    
                    # Choose color and style
                    if hand.gesture_state in ("pinching", "holding"):
                        base_color = (0, 220, 100) if hand.side == HandSide.LEFT else (220, 50, 50)
                        # Filled circle with pulse
                        import math
                        pulse = abs(math.sin(current_time * 0.005)) * 3 + 17
                        pygame.draw.circle(screen, base_color, hand.cursor_position, int(pulse))
                        pygame.draw.circle(screen, (255, 255, 255), hand.cursor_position, 10)
                        
                        if holding_ghost:
                            # Golden ring when holding
                            pygame.draw.circle(screen, (255, 215, 0), hand.cursor_position, 28, 3)
                            pygame.draw.circle(screen, (255, 255, 100), hand.cursor_position, 25, 2)
                    else:
                        # Open hand - outline
                        base_color = (100, 255, 100) if hand.side == HandSide.LEFT else (255, 100, 100)
                        pygame.draw.circle(screen, base_color, hand.cursor_position, 15, 3)
                        pygame.draw.circle(screen, (255, 255, 255), hand.cursor_position, 5)
            
            # Draw HUD
            if game_manager.state == GameState.PLAYING or game_manager.state == GameState.PAUSED:
                # Score with enhanced styling
                score_text = font.render(f"Score: {game_manager.score}/10", True, (255, 255, 255))
                score_bg = score_text.get_rect(topleft=(20, 20))
                score_bg.inflate_ip(20, 10)
                
                # Draw shadow
                shadow_bg = score_bg.copy()
                shadow_bg.x += 2
                shadow_bg.y += 2
                pygame.draw.rect(screen, (0, 0, 0, 100), shadow_bg, border_radius=8)
                
                # Draw background
                pygame.draw.rect(screen, (20, 20, 60, 200), score_bg, border_radius=8)
                pygame.draw.rect(screen, (100, 150, 255), score_bg, 2, border_radius=8)
                screen.blit(score_text, (20, 20))
                
                # Timer with color coding
                remaining = game_manager.get_remaining_time()
                if remaining < 10:
                    timer_color = (255, 100, 100)  # Red
                elif remaining < 30:
                    timer_color = (255, 255, 100)  # Yellow
                else:
                    timer_color = (255, 255, 255)  # White
                
                timer_text = font.render(f"Time: {remaining}s", True, timer_color)
                timer_pos = (window_size[0] - 170, 20)
                timer_bg = timer_text.get_rect(topleft=timer_pos)
                timer_bg.inflate_ip(20, 10)
                
                # Draw shadow
                shadow_bg = timer_bg.copy()
                shadow_bg.x += 2
                shadow_bg.y += 2
                pygame.draw.rect(screen, (0, 0, 0, 100), shadow_bg, border_radius=8)
                
                # Draw background
                pygame.draw.rect(screen, (20, 20, 60, 200), timer_bg, border_radius=8)
                pygame.draw.rect(screen, (100, 150, 255), timer_bg, 2, border_radius=8)
                screen.blit(timer_text, timer_pos)
                
                # Pause indicator
                if game_manager.state == GameState.PAUSED:
                    pause_text = large_font.render("⏸ PAUSED", True, (255, 255, 100))
                    pause_rect = pause_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2))
                    
                    # Semi-transparent background
                    bg_surf = pygame.Surface((pause_rect.width + 40, pause_rect.height + 20), pygame.SRCALPHA)
                    bg_surf.fill((0, 0, 0, 180))
                    screen.blit(bg_surf, (pause_rect.x - 20, pause_rect.y - 10))
                    
                    screen.blit(pause_text, pause_rect)
            
            # Victory/Game Over screens with enhanced visuals
            if game_manager.state == GameState.VICTORY:
                overlay = pygame.Surface(window_size, pygame.SRCALPHA)
                overlay.fill((0, 50, 0, 180))
                screen.blit(overlay, (0, 0))
                
                victory_text = title_font.render("🎉 VICTORY! 🎉", True, (100, 255, 100))
                victory_rect = victory_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2 - 80))
                
                # Text shadow
                shadow_text = title_font.render("🎉 VICTORY! 🎉", True, (0, 100, 0))
                shadow_rect = victory_rect.copy()
                shadow_rect.x += 4
                shadow_rect.y += 4
                screen.blit(shadow_text, shadow_rect)
                screen.blit(victory_text, victory_rect)
                
                score_text = large_font.render(f"Score: {game_manager.score}", True, (255, 255, 255))
                score_rect = score_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2 + 20))
                screen.blit(score_text, score_rect)
                
                restart_text = font.render("Press SPACE to play again", True, (200, 255, 200))
                restart_rect = restart_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2 + 100))
                screen.blit(restart_text, restart_rect)
                
            elif game_manager.state == GameState.GAME_OVER:
                overlay = pygame.Surface(window_size, pygame.SRCALPHA)
                overlay.fill((50, 0, 0, 180))
                screen.blit(overlay, (0, 0))
                
                gameover_text = title_font.render("⏰ TIME'S UP!", True, (255, 100, 100))
                gameover_rect = gameover_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2 - 80))
                
                # Text shadow
                shadow_text = title_font.render("⏰ TIME'S UP!", True, (100, 0, 0))
                shadow_rect = gameover_rect.copy()
                shadow_rect.x += 4
                shadow_rect.y += 4
                screen.blit(shadow_text, shadow_rect)
                screen.blit(gameover_text, gameover_rect)
                
                score_text = large_font.render(f"Score: {game_manager.score}/10", True, (255, 255, 255))
                score_rect = score_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2 + 20))
                screen.blit(score_text, score_rect)
                
                restart_text = font.render("Press SPACE to try again", True, (255, 200, 200))
                restart_rect = restart_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2 + 100))
                screen.blit(restart_text, restart_rect)
        else:
            # Enhanced menu
            overlay = pygame.Surface(window_size, pygame.SRCALPHA)
            overlay.fill((0, 0, 30, 200))
            screen.blit(overlay, (0, 0))
            
            title_text = title_font.render("👻 GHOST CATCHER 👻", True, (255, 255, 255))
            title_rect = title_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2 - 120))
            
            # Title shadow
            shadow_text = title_font.render("👻 GHOST CATCHER 👻", True, (100, 100, 100))
            shadow_rect = title_rect.copy()
            shadow_rect.x += 3
            shadow_rect.y += 3
            screen.blit(shadow_text, shadow_rect)
            screen.blit(title_text, title_rect)
            
            start_text = large_font.render("Press SPACE to Start", True, (200, 255, 200))
            start_rect = start_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2))
            
            # Pulsing effect
            import math
            pulse = abs(math.sin(current_time * 0.003))
            alpha = int(150 + pulse * 105)
            start_surf = pygame.Surface(start_text.get_size(), pygame.SRCALPHA)
            start_surf.blit(start_text, (0, 0))
            start_surf.set_alpha(alpha)
            screen.blit(start_surf, start_rect)
            
            info_text = font.render("Collect 10 ghosts in 60 seconds!", True, (200, 200, 255))
            info_rect = info_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2 + 70))
            screen.blit(info_text, info_rect)
            
            gesture_text = small_font.render("👌 Pinch to grab • ✊ Hold to carry • ✋ Release in container", True, (180, 180, 220))
            gesture_rect = gesture_text.get_rect(center=(window_size[0] // 2, window_size[1] // 2 + 120))
            screen.blit(gesture_text, gesture_rect)
        
        # Debug info (cleaner design)
        if show_debug and game_manager.state != GameState.MENU:
            current_fps = clock.get_fps()
            fps_history.append(current_fps)
            if len(fps_history) > 30:
                fps_history.pop(0)
            avg_fps = sum(fps_history) / len(fps_history) if fps_history else 0
            
            debug_lines = [
                f"FPS: {avg_fps:.1f}",
                f"Hands: {len(detected_hands)}",
                f"Ghosts: {len(game_manager.ghosts)}",
                "",
            ]
            
            # Hand info
            for hand in detected_hands:
                if hand.is_visible:
                    side = "L" if hand.side == HandSide.LEFT else "R"
                    holding = "✓" if any(g.is_owned() and g.owned_by_hand_id == hand.hand_id for g in game_manager.ghosts) else " "
                    debug_lines.append(f"{side}: {hand.gesture_state[:4].upper()} [{holding}]")
            
            # Draw debug panel
            panel_height = len(debug_lines) * 20 + 20
            panel_surf = pygame.Surface((200, panel_height), pygame.SRCALPHA)
            panel_surf.fill((0, 0, 0, 160))
            pygame.draw.rect(panel_surf, (100, 150, 255), (0, 0, 200, panel_height), 2)
            screen.blit(panel_surf, (10, window_size[1] - panel_height - 10))
            
            y_offset = window_size[1] - panel_height
            for line in debug_lines:
                if line:
                    text = small_font.render(line, True, (150, 255, 150))
                    screen.blit(text, (20, y_offset))
                y_offset += 20
        
        # Update display
        pygame.display.flip()
        clock.tick(config.FPS)
    
    # Cleanup
    print("\n" + "="*50)
    print("👻 Thanks for playing Ghost Catcher! 👻")
    print("="*50 + "\n")
    tracker.close()
    camera.release()
    pygame.quit()
    return 0


if __name__ == "__main__":
    sys.exit(main())
