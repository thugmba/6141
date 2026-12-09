# Reference solution for Exercise 3 (not shown to students)
# 1. Input: the live camera and the YOLO model
import os, time, certifi
os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = f"ca_file;{certifi.where()}"
import cv2
import pandas as pd
from ultralytics import YOLO

URL = "https://tcnvr5.taichung.gov.tw/dc887d45"  # Taiwan Blvd / Liming Rd
camera = cv2.VideoCapture(URL)
model = YOLO("yolo11n.pt")

# 2. Process: count the cars in every frame for 60 seconds
rows = []
start = time.time()
while time.time() - start < 60:
    second = int(time.time() - start)
    ok, frame = camera.read()
    if not ok:
        camera = cv2.VideoCapture(URL)
        continue
    result = model(frame, classes=[2], verbose=False)[0]
    rows.append({"Second": second, "Cars": len(result.boxes)})
camera.release()

# 3. Output: save the log and summarize it
log = pd.DataFrame(rows)
log.to_csv("data/traffic_log.csv", index=False)
print("Frames:", len(log), "| average cars:", round(log["Cars"].mean(), 1),
      "| most cars:", log["Cars"].max())
log["Block"] = log["Second"] // 10 * 10
print(log.groupby("Block")["Cars"].mean().round(1))
# The same car is counted in every frame while it is in view, so the average
# shows how busy the road is, not how many cars passed in the minute.
