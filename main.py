from tkinter import *
from PIL import Image, ImageTk
import threading
import pyttsx3
import cv2
import numpy as np
import pickle
import mediapipe as mp

# Note: I will be leaving the program as it is for now. Creati  ng this program alone without a discussion would just lead to
# disagreement. For the meantime, I'll be reading and understanding the code if It's required. This program was created with 
# the help of Artificial Intelligence. Therefore, it'll be a bit difficult to understand the code.

model_dict = pickle.load(open("progression/model/model.p", "rb"))
model = model_dict['model']

labels_dict = {0: "A", 1: "B", 2: "C"} 

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles

# max_num_hands = 2???
# Applicable if certain sign gesture words are met. I NEED STATIC, NOT DYNAMIC.
hands = mp_hands.Hands(static_image_mode=True, min_detection_confidence=0.3)

class Application:
    def __init__(self, window):

        # Configuration Notes:
        # I tweaked this code a little bit due to resolution problem on Linux Desktop Environment.
        # You may notice some of the code's portion has resolution comments on it. Change the geometric
        # resolution based on what OS you are currently using. The linux resolution is based in Fedora, so it's
        # quite wonky.

        # Variables
        self.last_character = ""
        self.sentence = ""

        # The Main Window
        self.root = window
        self.root.title("Sign Language Interpreter")

        # Windows = 1265x500
        # Linux = 2165x770
        self.root.geometry("1265x500")
        self.root.configure(bg="black")
        self.root.resizable(False, False)   

        # Windows Width = 20 / Font: Sylfaen
        # Linux Width = 21
        self.design_title = Label(window, text="Conversion", font=("Sylfaen", 35, "bold"), bg="black", fg="white",
                                  width=22, height=1, highlightbackground="white", highlightthickness=2)
        # Windows = x=675, y=10
        # Linux = x=1030, y=10
        self.design_title.place(x=675, y=10)

        # Windows = x=675, y=110
        # Linux = x=1030, y=170
        self.prediction_label = Label(window, text="Prediction: ", font=("Times New Roman", 25), bg="black", fg="white")
        self.prediction_label.place(x=675, y=110)

        # Windows = x=675, y=160
        # Linux = x=1030, y=245
        self.sentence_label = Label(window, text="Sentence: ", font=("Times New Roman", 25), bg="black", fg="white")
        self.sentence_label.place(x=675, y=160)

        # Windows = x=675, y=340 / Font: Cambria
        # Linux = x=1030, y=555
        self.space_btn = Button(window, text="Space", font=("Consolas", 25, "bold"), bg="black", fg="white", command=self.make_space)
        self.space_btn.place(x=675, y=355)

        # Windows = x=675, y=427 / Font: Cambria
        # Linux = x=1400, y=668
        self.speak_btn = Button(window, text="Speak", font=("Consolas", 25, "bold"), bg="black", fg="white", command=self.speak_sentence)
        self.speak_btn.place(x=675, y=427)

        # Windows = x=800, y=427 / Font: Cambria
        # Linux = x=1030, y=668
        self.backspace_btn = Button(window, text="Backspace", font=("Consolas", 25, "bold"), bg="black", fg="white", command=self.backspace_character)
        self.backspace_btn.place(x=810, y=427)

        # Should I? It's optional. It's simply an introduction about us.
        # self.project_info = Button(root, text="About Us!", font=("Times New Roman", 25), bg="black", fg="white", command=self.about_us)
        # self.project_info.place(x=1085, y=427)

        # Opening OpenCV/Webcam
        self.video_label = Label(window)
        self.video_label.pack()
        self.cap = cv2.VideoCapture(0)
        self.update_frame()
    
    # This one somehow fixes the Video getting frozen for no particular reason upon clicking the 'Speak' Button.
    def speak_in_thread(self):
        try:
            engine = pyttsx3.init()
            engine.setProperty('rate', 125)
            engine.setProperty('volume', 1.0)
            engine.say(self.sentence)
            engine.runAndWait()
            engine.stop()
        except RuntimeError:
            print("[Slow down!]")

    # Here's the thing where a sentence will be spoken by a machine voice.
    def speak_sentence(self):
        if not self.sentence:
           print("[Empty Sentence]")
        else:
            threading.Thread(target=self.speak_in_thread, daemon=True).start()

    # Self-Explanatory
    def backspace_character(self):
        self.sentence = self.sentence[:-1]

    # Make a space to separate words. Like the usual space bar.
    def make_space(self):
        self.sentence += " "
    
    # Think of this function as the main as this one is where everything should start.
    def update_frame(self):
        true, frame = self.cap.read()

        h, w, _ = frame.shape
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(frame_rgb)
        prediction_text = ""

        # Understanding this one is such a pain in the ass.
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                mp_drawing.draw_landmarks(
                    frame, hand_landmarks,
                    mp_hands.HAND_CONNECTIONS)
                
            for hand_landmarks in results.multi_hand_landmarks:
                data_aux = []
                x_ = []
                y_ = []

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

                # The Rectangle's Axis
                x1 = int(min(x_) * w) - 10
                y1 = int(min(y_) * h) - 10
                x2 = int(max(x_) * w) + 10
                y2 = int(max(y_) * h) + 10

                prediction = model.predict([np.asarray(data_aux)])
                predicted_character = labels_dict[int(prediction[0])]
                prediction_text = predicted_character

                # Purpose: To fix the sentence placing the same letters due to loop.
                # It's quite faulty, but it works.
                # Can be replaced to work with the help of a timer. I think?
                # Or a button that only capture a specific gesture.
                if predicted_character != self.last_character:
                    self.sentence += predicted_character
                    self.last_character = predicted_character

                # Appears once detects a hand gesture, and places a Rectangle shape around the hand.
                cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 255, 255), 4)
                cv2.putText(frame, predicted_character, (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.3, (255, 255, 255), 3, cv2.LINE_AA)

        self.prediction_label.config(text=f"Prediction: {prediction_text}")
        self.sentence_label.config(text=f"Sentence: {self.sentence}")
        
        # Pillow.
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGBA)

        # Resized Frame for Linux.
        # Remove resized_frame and replace the variable of 'img = ImageTk.PhotoImage(variable)' to 'frame' for Windows.
        # resized_frame = cv2.resize(frame, (1000, 750))

        img = Image.fromarray(frame)
        imgtk = ImageTk.PhotoImage(image=img)
        self.video_label.imgtk = imgtk
        self.video_label.configure(image=imgtk)
        self.video_label.pack(side="left", padx=10)
        self.root.after(10, self.update_frame)

# Don't mind this.
if __name__ == "__main__":
    root = Tk()  # < The Head
    app = Application(root) # < The Body
    root.mainloop() # < The Foot
