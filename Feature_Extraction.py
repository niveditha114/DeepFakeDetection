import cv2
import os

DATA_PATH = "data/"

# loop over all 4 class folders
for folder in os.listdir(DATA_PATH):
    folder_path = os.path.join(DATA_PATH, folder)
    if not os.path.isdir(folder_path):
        continue

    print(f"Processing folder: {folder}")
    video_files = [f for f in os.listdir(folder_path) if f.endswith((".mp4", ".avi", ".mov"))]
    os.makedirs(folder_path, exist_ok=True)

    cnt = 0
    for file in video_files:
        src = os.path.join(folder_path, file)
        cap = cv2.VideoCapture(src)

        if not cap.isOpened():
            print(f"⚠️ Could not open {file}")
            continue

        frame_no = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            if frame_no % 20 == 0:  # take every 20th frame
                frame_name = os.path.join(folder_path, f"{os.path.splitext(file)[0]}_{cnt}.jpg")
                cv2.imwrite(frame_name, frame)
                cnt += 1
            frame_no += 1

        cap.release()
    print(f"✅ {cnt} frames saved in {folder}\n")

print("🎉 All frame extraction complete!")
