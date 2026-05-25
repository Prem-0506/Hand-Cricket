import time
import urllib.request
from pathlib import Path

import cv2

try:
    from mediapipe.tasks.python import vision
    from mediapipe.tasks.python.core.base_options import BaseOptions
    from mediapipe.tasks.python.vision.core import image as mp_image
    MEDIAPIPE_AVAILABLE = True
except Exception as e:
    MEDIAPIPE_AVAILABLE = False
    _MP_ERROR = e

MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
MODEL_FILENAME = "hand_landmarker.task"


def get_model_path() -> Path:
    repo_root = Path(__file__).resolve().parents[1]
    model_dir = repo_root / "models"
    model_dir.mkdir(parents=True, exist_ok=True)
    return model_dir / MODEL_FILENAME


def download_model(model_path: Path) -> None:
    if model_path.exists():
        return

    print(f"Downloading MediaPipe hand landmarker model to {model_path}...")
    urllib.request.urlretrieve(MODEL_URL, model_path)
    print("Model download complete.")


class HandDetector:
    def __init__(self):
        self.enabled = False
        self.detector = None
        self.mp_drawing = None
        self.mp_drawing_styles = None
        self.hand_connections = None
        self.last_detection_result = None

        if not MEDIAPIPE_AVAILABLE:
            print(f"Warning: MediaPipe Tasks API unavailable ({_MP_ERROR}). Hand detection disabled.")
            return

        try:
            model_path = get_model_path()
            download_model(model_path)

            base_options = BaseOptions(model_asset_path=str(model_path))
            options = vision.HandLandmarkerOptions(
                base_options=base_options,
                running_mode=vision.RunningMode.VIDEO,
                num_hands=1,
                min_hand_detection_confidence=0.7,
                min_hand_presence_confidence=0.5,
                min_tracking_confidence=0.5,
            )

            self.detector = vision.HandLandmarker.create_from_options(options)
            self.mp_drawing = vision.drawing_utils
            self.mp_drawing_styles = vision.drawing_styles
            self.hand_connections = vision.HandLandmarksConnections.HAND_CONNECTIONS
            self.enabled = True
        except Exception as e:
            print(f"Warning: MediaPipe hand detector initialization failed: {e}")
            self.enabled = False

    def detect_hands(self, frame):
        self.last_detection_result = None
        if not self.enabled or frame is None:
            return frame

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image_obj = mp_image.Image(image_format=mp_image.ImageFormat.SRGB, data=rgb_frame)
        timestamp_ms = int(time.time() * 1000)

        try:
            detection_result = self.detector.detect_for_video(mp_image_obj, timestamp_ms)
        except Exception:
            return frame

        self.last_detection_result = detection_result
        if not detection_result.hand_landmarks:
            return frame

        annotated_frame = frame.copy()
        for hand_landmarks in detection_result.hand_landmarks:
            self.mp_drawing.draw_landmarks(
                annotated_frame,
                hand_landmarks,
                self.hand_connections,
                self.mp_drawing_styles.get_default_hand_landmarks_style(),
                self.mp_drawing_styles.get_default_hand_connections_style(),
            )

        return annotated_frame

    def close(self):
        if self.detector is not None:
            self.detector.close()
