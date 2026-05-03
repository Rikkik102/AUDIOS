import tensorflow as tf
import tensorflow_hub as hub
import librosa
import numpy as np
from moviepy import VideoFileClip


class SoundAI:

    def __init__(self):

        print("Loading SoundAI model...")
        self.model = hub.load("https://tfhub.dev/google/yamnet/1")

        # Load labels
        class_map_path = self.model.class_map_path().numpy()
        self.labels = []

        with open(class_map_path) as f:
            for line in f:
                parts = line.strip().split(",")
                self.labels.append(parts[-1])

        print("SoundAI ready.")

    def extract_audio(self, video_path):

        audio_file = "../temp_audio.wav"

        clip = VideoFileClip(video_path)

        # Check if video has audio
        if clip.audio is None:
            print("No audio track found.")
            return None

        clip.audio.write_audiofile(audio_file)

        return audio_file


    def get_sound_detections(
        self,
        video_path,
        threshold=0.3
    ):

        audio_file = self.extract_audio(video_path)

        if audio_file is None:
            return []

        waveform, sr = librosa.load(audio_file, sr=16000)

        scores, embeddings, spectrogram = self.model(waveform)

        scores = scores.numpy()

        frame_length = 0.48

        detections = []

        for i, frame in enumerate(scores):

            label_index = np.argmax(frame)
            confidence = frame[label_index]

            if confidence > threshold:

                detections.append({

                    "type": "audio",
                    "label": self.labels[label_index],
                    "start": i * frame_length,
                    "end": i * frame_length
                })

        return self.merge_segments(detections)


    def merge_segments(self, detections):

        if not detections:
            return []

        merged = []

        current = detections[0]

        for d in detections[1:]:

            if (
                d["label"] == current["label"]
                and d["start"] - current["end"] < 1.0
            ):

                current["end"] = d["end"]

            else:

                merged.append(current)
                current = d

        merged.append(current)

        return merged