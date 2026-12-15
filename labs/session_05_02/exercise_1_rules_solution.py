# Session 5.2, Exercise 1 (reference solution, instructor): Change the Rules
# Steps 1 to 3 only change one number in each Step script:
#   YourName_S52_queue.py:    wait = people * 0.75  -> People: 13 | Wait: 9.75 minutes
#   YourName_S52_scooters.py: SPACES = 15           -> Scooters: 12 | Free spaces: 3
#   YourName_S52_fruit.py:    LIMIT = 6             -> Restock: ['oranges', 'bananas']
# Step 4 (below): SPACES = 10 and an if, so the picture says FULL.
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
cv2.imwrite("scooters_free.jpg", picture)
print("Saved: scooters_free.jpg")
