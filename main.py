from processors.vision_processor import VisionAI
from processors.object_motion_processor import ObjectMotionAI
from processors.pose_motion_processor import PoseMotionAI
from generate_sound_suggestions import generate_sound_suggestions
from utils import generate_clean_timeline
from engine import render_video   # <-- ADD THIS
import json


def run_detection_pipeline(video_file, output_video="final_output.mp4"):

    # 1. Vision detection
    vision = VisionAI()
    raw_detections = vision.get_raw_detections(video_file)

    # 2. Clean timeline
    clean_timeline = generate_clean_timeline(raw_detections)

    # 3. Motion processors
    object_motion_ai = ObjectMotionAI()
    pose_ai = PoseMotionAI()

    pose_results = pose_ai.detect_pose_motion(video_file)

    object_motion = object_motion_ai.detect_object_motion(
        video_file,
        raw_detections
    )

    # 4. Combine results
    final_output = {
        "objects": clean_timeline,
        "object_motion": object_motion,
        "pose_motion": pose_results
    }

    # 5. Generate sound suggestions
    sound_suggestions = generate_sound_suggestions(final_output)

    print("\n--- SOUND SUGGESTIONS ---")
    print(json.dumps(sound_suggestions, indent=4))

    # 6. RENDER FINAL VIDEO  <-- ADD THIS
    render_video(video_file, sound_suggestions, output_video)

    print(f"\n--- FINAL VIDEO CREATED: {output_video} ---")

    return final_output


if __name__ == "__main__":
    results = run_detection_pipeline("videos/Elazar_Torres.MOV")