import os
import cv2

data_loc = "progression/dataset"
if not os.path.exists(data_loc):
    print("Directory does not exist!")
    quit()

sign_gestures = 36

# Mirror helper
def mirror_frame(frame):
    return cv2.flip(frame, 1)

cap = cv2.VideoCapture(0)
for j in range(sign_gestures):

    # Already existed? Pass it.
    if os.path.exists(os.path.join(data_loc, str(j))):
        continue

    # Doesn't exist? Makes one.
    if not os.path.exists(os.path.join(data_loc, str(j))):
        os.makedirs(os.path.join(data_loc, str(j)))

    print(f"Gesture: {j}")

    counter = 1
    # First batch waiting screen
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame = mirror_frame(frame)
        cv2.putText(frame, "[1st Batch] Press Q", (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 
                    1.3, (255, 255, 255), 2, cv2.LINE_AA)
        cv2.imshow("Camera", frame)
        if cv2.waitKey(25) == ord('q'):
            break

    # First batch capture
    while counter <= 250:
        ret, frame = cap.read()
        if not ret:
            break
        frame = mirror_frame(frame)
        cv2.imshow("Camera", frame)
        cv2.waitKey(25)
        cv2.imwrite(os.path.join(data_loc, str(j), f"{counter}.jpg"), frame)
        counter += 1

    # Second batch waiting screen
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame = mirror_frame(frame)
        cv2.putText(frame, "[2nd Batch] Press Q", (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 
                    1.3, (255, 255, 255), 2, cv2.LINE_AA)
        cv2.imshow("Camera", frame)
        if cv2.waitKey(25) == ord('q'):
            break

    # Second batch capture
    while counter <= 500:
        ret, frame = cap.read()
        if not ret:
            break
        frame = mirror_frame(frame)
        cv2.imshow("Camera", frame)
        cv2.waitKey(25)
        cv2.imwrite(os.path.join(data_loc, str(j), f"{counter}.jpg"), frame)
        counter += 1

cap.release()
cv2.destroyAllWindows()
