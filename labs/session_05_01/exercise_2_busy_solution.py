# Reference solution for Exercise 2 (not shown to students)
# 1. Input: the saved camera frame and the YOLO model
import cv2
from ultralytics import YOLO
frame = cv2.imread("data/session_05_01_frame.jpg")
model = YOLO("yolo11n.pt")


# 2. Process: the rule, tested before it is used
def traffic_status(cars):
    if cars >= 8:
        return "BUSY", (0, 0, 255)
    return "OK", (0, 255, 0)


for n in [3, 8, 11]:
    print(n, traffic_status(n))

result = model(frame, classes=[2], verbose=False)[0]
cars = len(result.boxes)
status, color = traffic_status(cars)

# 3. Output: write the status in its color and save the picture
picture = result.plot()
cv2.putText(picture, f"{status}: {cars} cars", (20, 60),
            cv2.FONT_HERSHEY_SIMPLEX, 2, color, 4)
cv2.imwrite("busy_check.jpg", picture)
print("Saved: busy_check.jpg")
