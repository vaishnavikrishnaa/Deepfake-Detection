import cv2
import numpy as np
import tensorflow as tf

# Load your pre-trained deepfake model
model = tf.keras.models.load_model('./models/deepfake2.keras')

# -----------------------
# Face Cropping Function
# -----------------------
def crop_face(img_arr):
    """Detects a face and returns a cropped 224x224 RGB image normalized to [0,1]."""
    img_arr = cv2.cvtColor(img_arr, cv2.COLOR_BGR2RGB)
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    faces = face_cascade.detectMultiScale(img_arr, scaleFactor=1.1, minNeighbors=5, minSize=(30,30))

    if len(faces) > 0:
        x, y, w, h = faces[0]
        margin = 50  # reduced margin for better focus
        x1 = max(0, x - margin)
        y1 = max(0, y - margin)
        x2 = min(img_arr.shape[1], x + w + margin)
        y2 = min(img_arr.shape[0], y + h + margin)

        cropped_face = img_arr[y1:y2, x1:x2]
        cropped_face = cv2.resize(cropped_face, (224, 224)) / 255.0
        return cropped_face

    return None  # No face detected

# -----------------------
# Image Classifier
# -----------------------
def image_classifier(img_path):
    """Classifies an image as real (0) or fake (1)."""
    img_arr = cv2.imread(img_path)
    face = crop_face(img_arr)
    if face is None:
        return -1  # No face detected

    input_data = np.expand_dims(face, axis=0)
    pred = model.predict(input_data)
    return int(np.argmax(pred))  # 0: Real, 1: Fake

# -----------------------
# Video Classifier
# -----------------------
def video_classifier(video_path):
    """Classifies a video as real (0) or fake (1) using sampled frames."""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("Error: Unable to open video")
        return -1

    frame_count = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1
        # Skip frames for speed (e.g., check every 3rd frame)
        if frame_count % 3 != 0:
            continue

        face = crop_face(frame)
        if face is None:
            continue

        input_data = np.expand_dims(face, axis=0)
        pred = np.argmax(model.predict(input_data))
        # If any frame is predicted fake, return fake immediately
        if pred == 1:
            cap.release()
            return 1

    cap.release()

    if frame_count == 0:
        return -1  # No valid frames processed

    return 0  # Real if no fake frames detected
