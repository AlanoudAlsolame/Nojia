from ultralytics import YOLO
import cv2
import os
import time

def process_video(model_path, video_path, output_path=None, conf_threshold=0.25):

    model = YOLO(model_path)
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return
    
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)    
    
    if output_path:
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    frame_count = 0
    start_time = time.time()
    
    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            break
        frame_count += 1
              
        results = model(frame, conf=conf_threshold)
        annotated_frame = results[0].plot()
        
        if output_path:
            out.write(annotated_frame)
        cv2.imshow("YOLOv8 Detection", annotated_frame)

 
    cap.release()
    if output_path:
        out.release()    
    elapsed = time.time() - start_time    
    if output_path:
        print(f"Video save in: {output_path}")

if __name__ == "__main__":
    model_path = r"C:\project\NOJIA1\ttee\Nojia\lib\backend\train model\best.pt" 
    video_path = "test2.mp4"     
    output_path = "output_video.mp4"  
    
    process_video(
        model_path=model_path,
        video_path=video_path,
        output_path=output_path,
        conf_threshold=0.25 
    )