# Session 5.2, Exercise 1, Task 4 (reference solution, instructor): A Full Parking Area
# Student file: YourName_S52_ex1_full.py, a copy of YourName_S52_ex1_scooters.py.
# Change: SPACES = 10 and an if, so the picture says FULL; saved as ex1_full.jpg
# Expected: Scooters: 12 | Free spaces: -2 | FULL
# Run it from the course folder (with data/ and yolo11n.pt next to it).

# 1. Input: the photo, the YOLO model, and the size of the parking area
import cv2
from ultralytics import YOLO
photo = cv2.imread("data/session_05_02_scooters.jpg")
model = YOLO("yolo11n.pt")
SPACES = 10  # scooter spaces in this parking area

# 2. Process: count the scooters (class 3), then apply the rule
result = model(photo, classes=[3], verbose=False)[0]
scooters = len(result.boxes)
free = SPACES - scooters
if free <= 0:
    message = "FULL"
else:
    message = f"Free spaces: {free}"

# 3. Output: print the answer, write it on the picture, and save it
print("Scooters:", scooters, "| Free spaces:", free, "|", message)
picture = result.plot()
cv2.putText(picture, message, (20, 60),
            cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 4)
cv2.imwrite("ex1_full.jpg", picture)
print("Saved: ex1_full.jpg")
