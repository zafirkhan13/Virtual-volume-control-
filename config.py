"""
config.py

Central configuration for AI Virtual Volume Control Using Hand Gestures.
Edit the values below to tune camera behavior, hand-detection sensitivity,
gesture-to-volume mapping, smoothing, and UI appearance.
"""

# ---------------------------------------------------------------------------
# Camera Settings
# ---------------------------------------------------------------------------
CAMERA_INDEX = 0            # Change if you have multiple webcams (0, 1, 2 ...)
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720

# ---------------------------------------------------------------------------
# MediaPipe Hand Detection Settings
# ---------------------------------------------------------------------------
MAX_NUM_HANDS = 1
MIN_DETECTION_CONFIDENCE = 0.7
MIN_TRACKING_CONFIDENCE = 0.7

# ---------------------------------------------------------------------------
# Gesture / Distance Settings
# ---------------------------------------------------------------------------
# Distance (in pixels, at FRAME_WIDTH x FRAME_HEIGHT) between the thumb tip
# and index fingertip that should map to 0% and 100% volume respectively.
# If your camera resolution or typical hand distance from the camera is
# different, adjust these two values until the mapping feels natural.
MIN_HAND_DISTANCE = 25       # pixels -> ~0% volume
MAX_HAND_DISTANCE = 200      # pixels -> ~100% volume

# ---------------------------------------------------------------------------
# Smoothing / Debounce Settings
# ---------------------------------------------------------------------------
# Exponential smoothing factor in the range (0, 1]. Higher values make the
# volume respond faster but jitter more; lower values are smoother but lag
# slightly behind the hand.
SMOOTHING_FACTOR = 0.25

# Minimum change (in volume percentage points) required before the system
# volume is actually updated again. Prevents unnecessary/noisy calls to the
# Windows Core Audio API.
VOLUME_CHANGE_THRESHOLD = 1

# Minimum time, in seconds, between two consecutive system volume updates.
VOLUME_UPDATE_INTERVAL = 0.05

# ---------------------------------------------------------------------------
# UI Settings
# ---------------------------------------------------------------------------
WINDOW_NAME = "AI Virtual Volume Control"
APP_TITLE = "AI VIRTUAL VOLUME CONTROL"

# Dark theme color palette. NOTE: OpenCV uses BGR (not RGB) color order.
COLOR_BACKGROUND = (24, 24, 24)
COLOR_PANEL = (34, 34, 34)
COLOR_PANEL_BORDER = (60, 60, 60)
COLOR_ACCENT = (255, 178, 60)          # soft blue accent used for highlights
COLOR_TEXT_PRIMARY = (240, 240, 240)
COLOR_TEXT_SECONDARY = (160, 160, 160)
COLOR_SUCCESS = (120, 200, 120)
COLOR_WARNING = (90, 170, 240)
COLOR_ERROR = (80, 80, 230)
COLOR_FINGERTIP_THUMB = (120, 200, 120)
COLOR_FINGERTIP_INDEX = (80, 160, 240)
COLOR_LINE = (255, 178, 60)

SIDE_PANEL_WIDTH = 340        # width, in pixels, of the right-hand info panel

# ---------------------------------------------------------------------------
# Author Information
# ---------------------------------------------------------------------------
AUTHOR_NAME = "Zafir Khan"
AUTHOR_EMAIL = "2008zafirkhan@gmail.com"
AUTHOR_LINKEDIN = "https://www.linkedin.com/in/zafir-khan-0b2098423/"
