# ----------------------------
# main_training.py (CNN + LSTM)
# ----------------------------
import os
import cv2
import numpy as np
from glob import glob
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout, LSTM, TimeDistributed
from tensorflow.keras.preprocessing.image import img_to_array, load_img

# ----------------------------
# CONFIG
# ----------------------------
IMG_PATH = "data/"
IMG_HEIGHT, IMG_WIDTH = 128, 128
SEQUENCE_LENGTH = 10  # number of frames per sequence

print("Loading dataset...")

# ----------------------------
# Load images per folder (class)
# ----------------------------
class_names = [f for f in os.listdir(IMG_PATH) if os.path.isdir(os.path.join(IMG_PATH, f))]
print("Classes found:", class_names)

X, y = [], []

for class_name in class_names:
    folder_path = os.path.join(IMG_PATH, class_name)
    image_files = sorted(glob(os.path.join(folder_path, "*.jpg")))
    print(f"Folder: {class_name} | Frames: {len(image_files)}")

    # Create short sequences of frames (LSTM needs sequences)
    for i in range(0, len(image_files) - SEQUENCE_LENGTH, SEQUENCE_LENGTH):
        frames = []
        for j in range(SEQUENCE_LENGTH):
            img_path = image_files[i + j]
            img = load_img(img_path, target_size=(IMG_HEIGHT, IMG_WIDTH))
            img = img_to_array(img) / 255.0
            frames.append(img)
        X.append(frames)
        y.append(class_names.index(class_name))

X = np.array(X)
y = np.array(y)
print("Total samples:", len(X))

# ----------------------------
# Train-test split
# ----------------------------
if len(X) == 0:
    raise ValueError("❌ No samples found! Make sure your folders contain .jpg images.")

train_tensors, test_tensors, train_targets, test_targets = train_test_split(
    X, y, test_size=0.2, random_state=42
)

train_targets = to_categorical(train_targets, num_classes=len(class_names))
test_targets = to_categorical(test_targets, num_classes=len(class_names))

# ----------------------------
# Model: CNN + LSTM
# ----------------------------
model = Sequential([
    TimeDistributed(Conv2D(32, (3, 3), activation='relu'), input_shape=(SEQUENCE_LENGTH, IMG_HEIGHT, IMG_WIDTH, 3)),
    TimeDistributed(MaxPooling2D(2, 2)),
    TimeDistributed(Conv2D(64, (3, 3), activation='relu')),
    TimeDistributed(MaxPooling2D(2, 2)),
    TimeDistributed(Flatten()),
    LSTM(64, return_sequences=False),
    Dense(64, activation='relu'),
    Dropout(0.5),
    Dense(len(class_names), activation='softmax')
])

model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
model.summary()

# ----------------------------
# Train model
# ----------------------------
history = model.fit(train_tensors, train_targets, epochs=10, batch_size=4, validation_split=0.2)

# ----------------------------
# Evaluate model
# ----------------------------
preds = model.predict(test_tensors)
pred_labels = np.argmax(preds, axis=1)
true_labels = np.argmax(test_targets, axis=1)

acc = accuracy_score(true_labels, pred_labels)
prec = precision_score(true_labels, pred_labels, average='macro', zero_division=0)
rec = recall_score(true_labels, pred_labels, average='macro', zero_division=0)
f1 = f1_score(true_labels, pred_labels, average='macro', zero_division=0)

print(f"✅ Accuracy = {acc*100:.2f}%")
print(f"Precision = {prec:.4f}")
print(f"Recall = {rec:.4f}")
print(f"F1-score = {f1:.4f}")

# ----------------------------
# Save trained model
# ----------------------------
model.save("trained_model_CNN_LSTM.keras")
print("🎉 Model saved as trained_model_CNN_LSTM.keras")
