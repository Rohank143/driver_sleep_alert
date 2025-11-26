import cv2
import time
from detection.face_detector import FaceDetector
from detection.eye_detector import EyeDetector
from detection.glasses_detector import GlassesDetector
from utils.alarm import Alarm
from utils.helpers import setup_logger

def main():
    # Setup Logger
    logger = setup_logger("logs/events.log")
    logger.info("System Started (MediaPipe Mode)")

    # Initialize Detectors
    face_detector = FaceDetector()
    eye_detector = EyeDetector(ear_threshold=0.25, consecutive_frames=20)
    glasses_detector = GlassesDetector()
    alarm = Alarm()

    # Open Webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        logger.error("Could not open webcam.")
        return

    logger.info("Webcam opened. Press 'q' to exit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Flip frame for mirror view
        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape

        # Detect Face
        landmarks = face_detector.detect(frame)

        status = "Awake"
        glasses_status = "Unknown"
        ear_value = 0.0

        if landmarks:
            # Get Eye Landmarks
            left_eye, right_eye = eye_detector.get_eye_landmarks(landmarks, (h, w, 3))
            
            # Check Drowsiness
            is_drowsy, ear_value = eye_detector.check_drowsiness(left_eye, right_eye)
            
            # Detect Glasses
            glasses_status = glasses_detector.detect(frame, landmarks)

            # Draw Eyes
            for (x, y) in left_eye + right_eye:
                cv2.circle(frame, (x, y), 2, (0, 255, 0), -1)

            # Handle Alert
            if is_drowsy:
                status = "DROWSY!"
                alarm.start()
                cv2.putText(frame, "DROWSINESS DETECTED!", (10, 100),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
                logger.warning(f"Drowsiness detected! EAR: {ear_value:.2f}")
            else:
                alarm.stop()

        # Display Info
        cv2.putText(frame, f"EAR: {ear_value:.2f}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, f"Status: {status}", (10, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0) if status == "Awake" else (0, 0, 255), 2)
        cv2.putText(frame, f"Glasses: {glasses_status}", (10, 90),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

        cv2.imshow("Driver Sleep Alert System", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    alarm.stop()
    logger.info("System Stopped")

if __name__ == "__main__":
    main()
