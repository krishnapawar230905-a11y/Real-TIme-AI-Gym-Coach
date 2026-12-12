import numpy as np

class BaseExercise:
    def __init__(self):
        self.counter = 0
        self.stage = None  # e.g., "up" or "down"
        self.feedback = "Start exercising"

    @staticmethod
    def calculate_angle(a, b, c) -> float:
        """Calculates the angle (in degrees) at point b given points a, b, c."""
        a = np.array(a)
        b = np.array(b)
        c = np.array(c)

        radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
        angle = np.abs(radians * 180.0 / np.pi)

        if angle > 180.0:
            angle = 360.0 - angle
        return angle

    def process(self, landmarks):
        """Override this method in each specific exercise class."""
        raise NotImplementedError("Subclasses must implement process()")