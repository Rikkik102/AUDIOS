import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision


class PoseMotionAI:
    def __init__(self, model_path='models/pose_landmarker_lite.task'):
        # Initialize the modern Pose Landmarker
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.PoseLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO
        )
        self.landmarker = vision.PoseLandmarker.create_from_options(options)

    def detect_pose_motion(self, video_path):
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        results_list = []
        frame_count = 0

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            frame_count += 1
            if frame_count % 10 != 0:
                continue

            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # MediaPipe Tasks requires an "Image" object
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

            # Calculate timestamp in ms (required for VIDEO mode)
            timestamp_ms = int((frame_count / fps) * 1000)

            # Perform detection
            detection_result = self.landmarker.detect_for_video(mp_image, timestamp_ms)

            if detection_result.pose_landmarks:
                results_list.append({
                    "type": "pose",
                    "label": "human_movement",
                    "frame": frame_count,
                    "landmarks": len(detection_result.pose_landmarks[0])  # 33 points
                })

        cap.release()
        return results_list