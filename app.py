import sys
import os
import cv2
import mediapipe as mp
import pyautogui
import time

# Get PowerPoint file path from command-line argument
if len(sys.argv) < 2:
    print("Error: No PowerPoint file path provided!")
    sys.exit(1)

ppt_path = sys.argv[1]

# Check if the file exists
if not os.path.exists(ppt_path):
    print(f"Error: PowerPoint file '{ppt_path}' not found!")
    sys.exit(1)

# Step 1: Open the PowerPoint file automatically
os.startfile(ppt_path)
time.sleep(3)  # Give it some time to open
pyautogui.press("f5")  # Start the slideshow

# Step 2: Initialize Hand Gesture Recognition
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)

cap = cv2.VideoCapture(0)

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        continue

    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb_frame)

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Extract landmark positions
            landmarks = [(lm.x, lm.y) for lm in hand_landmarks.landmark]
            thumb_tip, index_tip, middle_tip, ring_tip, pinky_tip = (
                landmarks[4], landmarks[8], landmarks[12], landmarks[16], landmarks[20]
            )

            # Thumbs Down Gesture → Next Slide
            if thumb_tip[1] > index_tip[1] > middle_tip[1] > ring_tip[1] > pinky_tip[1]:
                pyautogui.press("right")  # Next slide
                print("Next Slide")
                time.sleep(1)

            # Closed Fist Gesture → Move to Previous Slide
            elif all(landmarks[i][1] > landmarks[i - 2][1] for i in [8, 12, 16, 20]):
                pyautogui.press("left")  # Previous slide
                print("Previous Slide")
                time.sleep(1)

    cv2.imshow("Hand Gesture Control", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
