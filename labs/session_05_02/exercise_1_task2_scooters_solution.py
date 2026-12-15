# Session 5.2, Exercise 1, Task 2 (reference solution, instructor): A Smaller Parking Area
# Student file: YourName_S52_ex1_scooters.py, a copy of YourName_S52_scooters.py.
# Change: SPACES = 15, and the picture is saved as ex1_scooters.jpg
# Expected: Scooters: 12 | Free spaces: 3
# Run it from the course folder (with data/ and yolo11n.pt next to it).

# 1. Input: the photo, the YOLO model, and the size of the parking area
import cv2
from ultralytics import YOLO
photo = cv2.imread("data/session_05_02_scooters.jpg")
model = YOLO("yolo11n.pt")
SPACES = 15  # scooter spaces in this parking area

# 2. Process: count the scooters (class 3), then apply the rule
result = model(photo, classes=[3], verbose=False)[0]
scooters = len(result.boxes)
free = SPACES - scooters

# 3. Output: print the answer, write it on the picture, and save it
print("Scooters:", scooters, "| Free spaces:", free)
picture = result.plot()
cv2.putText(picture, f"Free spaces: {free}", (20, 60),
            cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 4)
cv2.imwrite("ex1_scooters.jpg", picture)
print("Saved: ex1_scooters.jpg")
