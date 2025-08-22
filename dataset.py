import mediapipe as mp
import pickle
import cv2
import os

# Simple Explanation: This one collects every picture from the dateset folder and automatically
# placing a hand landmarks to that gesture. When a certain picture cannot inherit the landmarks,
# the pickle file will still be ongoing training to see if an pass or not. If found, the entire 
# thing will be scrapped and start again. That's why I came up with the idea to individually train
# the alphabets each by each.

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles

hands = mp_hands.Hands(static_image_mode=True, min_detection_confidence=0.3)

data_loc = "progression/dataset"
if not os.path.exists(data_loc):
    print("Directory does not exist!")
    quit()

data = []
labels = []

for dir_ in os.listdir(data_loc):
    for img_path in os.listdir(os.path.join(data_loc, dir_)):
        data_aux = []

        x_ = []
        y_ = []

        img = cv2.imread(os.path.join(data_loc, dir_, img_path))
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        results = hands.process(img_rgb)
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                for i in range(len(hand_landmarks.landmark)):       
                    x = hand_landmarks.landmark[i].x
                    y = hand_landmarks.landmark[i].y
                    x_.append(x)
                    y_.append(y)

                for i in range(len(hand_landmarks.landmark)):
                    x = hand_landmarks.landmark[i].x
                    y = hand_landmarks.landmark[i].y
                    data_aux.append(x - min(x_))
                    data_aux.append(y - min(y_))

            data.append(data_aux)
            labels.append(dir_)

f = open("progression/model/data.pickle", "wb")
pickle.dump({"data": data, "labels": labels}, f)
f.close()
