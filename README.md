# AI Virtual Volume Control Using Hand Gestures

A real-time Windows desktop application that uses a webcam, OpenCV, and
MediaPipe hand tracking to control the actual system volume based on the
distance between your thumb tip and index fingertip.

---

## 1. Project Overview

This project is a computer-vision / AI mini-project built for a college
Artificial Intelligence / Computer Vision course. It uses a standard
laptop or USB webcam to track a user's hand in real time, measures the
pixel distance between the thumb tip and index fingertip, and maps that
distance to a 0-100% volume level, which is then applied to the real
Windows system volume.

## 2. Problem Statement

Traditional volume control requires physical contact with a keyboard,
mouse, or physical volume knob/slider. This is inconvenient in situations
such as presentations, cooking, exercising, or when a user simply wants a
more natural, touchless way to adjust their computer's volume.

## 3. Objective

To design and implement a touchless, gesture-based volume control system
that:
- Detects a human hand in real time using a standard webcam.
- Tracks the thumb and index fingertip positions.
- Converts the distance between these two fingertips into a volume level.
- Applies that volume level to the actual Windows operating system,
  entirely using on-device processing.

## 4. Features

- Real-time webcam capture with error handling.
- Real-time hand detection and 21-point landmark tracking via MediaPipe.
- Thumb-tip and index-fingertip identification and highlighting.
- Live thumb-index distance calculation, displayed on screen.
- Distance-to-volume mapping with configurable minimum/maximum thresholds.
- Exponential smoothing to avoid jittery, unstable volume changes.
- Debounced updates so the Windows volume API is not called excessively.
- Real Windows system volume control via `pycaw` (not a simulated/fake bar).
- Volume strictly clamped between 0% and 100%.
- Volume does **not** change when no hand is visible in frame.
- Clear on-screen message when no hand is detected.
- Clear on-screen error message if the webcam cannot be accessed.
- Modern, dark-themed custom UI (not a bare OpenCV window) with a live
  volume bar, distance readout, gesture instructions, and camera status.
- Press **Q** at any time to exit the application cleanly.

## 5. How It Works

1. `main.py` opens the default webcam using OpenCV and starts a
   continuous capture loop.
2. Each frame is passed to `hand_detector.py`, which runs it through
   MediaPipe Hands to detect up to one hand and its 21 landmarks.
3. The pixel coordinates of the thumb tip (landmark 4) and index
   fingertip (landmark 8) are extracted, and the Euclidean distance
   between them is calculated.
4. `volume_controller.py` maps that distance to a 0-100% value using the
   `MIN_HAND_DISTANCE` / `MAX_HAND_DISTANCE` thresholds from `config.py`,
   applies exponential smoothing, and — if the change is significant
   enough and enough time has passed — sends the new level to the real
   Windows master volume endpoint via `pycaw`.
5. `main.py` renders a dark, modern UI: the webcam feed with hand
   landmarks and highlighted fingertips on the left, and an information
   panel (title, volume %, animated volume bar, distance, gesture label,
   hand status, camera status, and exit instructions) on the right.
6. When no hand is visible, the volume is left completely unchanged and
   the panel shows "Show your hand to the camera".
7. Pressing **Q** closes the webcam and exits the application.

## 6. Gesture Controls

| Gesture                          | Result           |
|-----------------------------------|-------------------|
| Thumb and index finger close together | Low volume (~0%)  |
| Thumb and index finger far apart      | High volume (~100%) |
| No hand visible                       | Volume stays unchanged |
| Press **Q**                           | Exit application |

## 7. Volume Mapping

The distance between the thumb tip and index fingertip (in pixels) is
linearly mapped to a 0-100% volume range, then clamped and smoothed:

```
percent = (distance - MIN_HAND_DISTANCE) / (MAX_HAND_DISTANCE - MIN_HAND_DISTANCE) * 100
percent = clamp(percent, 0, 100)
```

The result is then passed through exponential smoothing:

```
smoothed = alpha * new_percent + (1 - alpha) * previous_smoothed
```

`MIN_HAND_DISTANCE`, `MAX_HAND_DISTANCE`, and the smoothing factor
(`alpha`) are all configurable in `config.py` — see Section 18.

## 8. Technologies Used

- **Python 3** — core application language
- **OpenCV** (`opencv-python`) — webcam capture and custom UI rendering
- **MediaPipe** — real-time, on-device hand landmark detection
- **NumPy** — canvas/array operations for the UI
- **pycaw** + **comtypes** — real Windows Core Audio volume control

All processing is local; no cloud services or paid APIs are used.

## 9. Project Structure

```
Zafir-AI-Virtual-Volume-Control/
├── main.py                # Application loop and UI rendering
├── hand_detector.py        # MediaPipe hand tracking wrapper
├── volume_controller.py    # Windows volume control (pycaw)
├── config.py               # All configurable settings
├── requirements.txt        # Python dependencies
├── README.md                # This file
├── LICENSE                  # MIT License
├── .gitignore
├── assets/                  # Reserved for optional icons/images used by the UI
└── screenshots/              # Reserved for screenshots of the running app
```

## 10. Requirements

- Windows 10 or 11 (required for real system-volume control via `pycaw`)
- Python 3.9 or newer
- A working webcam
- Packages listed in `requirements.txt`

## 11. Installation

1. Download and extract the project ZIP (e.g. using ZArchiver on mobile,
   or any standard unzip tool on desktop).
2. Open the extracted `Zafir-AI-Virtual-Volume-Control` folder in
   **VS Code** (or your preferred editor).
3. Open a terminal in the project folder and create a virtual environment
   (recommended, optional):
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
4. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

## 12. Running Instructions

From the project folder, run:

```
python main.py
```

A window titled **"AI Virtual Volume Control"** will open, showing your
webcam feed on the left and the control panel on the right.

## 13. Usage

1. Allow the application to access your webcam if prompted by Windows.
2. Hold one hand up in front of the camera so MediaPipe can detect it.
3. Pinch your thumb and index finger together to lower the volume, and
   spread them apart to raise it.
4. Watch the live distance, volume percentage, and animated volume bar
   update in the side panel.
5. Press **Q** at any time to close the application.

## 14. Troubleshooting

- **"Unable to access webcam..." message appears:**
  Make sure no other application is using the camera, that the correct
  `CAMERA_INDEX` is set in `config.py`, and that your OS camera privacy
  settings allow desktop apps to use the camera.
- **Volume does not change on Windows:**
  Confirm you are running on Windows (pycaw does not work on macOS/Linux)
  and that `pycaw` and `comtypes` installed correctly. Also check that no
  other application has exclusive control of the audio device.
- **Hand is not detected:**
  Ensure good, even lighting, keep your whole hand within the frame, and
  try adjusting `MIN_DETECTION_CONFIDENCE` in `config.py` to a lower value.
- **Volume changes feel too sensitive or too slow:**
  Adjust `SMOOTHING_FACTOR`, `MIN_HAND_DISTANCE`, and `MAX_HAND_DISTANCE`
  in `config.py`.
- **Low frame rate / laggy UI:**
  Lower `FRAME_WIDTH` / `FRAME_HEIGHT` in `config.py`, or close other
  camera/GPU-intensive applications.

## 15. Windows Compatibility

Real system-volume control depends on `pycaw`, which uses the Windows
Core Audio APIs and only works on **Windows**. The webcam capture and
hand-tracking logic (OpenCV + MediaPipe) are cross-platform, but the
`VolumeController` will simply skip real volume changes if `pycaw` is
unavailable (e.g. running on a non-Windows OS). This project has not been
tested on physical Windows hardware by the author beyond development and
review of the code; results may vary depending on your specific webcam,
lighting conditions, and system configuration.

## 16. Privacy

All webcam capture and hand-tracking processing happens **entirely on
your local machine** using OpenCV and MediaPipe. No video frames,
images, or hand-landmark data are recorded to disk, transmitted over the
network, or uploaded to any server or third-party/cloud service.

## 17. Author Information

- **Name:** Zafir Khan
- **Email:** 2008zafirkhan@gmail.com
- **LinkedIn:** https://www.linkedin.com/in/zafir-khan-0b2098423/

## 18. Configuration / Editing Guide

All tunable settings live in `config.py`:

| Setting | Purpose |
|---|---|
| `CAMERA_INDEX` | Which webcam to use (0, 1, 2, ...) |
| `FRAME_WIDTH`, `FRAME_HEIGHT` | Requested webcam resolution |
| `MAX_NUM_HANDS` | Maximum number of hands MediaPipe should track |
| `MIN_DETECTION_CONFIDENCE`, `MIN_TRACKING_CONFIDENCE` | MediaPipe sensitivity |
| `MIN_HAND_DISTANCE`, `MAX_HAND_DISTANCE` | Pixel distance mapped to 0% / 100% volume |
| `SMOOTHING_FACTOR` | Exponential smoothing strength (0-1) |
| `VOLUME_CHANGE_THRESHOLD` | Minimum % change before updating real volume |
| `VOLUME_UPDATE_INTERVAL` | Minimum seconds between real volume updates |
| `WINDOW_NAME`, `APP_TITLE` | Window title and on-screen app title |
| `COLOR_*` | Dark-theme UI colors (BGR format) |
| `SIDE_PANEL_WIDTH` | Width of the information panel, in pixels |
| `AUTHOR_*` | Author name / email / LinkedIn shown in project metadata |

Simply edit the relevant value(s) in `config.py` and re-run `main.py` —
no other files need to be changed for basic tuning.

## 19. License

This project is licensed under the **MIT License** — see the `LICENSE`
file for the full text. In short: you're free to use, copy, modify, and
distribute this code (including for commercial purposes), as long as the
original copyright notice is retained. It is provided "as is," without
warranty of any kind.

---

*This is an academic / portfolio project. It has been checked for
code-level consistency (imports, file paths, method signatures, and
logic flow) but has not been claimed to be 100% accurate, production
ready, or verified on physical webcam/audio hardware beyond the author's
own review.*
