import base64
import time
import streamlit as st
import cv2
import mediapipe as mp
from database import init_db, register_user, verify_user
from exercises.squats import SquatsDetector

# 1. Page config & CSS
st.set_page_config(page_title="AI Gym Trainer", layout="wide")
init_db()

with open("styles.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# 2. Session Defaults
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""
if "run_camera" not in st.session_state:
    st.session_state.run_camera = False


# 3. Login Form UI
def show_login_ui():
    st.title("AI Real-time Gym Trainer")
    tab1, tab2 = st.tabs(["Login", "Register"])

    with tab1:
        with st.form("login_form"):
            user = st.text_input("Username")
            pwd = st.text_input("Password", type="password")
            if st.form_submit_button("Login"):
                if verify_user(user, pwd):
                    st.session_state.logged_in = True
                    st.session_state.username = user
                    st.rerun()
                else:
                    st.error("Invalid username or password.")

    with tab2:
        with st.form("register_form"):
            new_user = st.text_input("Choose Username")
            new_pwd = st.text_input("Choose Password", type="password")
            if st.form_submit_button("Create Account"):
                if register_user(new_user, new_pwd):
                    st.success("Account created! Switch to Login tab.")
                else:
                    st.error("Username already exists.")


# 4. Main App (Sidebar + Video Section)
def show_main_app():
    # Sidebar UI
    st.sidebar.title(f"Welcome, {st.session_state.username}")
    exercise_choice = st.sidebar.selectbox("Select Exercise", ["Squats"])
    camera_index = st.sidebar.selectbox("Camera Index", [0, 1, 2], index=0)

    if st.sidebar.button("Start Camera"):
        st.session_state.run_camera = True
    if st.sidebar.button("Stop Camera"):
        st.session_state.run_camera = False

    st.sidebar.divider()
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.run_camera = False
        st.rerun()

    # Main Video Section
    st.header(f"Live Workout: {exercise_choice}")
    col1, col2 = st.columns([3, 1])
    video_placeholder = col1.empty()
    metrics_placeholder = col2.empty()

    if st.session_state.run_camera:
        mp_pose = mp.solutions.pose
        mp_drawing = mp.solutions.drawing_utils
        detector = SquatsDetector()

        cap = cv2.VideoCapture(camera_index)
        if not cap.isOpened():
            st.error(f"Camera {camera_index} could not be opened. Try selecting a different Camera Index in the sidebar.")
            st.session_state.run_camera = False
            return

        try:
            with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
                while cap.isOpened() and st.session_state.run_camera:
                    ret, frame = cap.read()
                    if not ret:
                        st.error("Could not read frame from webcam. Try another Camera Index.")
                        break

                    # Resize frame for smooth streaming
                    frame = cv2.resize(frame, (640, 480))

                    # Convert BGR to RGB for MediaPipe
                    image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    results = pose.process(image)

                    stats = {
                        "reps": detector.counter,
                        "stage": detector.stage,
                        "angle": 0,
                        "feedback": "Step into frame"
                    }

                    if results.pose_landmarks:
                        mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)
                        stats = detector.process(results.pose_landmarks.landmark)

                    # Encode frame as base64 JPEG so Chrome renders it reliably
                    bgr_out = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
                    _, buffer = cv2.imencode(".jpg", bgr_out, [cv2.IMWRITE_JPEG_QUALITY, 75])
                    b64_frame = base64.b64encode(buffer).decode("utf-8")

                    video_placeholder.markdown(
                        f'<img src="data:image/jpeg;base64,{b64_frame}" style="width:100%; border-radius:10px;" />',
                        unsafe_allow_html=True,
                    )
                    metrics_placeholder.markdown(f"""
                        <div class="metric-card"><h3>REPS</h3><p>{stats['reps']}</p></div><br>
                        <div class="metric-card"><h3>STAGE</h3><p>{stats['stage'].upper()}</p></div><br>
                        <div class="metric-card"><h3>KNEE ANGLE</h3><p>{stats['angle']}°</p></div><br>
                        <div class="metric-card"><h3>FEEDBACK</h3><p style="font-size:1.1rem;">{stats['feedback']}</p></div>
                    """, unsafe_allow_html=True)

                    time.sleep(0.03)
        finally:
            cap.release()
    else:
        st.info("Click **Start Camera** in the sidebar to begin your workout.")


# Entry point
if st.session_state.logged_in:
    show_main_app()
else:
    show_login_ui()