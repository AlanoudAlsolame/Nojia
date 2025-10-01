import cv2
import base64
import numpy as np
from ultralytics import YOLO
from firebase_manager import FirebaseManager

class ObjectDetection:
    def __init__(self, model_path=r"C:\project\NOJIA1\ttee\Nojia\lib\backend\train model\best.pt"):
        self.model = YOLO(model_path)
        self.firebase = FirebaseManager()

    def define_zones_from_pool(self, pool_box, frame_width, frame_height):
        x1, y1, x2, y2 = pool_box
        danger_zone = (
            max(0, x1 - 30),
            max(0, y1 - 30),
            min(frame_width, x2 + 30),
            min(frame_height, y2 + 30)
        )
        warning_zone = (
            max(0, x1 - 60),
            max(0, y1 - 60),
            min(frame_width, x2 + 60),
            min(frame_height, y2 + 60)
        )
        return danger_zone, warning_zone

    def get_zone_by_box(self, x_center, y_center, danger_box, warning_box):
        if danger_box[0] <= x_center <= danger_box[2] and danger_box[1] <= y_center <= danger_box[3]:
            return "DANGER", (0, 0, 255)
        elif warning_box[0] <= x_center <= warning_box[2] and warning_box[1] <= y_center <= warning_box[3]:
            return "WARNING", (0, 255, 255)
        else:
            return "SAFE", (0, 255, 0)

    def detect_and_process(self, frame):
        if frame is None:
            return None

        results = self.model(frame)
        detections = results[0].boxes if results and len(results[0].boxes) > 0 else []

        if not detections:
            return None

        annotated_frame = results[0].plot()
        frame_height, frame_width = frame.shape[:2]

        pool_box = None
        for box in detections:
            label = self.model.names[int(box.cls[0])]
            if label.lower() == "pool":
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                pool_box = (x1, y1, x2, y2)
                break

        if pool_box:
            danger_box, warning_box = self.define_zones_from_pool(pool_box, frame_width, frame_height)
            cv2.rectangle(annotated_frame, danger_box[:2], danger_box[2:], (0, 0, 255), 2)
            cv2.rectangle(annotated_frame, warning_box[:2], warning_box[2:], (0, 255, 255), 2)
        else:
            danger_box = warning_box = (-1, -1, -1, -1)

        for box in detections:
            cls_id = int(box.cls[0])
            label = self.model.names[cls_id]
            if label.lower() == "pool":
                continue

            x1, y1, x2, y2 = map(int, box.xyxy[0])
            x_center = (x1 + x2) // 2
            y_center = (y1 + y2) // 2
            zone, color = self.get_zone_by_box(x_center, y_center, danger_box, warning_box)

            label_text = f"{label}: {zone}"
            cv2.putText(annotated_frame, label_text, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)

            if zone == "DANGER" and label.lower() in ["child", "person"]:
                self.firebase.send_alert_to_firestore("child_near_pool", {"zone": zone})

        _, buffer = cv2.imencode('.jpg', annotated_frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
        return base64.b64encode(buffer).decode('utf-8')
