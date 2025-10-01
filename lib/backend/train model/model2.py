import depthai as dai
import cv2
from ultralytics import YOLO
import numpy as np

# تحميل النموذج المدرّب
model = YOLO("C:\project\NOJIA1\ttee\Nojia\lib\backend\train model\best.pt")

# دوال تحديد المناطق والتصنيف
def define_zones_from_pool(pool_box, frame_width, frame_height):
    x1, y1, x2, y2 = pool_box
    danger_zone = (
        max(0, x1 - 40),
        max(0, y1 - 40),
        min(frame_width, x2 + 40),
        min(frame_height, y2 + 40)
    )
    warning_zone = (
        max(0, x1 - 80),
        max(0, y1 - 80),
        min(frame_width, x2 + 80),
        min(frame_height, y2 + 80)
    )
    return danger_zone, warning_zone

def get_zone_by_box(x_center, y_center, danger_box, warning_box):
    if danger_box[0] <= x_center <= danger_box[2] and danger_box[1] <= y_center <= danger_box[3]:
        return "DANGER", (0, 0, 255)
    elif warning_box[0] <= x_center <= warning_box[2] and warning_box[1] <= y_center <= warning_box[3]:
        return "WARNING", (0, 255, 255)
    else:
        return "SAFE", (0, 255, 0)

# إعداد كاميرا OAK-D Lite
pipeline = dai.Pipeline()
camRgb = pipeline.createColorCamera()
xoutRgb = pipeline.createXLinkOut()
xoutRgb.setStreamName("rgb")

camRgb.setPreviewSize(640, 480)
camRgb.setInterleaved(False)
camRgb.setColorOrder(dai.ColorCameraProperties.ColorOrder.BGR)
camRgb.preview.link(xoutRgb.input)

# تشغيل الكاميرا
with dai.Device(pipeline) as device:
    qRgb = device.getOutputQueue(name="rgb", maxSize=4, blocking=False)

    while True:
        inRgb = qRgb.get()
        if inRgb is None:
            continue
        frame = inRgb.getCvFrame()
        height, width, _ = frame.shape

        results = model(frame, conf=0.25)
        annotated_frame = results[0].plot()

        pool_box = None
        for box, cls_id in zip(results[0].boxes.xyxy.cpu().numpy(), results[0].boxes.cls.cpu().numpy()):
            x1, y1, x2, y2 = box[:4]
            class_name = model.names[int(cls_id)]
            if class_name.lower() == 'pool':
                pool_box = (int(x1), int(y1), int(x2), int(y2))
                break

        if pool_box:
            danger_box, warning_box = define_zones_from_pool(pool_box, width, height)
            cv2.rectangle(annotated_frame, danger_box[:2], danger_box[2:], (0, 0, 255), 2)
            cv2.rectangle(annotated_frame, warning_box[:2], warning_box[2:], (0, 255, 255), 2)
        else:
            danger_box = warning_box = (-1, -1, -1, -1)

        for box, cls_id in zip(results[0].boxes.xyxy.cpu().numpy(), results[0].boxes.cls.cpu().numpy()):
            x1, y1, x2, y2 = box[:4]
            x_center = int((x1 + x2) / 2)
            y_center = int((y1 + y2) / 2)
            class_name = model.names[int(cls_id)]

            if class_name.lower() == 'pool':
                continue

            zone, color = get_zone_by_box(x_center, y_center, danger_box, warning_box)
            label = f"{class_name}: {zone}"
            cv2.putText(annotated_frame, label, (int(x1), int(y1) - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            cv2.rectangle(annotated_frame, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)

        cv2.imshow("🛟 مراقبة المسبح - OAK-D + YOLO", annotated_frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

cv2.destroyAllWindows()