# Session 5.2, Exercise 1, Task 3 (reference solution, instructor): Restock Earlier
# Student file: YourName_S52_ex1_fruit.py, a copy of YourName_S52_fruit.py.
# Change: LIMIT = 6, and the picture is saved as ex1_fruit.jpg
# Expected: Apples: 6 | Oranges: 5 | Bananas: 2 / Restock: ['oranges', 'bananas']
# Run it from the course folder (with data/ and yolo11n.pt next to it).

# 1. Input: the photo, the YOLO model, and the restock limit
import cv2
from ultralytics import YOLO
photo = cv2.imread("data/session_05_02_fruit.jpg")
model = YOLO("yolo11n.pt")
LIMIT = 6  # restock a fruit when fewer than 3 are left

# 2. Process: count each kind (46 banana, 47 apple, 49 orange)
result = model(photo, classes=[46, 47, 49], verbose=False)[0]
names = []
for c in result.boxes.cls:
    names.append(model.names[int(c)])  # the name of each box
apples = names.count("apple")
oranges = names.count("orange")
bananas = names.count("banana")
restock = []
if apples < LIMIT:
    restock.append("apples")
if oranges < LIMIT:
    restock.append("oranges")
if bananas < LIMIT:
    restock.append("bananas")

# 3. Output: print the decision, write it on the picture, save it
print("Apples:", apples, "| Oranges:", oranges, "| Bananas:", bananas)
print("Restock:", restock)
picture = result.plot()
cv2.putText(picture, "Restock: " + ", ".join(restock), (20, 60),
            cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 4)
cv2.imwrite("ex1_fruit.jpg", picture)
print("Saved: ex1_fruit.jpg")
