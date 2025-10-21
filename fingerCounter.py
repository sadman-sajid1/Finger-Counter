import cv2
import mediapipe as mp

mp_drawing = mp.solutions.drawing_utils
mp_hands = mp.solutions.hands

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

with mp_hands.Hands(
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5,
    max_num_hands=2
) as hands:

    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            continue

        # Flip the whole frame horizontally so everything is correct
        frame = cv2.flip(frame, 1)

        h, w, _ = frame.shape
        image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(image_rgb)

        total_fingers = 0
        hands_to_draw = []

        if results.multi_hand_landmarks and results.multi_handedness:
            for hand_landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                lm = hand_landmarks.landmark
                hand_label = handedness.classification[0].label

                # Finger counting
                tip_ids = [
                    mp_hands.HandLandmark.THUMB_TIP,
                    mp_hands.HandLandmark.INDEX_FINGER_TIP,
                    mp_hands.HandLandmark.MIDDLE_FINGER_TIP,
                    mp_hands.HandLandmark.RING_FINGER_TIP,
                    mp_hands.HandLandmark.PINKY_TIP
                ]
                dip_ids = [
                    mp_hands.HandLandmark.THUMB_IP,
                    mp_hands.HandLandmark.INDEX_FINGER_PIP,
                    mp_hands.HandLandmark.MIDDLE_FINGER_PIP,
                    mp_hands.HandLandmark.RING_FINGER_PIP,
                    mp_hands.HandLandmark.PINKY_PIP
                ]

                fingers_up = 0
                for t, d in zip(tip_ids, dip_ids):
                    tip = lm[t]
                    dip = lm[d]
                    if t == mp_hands.HandLandmark.THUMB_TIP:
                        if hand_label == "Right" and tip.x > dip.x:
                            fingers_up += 1
                        elif hand_label == "Left" and tip.x < dip.x:
                            fingers_up += 1
                    else:
                        if tip.y < dip.y:
                            fingers_up += 1

                total_fingers += fingers_up

                # Hand center in pixels
                cx = int(sum([p.x for p in lm]) / len(lm) * w)
                cy = int(sum([p.y for p in lm]) / len(lm) * h)
                hands_to_draw.append((fingers_up, cx, cy))

        # Draw per-hand counts above hands 
        for count, cx, cy in hands_to_draw:
            text = str(count)
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 2
            thickness = 4
            (tw, th), _ = cv2.getTextSize(text, font, font_scale, thickness)
            text_x = cx - tw // 2  # center above hand
            text_y = cy - 50
            cv2.putText(frame, text, (text_x, text_y), font, font_scale, (0, 0, 255), thickness, cv2.LINE_AA)

        # Draw total count at top center
        total_text = f"Total: {total_fingers}"
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 1
        thickness = 3
        (tw, th), _ = cv2.getTextSize(total_text, font, font_scale, thickness)
        text_x = (w - tw) // 2  # center
        text_y = 50
        cv2.putText(frame, total_text, (text_x, text_y), font, font_scale, (0, 255, 0), thickness, cv2.LINE_AA)

        cv2.imshow("Webcam", frame)
        if cv2.waitKey(1) & 0xFF == 27:  # ESC to exit
            break

cap.release()
cv2.destroyAllWindows()
