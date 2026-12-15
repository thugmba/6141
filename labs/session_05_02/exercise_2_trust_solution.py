# Session 5.2, Exercise 2 (reference solution, instructor): Can We Trust the Number?
# Task 1: the Step 2 script with the crowded photo and a new output file.
# Expected: Scooters: 9 (the photo shows more than 100: a good estimate is 100 to 200).
# Run it from the course folder (with data/ and yolo11n.pt next to it).

# 1. Input: the crowded photo, the YOLO model, and the size of the parking area
import cv2
from ultralytics import YOLO
photo = cv2.imread("data/session_05_02_scooter_sea.jpg")
model = YOLO("yolo11n.pt")
SPACES = 20  # not used for a decision here: only the count matters

# 2. Process: count the scooters (class 3)
result = model(photo, classes=[3], verbose=False)[0]
scooters = len(result.boxes)
free = SPACES - scooters

# 3. Output: print the count, write it on the picture, and save it
print("Scooters:", scooters, "| Free spaces:", free)
picture = result.plot()
cv2.putText(picture, f"Scooters: {scooters}", (20, 60),
            cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 4)
cv2.imwrite("scooter_sea.jpg", picture)
print("Saved: scooter_sea.jpg")

# Task 4, a model memo (Microsoft Word, three lines):
# 1. Result: the AI counts 9 scooters; my estimate is about 150 (about 15 scooters in one tenth of the picture, times 10).
# 2. Reason: the scooters are packed together, small, and far away, so the AI cannot separate them;
#    on the Step 2 street and the fruit shelf, the objects are separate and large, and the counts are close.
# 3. Advice: do not use this count for an exact "free spaces" sign. Use one camera per small area,
#    mounted high and close, test it against hand counts, or use the count only for "busy / not busy".
