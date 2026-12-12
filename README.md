# Real-Time AI Gym Coach

An AI-powered fitness assistant that uses computer vision to track body posture, count repetitions, and provide real-time form feedback during workouts.

## Features
- **Real-Time Pose Estimation:** Tracks key body landmarks via webcam feed.
- **Automated Rep Counting:** Calculates joint angles to accurately count exercise repetitions.
- **Form Correction:** Provides instant visual/audio cues when posture deviates from proper form.
- **Multi-Exercise Support:** Supports squats, push-ups, bicep curls, and lunges.

## Tech Stack
- **Language:** Python 3.9+
- **Computer Vision:** OpenCV, MediaPipe
- **Web Interface:** Streamlit (`streamlit-webrtc`)
- **Math/Data:** NumPy

## Setup & Usage

1. **Clone the repository**
   ```bash
   git clone [https://github.com/yourusername/ai-gym-coach.git](https://github.com/yourusername/ai-gym-coach.git)
   cd ai-gym-coach