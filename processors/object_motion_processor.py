import cv2


class ObjectMotionAI:


    def detect_object_motion(self, video_path, detections):

        cap = cv2.VideoCapture(video_path)

        fps = cap.get(cv2.CAP_PROP_FPS)

        object_motion = []

        prev_frames = {}

        frame_count = 0


        while cap.isOpened():

            ret, frame = cap.read()

            if not ret:
                break


            timestamp = round(frame_count / fps, 2)


            for d in detections:

                if abs(d["time"] - timestamp) < 0.5:

                    label = d["label"]

                    x1,y1,x2,y2 = map(int,d["box"])

                    region = frame[y1:y2,x1:x2]

                    gray = cv2.cvtColor(region,cv2.COLOR_BGR2GRAY)

                    key = f"{label}_{x1}_{y1}"

                    if key in prev_frames:

                        prev = prev_frames[key]

                        gray_resized = cv2.resize(

                            gray,

                            (prev.shape[1], prev.shape[0])

                        )

                        diff = cv2.absdiff(

                            prev,

                            gray_resized

                        )

                        motion = diff.mean()

                        if motion > 8:

                            object_motion.append({

                                "label":label,

                                "time":timestamp,

                                "motion":motion

                            })


                    prev_frames[key] = gray


            frame_count +=1


        cap.release()

        return object_motion