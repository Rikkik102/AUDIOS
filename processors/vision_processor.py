import cv2
from ultralytics import YOLO


class VisionAI:
    def __init__(self, model_name='yolov8m.pt'):
        """
        model_name:
        'yolov8n.pt' (Nano) - Fastest, least accurate.
        'yolov8m.pt' (Medium) - Great balance, much better at small objects.
        'yolov8x.pt' (Extra Large) - Most accurate, but very slow on CPUs.
        Category	Examples of Detectable Objects
Vehicles	Bicycle, car, motorcycle, airplane, bus, train, truck, boat
Animals	Bird, cat, dog, horse, sheep, cow, elephant, bear, zebra, giraffe
Indoor Items	Chair, couch, potted plant, bed, dining table, toilet, tv, laptop, mouse, remote, keyboard, cell phone, microwave, oven, toaster, sink, refrigerator
Kitchenware	Bottle, wine glass, cup, fork, knife, spoon, bowl
Personal	Backpack, umbrella, handbag, tie, suitcase, toothbrush
Sports	Frisbee, skis, snowboard, sports ball, kite, baseball bat, skateboard, surfboard, tennis racket
        """
        self.model = YOLO(model_name)

        # Access all 80 names directly from the model metadata
        self.all_supported_classes = list(self.model.names.values())

        # Default target_labels to EVERYTHING if not specified
        self.target_labels = None

    def list_available_classes(self):
        """Prints all 80 objects the AI can recognize."""
        print(f"--- AI can detect {len(self.all_supported_classes)} objects ---")
        print(", ".join(self.all_supported_classes))

    def get_raw_detections(self, video_path, sample_rate=2, confidence_threshold=0.3, filter_list=None):
        """
        filter_list: If you pass ['dog', 'cat'], it will only return those.
                     If None, it returns everything it finds.
        """
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        raw_hits = []
        frame_count = 0

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret: break

            if frame_count % int(fps / sample_rate) == 0:
                timestamp = round(frame_count / fps, 2)
                results = self.model(frame, verbose=False)

                for r in results:
                    for box in r.boxes:
                        label = self.model.names[int(box.cls)]
                        conf = float(box.conf)

                        # Logic: If we have a filter, check it. Otherwise, accept all 80 classes.
                        if conf > confidence_threshold:
                            if filter_list is None or label in filter_list:
                                raw_hits.append({

                                    "label": label,

                                    "time": timestamp,

                                    "box": [

                                        float(box.xyxy[0][0]),
                                        float(box.xyxy[0][1]),
                                        float(box.xyxy[0][2]),
                                        float(box.xyxy[0][3])

                                    ]
                                })

            frame_count += 1
        cap.release()
        return raw_hits