import ctypes
import time
import os
from pathlib import Path

import cv2
import numpy as np

from utils.game_logic import HandCricketGame
from utils.finger_counter import fingers_up
from utils.gesture_mapper import map_gesture_to_runs
from utils.hand_detector import HandDetector

CAMERA_INDEX = 0
DEFAULT_WIDTH = 1280
DEFAULT_HEIGHT = 720
WINDOW_NAME = "Hand Cricket"




def get_screen_size():
    try:
        user32 = ctypes.windll.user32
        return user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
    except Exception:
        return DEFAULT_WIDTH, DEFAULT_HEIGHT


def open_camera(index=CAMERA_INDEX, width=DEFAULT_WIDTH, height=DEFAULT_HEIGHT):
    cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
    if not cap.isOpened():
        return None

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
    return cap


def main():
    game = HandCricketGame()
    screen_width, screen_height = get_screen_size()
    cap = open_camera(width=screen_width, height=screen_height)
    detector = HandDetector()
    if cap is None:
        print("Error: Cannot access webcam. Try another camera index or check your camera settings.")
        return

    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW_NAME, screen_width, screen_height)
    cv2.moveWindow(WINDOW_NAME, 0, 0)

    # Optional stadium background image (place an image at assets/stadium.jpg)
    stadium_img = None
    stadium_path = Path("assets") / "stadium.jpg"
    if stadium_path.exists():
        try:
            img = cv2.imread(str(stadium_path))
            if img is not None:
                stadium_img = cv2.resize(img, (screen_width, screen_height), interpolation=cv2.INTER_LINEAR)
        except Exception:
            stadium_img = None

    last_computer_run = None
    gesture_value = None

    # Gesture cooldown to avoid rapid repeated plays
    last_play_time = 0.0
    cooldown = 1.5

    try:
        while True:
            success, frame = cap.read()
            if not success or frame is None:
                print("Error: Failed to grab frame from the camera.")
                break

            frame = cv2.flip(frame, 1)
            frame = cv2.resize(frame, (screen_width, screen_height), interpolation=cv2.INTER_LINEAR)

            # Get annotated frame from detector (may draw landmarks)
            annotated = detector.detect_hands(frame)

            if detector.last_detection_result is not None:
                finger_states = fingers_up(detector.last_detection_result)
                gesture_value = map_gesture_to_runs(finger_states)
                gesture_text = f"Gesture: {gesture_value}"
            else:
                gesture_value = None
                gesture_text = "Show your hand to read gesture"

            # Build display frame: stadium background if available, otherwise blurred webcam
            if stadium_img is not None:
                display_frame = cv2.addWeighted(stadium_img, 0.6, annotated, 0.4, 0)
            else:
                blurred = cv2.GaussianBlur(frame, (21, 21), 0)
                display_frame = cv2.addWeighted(blurred, 0.7, annotated, 0.3, 0)

            # Scoreboard panel (top-left)
            panel_w, panel_h = 360, 140
            panel_x, panel_y = 10, 10
            overlay = display_frame.copy()
            cv2.rectangle(overlay, (panel_x, panel_y), (panel_x + panel_w, panel_y + panel_h), (0, 0, 0), -1)
            alpha = 0.5
            cv2.addWeighted(overlay, alpha, display_frame, 1 - alpha, 0, display_frame)

            # Scoreboard text inside panel
            text_x = panel_x + 15
            line_y = panel_y + 30
            cv2.putText(display_frame, "SCOREBOARD", (text_x, line_y), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2, cv2.LINE_AA)
            line_y += 30
            cv2.putText(display_frame, f"Player Score : {game.player_score}", (text_x, line_y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2, cv2.LINE_AA)
            line_y += 25
            cv2.putText(display_frame, f"Computer     : {game.computer_score}", (text_x, line_y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2, cv2.LINE_AA)
            line_y += 25
            cv2.putText(display_frame, f"Innings      : {game.innings}", (text_x, line_y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2, cv2.LINE_AA)

            if game.target is not None:
                cv2.putText(display_frame, f"Target       : {game.target}", (text_x, line_y + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2, cv2.LINE_AA)

            # On-screen controls and status
            cv2.putText(display_frame, gesture_text, (20, screen_height - 120), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0) if gesture_value is not None else (0, 255, 255), 2, cv2.LINE_AA)
            if last_computer_run is not None:
                cv2.putText(display_frame, f"Computer: {last_computer_run}", (20, screen_height - 90), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 100, 100), 2, cv2.LINE_AA)

            if game.game_over:
                winner_text = f"Winner: {game.winner}" if game.winner else "Game over"
                cv2.putText(display_frame, winner_text, (20, screen_height - 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 2, cv2.LINE_AA)
                cv2.putText(display_frame, "Press R to restart.", (20, screen_height - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2, cv2.LINE_AA)
            else:
                cv2.putText(display_frame, "Press S to bowl | Press R to reset | Press Q to quit", (20, screen_height - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2, cv2.LINE_AA)

            cv2.imshow(WINDOW_NAME, display_frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            if key == ord('s') or key == ord('S'):
                current_time = time.time()
                if gesture_value is None:
                    print("No gesture detected. Show your hand clearly.")
                elif game.game_over:
                    print("Game is over. Press R to restart.")
                elif current_time - last_play_time > cooldown:
                    game.play_turn(gesture_value)
                    last_computer_run = game.computer_run
                    last_play_time = current_time
                    print(f"Player run: {gesture_value}, Computer run: {last_computer_run}, Player score: {game.player_score}, Computer score: {game.computer_score}, Innings: {game.innings}")
                else:
                    remaining = cooldown - (current_time - last_play_time)
                    print(f"Cooldown: wait {remaining:.1f}s")
            if key == ord('r') or key == ord('R'):
                game.reset()
                last_computer_run = None
                print("Game reset.")
    finally:
        cap.release()
        if hasattr(detector, 'close'):
            detector.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()