from sklearn.neighbors import KNeighborsClassifier
import cv2
import pickle
import numpy as np
import os
import csv
import time
from datetime import datetime
from win32com.client import Dispatch

def speak(text):
    speaker = Dispatch("SAPI.SpVoice")
    speaker.Speak(text)

video = cv2.VideoCapture(0)
facedetect = cv2.CascadeClassifier('data/haarcascade_frontalface_default.xml')

with open('data/labels_data.pkl', 'rb') as w:
    LABELS = pickle.load(w)

with open('data/faces_features.pkl', 'rb') as f:
    FACES = pickle.load(f)

LABELS = LABELS[:FACES.shape[0]]

print("Shape of Faces matrix -->", FACES.shape)
print("Number of Labels -->", len(LABELS))

assert FACES.shape[0] == len(LABELS)

knn = KNeighborsClassifier(n_neighbors=5)
knn.fit(FACES, LABELS)

imgBackground = cv2.imread("background.png")

COL_NAMES = ['NAME', 'TIME']

while True:
    ret, frame = video.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = facedetect.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        crop_img = frame[y:y+h, x:x+w]
        resized_img = cv2.resize(crop_img, (50, 50)).flatten().reshape(1, -1)

        output = knn.predict(resized_img)

        ts = time.time()
        date = datetime.fromtimestamp(ts).strftime("%d-%m-%Y")
        timestamp = datetime.fromtimestamp(ts).strftime("%H:%M-%S")

        attendance = [str(output[0]), str(timestamp)]
        exist = os.path.isfile(f"Attendance/Attendance_{date}.csv")

        cv2.rectangle(frame, (x, y), (x+w, y+h), (50, 50, 255), 2)
        cv2.rectangle(frame, (x, y-40), (x+w, y), (50, 50, 255), -1)
        cv2.putText(frame, str(output[0]), (x, y-10),
                    cv2.FONT_HERSHEY_COMPLEX, 1, (255, 255, 255), 1)

    imgBackground[162:162+480, 55:55+640] = frame
    cv2.imshow("Frame", imgBackground)

    key = cv2.waitKey(1)

    if key == ord('o') and len(faces) > 0:
        speak("Attendance Taken")
        time.sleep(1)

        if not os.path.exists("Attendance"):
            os.makedirs("Attendance")

        with open(f"Attendance/Attendance_{date}.csv", "a", newline="") as csvfile:
            writer = csv.writer(csvfile)
            if not exist:
                writer.writerow(COL_NAMES)
            writer.writerow(attendance)

    if key == ord('q'):
        break

video.release()
cv2.destroyAllWindows()
