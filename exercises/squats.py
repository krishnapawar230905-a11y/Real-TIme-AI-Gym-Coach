import mediapipe as mp
from .base import BaseExercise

mp_pose = mp.solutions.pose

class SquatsDetector(BaseExercise):
    def __init__(self):
        super().__init__()
        self.stage = "up"

    def process(self, landmarks):
        # Extract coordinates for Left Hip, Knee, and Ankle
        hip = [
            landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].x,
            landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].y
        ]
        knee = [
            landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].x,
            landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].y
        ]
        ankle = [
            landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].x,
            landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].y
        ]

        angle = self.calculate_angle(hip, knee, ankle)

        # Squat state machine
        if angle < 95:
            self.stage = "down"
            self.feedback = "Good depth! Push up"
        elif angle > 160 and self.stage == "down":
            self.stage = "up"
            self.counter += 1
            self.feedback = "Rep counted!"
        elif angle > 95 and angle < 150 and self.stage == "up":
            self.feedback = "Go lower"

        return {
            "reps": self.counter,
            "stage": self.stage,
            "angle": round(angle, 1),
            "feedback": self.feedback
        }