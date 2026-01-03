import cv2
from ultralytics import YOLO
import os
import time
import pygame 

model = YOLO("yolov8n.pt")

pygame.mixer.init()

os.makedirs("captures", exist_ok=True)

cap = cv2.VideoCapture(0)
cap.set(3, 1280)  
cap.set(4, 720)   

LINE_X = 640  

RED = (0, 0, 255)
GREEN = (0, 255, 0)

mode = "green"  
photo_taken = False
alert_playing = False

print("\n=== Virtual Line Security System (Smart Alert) ===")
print("Press 'r' → RED MODE (No Crossing Allowed)")
print("Press 'g' → GREEN MODE (Safe to Cross)")
print("Press 'q' → Quit\n")

while True:
    ret, frame = cap.read()
    if not ret:
        print(" Camera Error: Cannot read frame")
        break

    results = model(frame, verbose=False)
    annotated_frame = results[0].plot()
    height, width, _ = frame.shape

    if mode == "red":
        color = RED
        text = "MODE: RED - DO NOT CROSS "
    else:
        color = GREEN
        text = "MODE: GREEN - SAFE TO CROSS "

    cv2.line(annotated_frame, (LINE_X, 0), (LINE_X, height), color, 3)
    cv2.putText(annotated_frame, text, (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 3)

    someone_crossed = False 

    for box in results[0].boxes:
        cls = int(box.cls[0])
        if cls == 0:  
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            center_x = int((x1 + x2) / 2)

            cv2.putText(annotated_frame, "Person", (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)

            if mode == "red":
                if center_x >= LINE_X:
                    someone_crossed = True
                    cv2.putText(annotated_frame, "CROSSED RED LINE!", (x1, y2 + 25),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, RED, 2)

                    if not photo_taken:
                        filename = f"captures/person_{int(time.time())}.jpg"
                        cv2.imwrite(filename, frame)
                        print(f"[CAPTURED] {filename}")

                        if not alert_playing:
                            try:
                                pygame.mixer.music.load("alert.mp3")
                                pygame.mixer.music.play(-1)  # loop alert
                                alert_playing = True
                            except Exception as e:
                                print(f" Error playing sound: {e}")

                        photo_taken = True

    if mode == "red" and not someone_crossed and alert_playing:
        pygame.mixer.music.stop()
        alert_playing = False
        photo_taken = False
        print(" All persons moved back, sound stopped.")

    if mode == "green" and alert_playing:
        pygame.mixer.music.stop()
        alert_playing = False

    cv2.imshow("Virtual Line Security System", annotated_frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord('r'):
        mode = "red"
        print(" Switched to RED MODE - DO NOT CROSS")
        photo_taken = False
    elif key == ord('g'):
        mode = "green"
        print(" Switched to GREEN MODE - SAFE TO CROSS")
        photo_taken = False
    elif key == ord('q'):
        print("Exiting program...")
        break

cap.release()
cv2.destroyAllWindows()
pygame.mixer.quit()
