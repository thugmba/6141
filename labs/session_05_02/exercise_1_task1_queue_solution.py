# Session 5.2, Exercise 1, Task 1 (reference solution, instructor): Lunch Rush at the Restaurant
# Student file: YourName_S52_ex1_queue.py, a copy of YourName_S52_queue.py.
# Change: wait = people * 0.75, and the picture is saved as ex1_queue.jpg
# Expected: People: 13 | Wait: 9.75 minutes
# Run it from the course folder (with data/ and yolo11n.pt next to it).

# 1. Input: the photo, the YOLO model, and your name
import cv2
from ultralytics import YOLO
photo = cv2.imread("data/session_05_02_queue.jpg")
model = YOLO("yolo11n.pt")
NAME = "YourName"  # write your own name, as in the file name

# 2. Process: count the people (class 0), then apply the rule
result = model(photo, classes=[0], verbose=False)[0]
people = len(result.boxes)
wait = people * 0.75  # minutes: about 45 seconds per person

# 3. Output: print the answer, write it on the picture, and save it
print("People:", people, "| Wait:", wait, "minutes")
picture = result.plot()
cv2.putText(picture, f"Wait: about {wait} min", (20, 60),
            cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 4)
cv2.putText(picture, NAME, (20, 120),
            cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 4)
cv2.imwrite("ex1_queue.jpg", picture)
print("Saved: ex1_queue.jpg")
