import cv2
import pickle
import numpy as np
import os

video = cv2.VideoCapture(0)
facedetect = cv2.CascadeClassifier('data/haarcascade_frontalface_default.xml')

name = input("Enter Your Name: ")

faces_data = []
i = 0

while True:
    ret, frame = video.read()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = facedetect.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        crop_img = frame[y:y+h, x:x+w]
        resized_img = cv2.resize(crop_img, (50, 50))
        if len(faces_data) < 100 and i % 5 == 0:
            faces_data.append(resized_img)
        i += 1
        cv2.rectangle(frame, (x, y), (x+w, y+h), (50, 50, 255), 2)

    cv2.imshow("Frame", frame)

    if cv2.waitKey(1) == ord('q') or len(faces_data) >= 100:
        break

video.release()
cv2.destroyAllWindows()

faces_data = np.array(faces_data).reshape(len(faces_data), -1)

if os.path.exists('data/faces_features.pkl'):
    with open('data/faces_features.pkl', 'rb') as f:
        faces = pickle.load(f)
    faces = np.append(faces, faces_data, axis=0)
else:
    faces = faces_data

names = [name] * len(faces_data)

if os.path.exists('data/labels_data.pkl'):
    with open('data/labels_data.pkl', 'rb') as f:
        labels = pickle.load(f)
    labels.extend(names)
else:
    labels = names

with open('data/faces_features.pkl', 'wb') as f:
    pickle.dump(faces, f)

with open('data/labels_data.pkl', 'wb') as f:
    pickle.dump(labels, f)

print("Data saved successfully")
