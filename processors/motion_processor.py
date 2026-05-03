import cv2


class MotionAI:

    def get_motion_events(self, video_path, sample_rate=2, motion_threshold=10):

        cap = cv2.VideoCapture(video_path)

        fps = cap.get(cv2.CAP_PROP_FPS)

        prev_frame = None

        motion_events = []

        frame_count = 0

        while cap.isOpened():

            ret, frame = cap.read()

            if not ret:
                break

            if frame_count % int(fps / sample_rate) == 0:

                timestamp = round(frame_count / fps, 2)

                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

                if prev_frame is not None:

                    diff = cv2.absdiff(prev_frame, gray)

                    motion_amount = diff.mean()

                    if motion_amount > motion_threshold:

                        motion_events.append({

                            "type": "motion",
                            "time": timestamp,
                            "strength": motion_amount

                        })

                prev_frame = gray

            frame_count += 1

        cap.release()

        return motion_events