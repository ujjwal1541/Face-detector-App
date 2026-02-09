# import cv2
# import numpy as np


# class FaceDetector:
#     """Handle face detection using OpenCV Haar Cascade"""

#     def __init__(self):
#         # Load the pre-trained Haar Cascade classifier for face detection
#         self.face_cascade = cv2.CascadeClassifier(
#             cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
#         )

#     def detect_faces(self, frame):
#         """
#         Detect faces in a frame

#         Args:
#             frame: BGR image from webcam

#         Returns:
#             List of (x, y, w, h) tuples representing face bounding boxes
#         """
#         # Convert to grayscale for better detection
#         gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

#         # Detect faces
#         faces = self.face_cascade.detectMultiScale(
#             gray,
#             scaleFactor=1.1,
#             minNeighbors=5,
#             minSize=(30, 30)
#         )

#         return faces

#     def draw_faces(self, frame, faces):
#         """
#         Draw bounding boxes around detected faces

#         Args:
#             frame: BGR image
#             faces: List of (x, y, w, h) tuples

#         Returns:
#             Frame with bounding boxes drawn
#         """
#         frame_copy = frame.copy()

#         for (x, y, w, h) in faces:
#             # Draw rectangle around face
#             cv2.rectangle(frame_copy, (x, y), (x + w, y + h), (0, 255, 0), 2)

#             # Add label
#             cv2.putText(
#                 frame_copy,
#                 'Face',
#                 (x, y - 10),
#                 cv2.FONT_HERSHEY_SIMPLEX,
#                 0.6,
#                 (0, 255, 0),
#                 2
#             )

#         return frame_copy

#     def extract_face(self, frame, face_rect):
#         """
#         Extract a face region from frame

#         Args:
#             frame: BGR image
#             face_rect: (x, y, w, h) tuple

#         Returns:
#             Cropped face image
#         """
#         x, y, w, h = face_rect
#         return frame[y:y+h, x:x+w].copy()
import cv2
import numpy as np
import dlib
import math


class FaceDetector:
    """Face detection + facial landmarks + head pose estimation"""

    def __init__(self):
        # Load Haar Cascade for face detection
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )

        # Load 68-point facial landmark predictor
        self.landmark_predictor = dlib.shape_predictor(
            "shape_predictor_68_face_landmarks.dat"
        )

    def detect_faces(self, frame):
        """
        Detect faces in a frame
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30)
        )

        return faces

    def draw_faces(self, frame, faces):
        """
        Draw faces, landmarks, yaw/pitch/roll, and guidance line
        """
        frame_copy = frame.copy()
        gray = cv2.cvtColor(frame_copy, cv2.COLOR_BGR2GRAY)

        for (x, y, w, h) in faces:
            # Draw face rectangle
            cv2.rectangle(frame_copy, (x, y), (x + w, y + h), (0, 255, 0), 2)

            # Convert to dlib rectangle
            dlib_rect = dlib.rectangle(x, y, x + w, y + h)

            # Get landmarks
            landmarks = self.landmark_predictor(gray, dlib_rect)

            # Draw landmarks
            for i in range(68):
                lx = landmarks.part(i).x
                ly = landmarks.part(i).y
                cv2.circle(frame_copy, (lx, ly), 1, (0, 0, 255), -1)

            # Estimate head pose
            self._estimate_head_pose(frame_copy, landmarks)

        return frame_copy

    def _estimate_head_pose(self, frame, landmarks):
        """
        Estimate yaw, pitch, roll and draw guidance line
        """

        # 2D image points
        image_points = np.array([
            (landmarks.part(30).x, landmarks.part(30).y),  # Nose tip
            (landmarks.part(8).x, landmarks.part(8).y),    # Chin
            (landmarks.part(36).x, landmarks.part(36).y),  # Left eye
            (landmarks.part(45).x, landmarks.part(45).y),  # Right eye
            (landmarks.part(48).x, landmarks.part(48).y),  # Left mouth
            (landmarks.part(54).x, landmarks.part(54).y)   # Right mouth
        ], dtype="double")

        # 3D model points
        model_points = np.array([
            (0.0, 0.0, 0.0),          # Nose tip
            (0.0, -330.0, -65.0),     # Chin
            (-225.0, 170.0, -135.0),  # Left eye
            (225.0, 170.0, -135.0),   # Right eye
            (-150.0, -150.0, -125.0), # Left mouth
            (150.0, -150.0, -125.0)   # Right mouth
        ])

        h, w = frame.shape[:2]
        focal_length = w
        center = (w / 2, h / 2)

        camera_matrix = np.array([
            [focal_length, 0, center[0]],
            [0, focal_length, center[1]],
            [0, 0, 1]
        ], dtype="double")

        dist_coeffs = np.zeros((4, 1))

        success, rotation_vector, translation_vector = cv2.solvePnP(
            model_points,
            image_points,
            camera_matrix,
            dist_coeffs,
            flags=cv2.SOLVEPNP_ITERATIVE
        )

        # Convert rotation vector to Euler angles
        rmat, _ = cv2.Rodrigues(rotation_vector)
        angles, _, _, _, _, _ = cv2.RQDecomp3x3(rmat)

        pitch, yaw, roll = angles

        # Nose direction line
        nose_point = (int(image_points[0][0]), int(image_points[0][1]))
        length = 100
        x2 = int(nose_point[0] + length * math.sin(yaw))
        y2 = int(nose_point[1] - length * math.sin(pitch))

        # Decide direction
        if yaw < -15:
            status = "LOOK FRONT (LEFT)"
            color = (0, 0, 255)
        elif yaw > 15:
            status = "LOOK FRONT (RIGHT)"
            color = (0, 0, 255)
        else:
            status = "LOOKING FRONT"
            color = (0, 255, 0)

        # Draw direction line
        cv2.line(frame, nose_point, (x2, y2), color, 3)

        # Display angles
        cv2.putText(
            frame,
            f"Yaw:{yaw:.1f} Pitch:{pitch:.1f} Roll:{roll:.1f}",
            (20, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        # Display instruction
        cv2.putText(
            frame,
            status,
            (20, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            color,
            2
        )

    def extract_face(self, frame, face_rect):
        """
        Extract face ROI
        """
        x, y, w, h = face_rect
        return frame[y:y + h, x:x + w].copy()
