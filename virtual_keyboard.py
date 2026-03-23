import cv2
import time
import numpy as np

try:
    from cvzone.HandTrackingModule import HandDetector
    CVZONE_AVAILABLE = True
except Exception:
    CVZONE_AVAILABLE = False
    import mediapipe as mp


class VirtualKeyboard:
    def __init__(self, width=1280, height=720):
        self.width = width
        self.height = height
        self.keys = [
            list("QWERTYUIOP"),
            list("ASDFGHJKL"),
            list("ZXCVBNM<")  # use < as backspace
        ]
        self.key_size = (80, 80)
        self.offset = (50, 150)
        self.text = ""
        self.last_click_time = 0
        self.click_cooldown = 0.35  # seconds

        if CVZONE_AVAILABLE:
            self.detector = HandDetector(maxHands=1, detectionCon=0.8)
        else:
            self.mp_hands = mp.solutions.hands
            self.hands = self.mp_hands.Hands(static_image_mode=False,
                                             max_num_hands=1,
                                             min_detection_confidence=0.7,
                                             min_tracking_confidence=0.7)
            self.mp_draw = mp.solutions.drawing_utils

    def draw_keyboard(self, img):
        x0, y0 = self.offset
        w, h = self.key_size
        for row_i, row in enumerate(self.keys):
            for col_i, key in enumerate(row):
                x = x0 + col_i * (w + 10)
                y = y0 + row_i * (h + 10)
                # key box
                cv2.rectangle(img, (x, y), (x + w, y + h), (200, 200, 200), -1)
                cv2.rectangle(img, (x, y), (x + w, y + h), (50, 50, 50), 2)
                # label
                font = cv2.FONT_HERSHEY_SIMPLEX
                cv2.putText(img, key, (x + 20, y + 50), font, 1.2, (10, 10, 10), 2)

    def get_key_at(self, x, y):
        x0, y0 = self.offset
        w, h = self.key_size
        for row_i, row in enumerate(self.keys):
            for col_i, key in enumerate(row):
                rx = x0 + col_i * (w + 10)
                ry = y0 + row_i * (h + 10)
                if rx < x < rx + w and ry < y < ry + h:
                    return key
        return None

    def run(self):
        # Try to find available cameras
        available_cameras = []
        for i in range(3):  # Check first 3 camera indices
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                available_cameras.append(i)
                cap.release()
        
        if not available_cameras:
            print("Error: No cameras found. Please connect a webcam and try again.")
            return
            
        print(f"Found cameras at indices: {available_cameras}")
        print(f"Trying to use camera at index {available_cameras[0]}")
        
        cap = cv2.VideoCapture(available_cameras[0])
        if not cap.isOpened():
            print("Error: Could not open camera. It may be in use by another application.")
            return
            
        cap.set(3, self.width)
        cap.set(4, self.height)

        while True:
            ok, frame = cap.read()
            if not ok:
                print("Error: Cannot read frame from camera. The camera may have been disconnected.")
                break
            frame = cv2.flip(frame, 1)
            img = frame.copy()

            lmList = []
            if CVZONE_AVAILABLE:
                hands, img = self.detector.findHands(img, flipType=False)
                if hands:
                    lm = hands[0]["lmList"]  # list of 21 landmarks
                    lmList = lm
            else:
                img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                results = self.hands.process(img_rgb)
                if results.multi_hand_landmarks:
                    handLms = results.multi_hand_landmarks[0]
                    h, w, c = img.shape
                    for id, lm in enumerate(handLms.landmark):
                        cx, cy = int(lm.x * w), int(lm.y * h)
                        lmList.append((cx, cy))

            # draw keyboard
            self.draw_keyboard(img)

            # Show current text
            cv2.rectangle(img, (50, 40), (self.width - 50, 110), (245, 245, 245), -1)
            cv2.rectangle(img, (50, 40), (self.width - 50, 110), (50, 50, 50), 2)
            cv2.putText(img, self.text, (70, 95), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (10, 10, 10), 3)

            if lmList:
                # ensure consistent shape: if using cvzone, lmList is list of [x,y,z]
                if CVZONE_AVAILABLE:
                    # index finger tip is id 8, middle tip 12
                    x1, y1 = int(lmList[8][0]), int(lmList[8][1])
                    x2, y2 = int(lmList[12][0]), int(lmList[12][1])
                else:
                    x1, y1 = lmList[8]
                    x2, y2 = lmList[12]

                # draw tip circle
                cv2.circle(img, (x1, y1), 12, (0, 255, 0), cv2.FILLED)

                # detect which key the index finger is over
                key = self.get_key_at(x1, y1)
                if key:
                    # highlight key
                    x0, y0 = self.offset
                    w, h = self.key_size
                    # find key position
                    for row_i, row in enumerate(self.keys):
                        for col_i, k in enumerate(row):
                            if k == key:
                                rx = x0 + col_i * (w + 10)
                                ry = y0 + row_i * (h + 10)
                                cv2.rectangle(img, (rx, ry), (rx + w, ry + h), (0, 255, 0), 4)

                # click detection: distance between index tip and middle tip
                dist = np.hypot(x2 - x1, y2 - y1)
                # print(dist)
                if dist < 40:
                    # debounce clicks
                    now = time.time()
                    if now - self.last_click_time > self.click_cooldown:
                        self.last_click_time = now
                        if key:
                            if key == '<':
                                self.text = self.text[:-1]
                            else:
                                self.text += key

            cv2.imshow("Virtual Keyboard", img)
            keyp = cv2.waitKey(1) & 0xFF
            if keyp == 27:  # ESC
                break

        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    vk = VirtualKeyboard()
    vk.run()
