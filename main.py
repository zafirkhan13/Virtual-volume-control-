"""
main.py

AI Virtual Volume Control Using Hand Gestures
Author: Zafir Khan (2008zafirkhan@gmail.com)
LinkedIn: https://www.linkedin.com/in/zafir-khan-0b2098423/

Application entry point. Captures webcam frames, runs real-time MediaPipe
hand detection, maps the thumb-index fingertip distance to a 0-100% volume
value, applies it to the real Windows system volume via VolumeController,
and renders a modern dark-themed UI on top of the webcam feed.

Privacy: all video capture and hand-tracking processing happens locally on
this machine. No video, images, or landmark data are recorded, saved, or
uploaded anywhere.
"""

import sys

import cv2
import numpy as np

import config
from hand_detector import HandDetector
from volume_controller import VolumeController


def draw_rounded_rect(img, top_left, bottom_right, color, radius=12, thickness=-1):
    """Draw a filled (thickness=-1) or outlined rounded rectangle on img."""
    x1, y1 = top_left
    x2, y2 = bottom_right
    radius = max(0, min(radius, (x2 - x1) // 2, (y2 - y1) // 2))

    if thickness < 0:
        cv2.rectangle(img, (x1 + radius, y1), (x2 - radius, y2), color, -1)
        cv2.rectangle(img, (x1, y1 + radius), (x2, y2 - radius), color, -1)
        cv2.circle(img, (x1 + radius, y1 + radius), radius, color, -1)
        cv2.circle(img, (x2 - radius, y1 + radius), radius, color, -1)
        cv2.circle(img, (x1 + radius, y2 - radius), radius, color, -1)
        cv2.circle(img, (x2 - radius, y2 - radius), radius, color, -1)
    else:
        cv2.line(img, (x1 + radius, y1), (x2 - radius, y1), color, thickness)
        cv2.line(img, (x1 + radius, y2), (x2 - radius, y2), color, thickness)
        cv2.line(img, (x1, y1 + radius), (x1, y2 - radius), color, thickness)
        cv2.line(img, (x2, y1 + radius), (x2, y2 - radius), color, thickness)
        cv2.ellipse(img, (x1 + radius, y1 + radius), (radius, radius), 180, 0, 90, color, thickness)
        cv2.ellipse(img, (x2 - radius, y1 + radius), (radius, radius), 270, 0, 90, color, thickness)
        cv2.ellipse(img, (x1 + radius, y2 - radius), (radius, radius), 90, 0, 90, color, thickness)
        cv2.ellipse(img, (x2 - radius, y2 - radius), (radius, radius), 0, 0, 90, color, thickness)


def put_text(img, text, org, scale, color, thickness=1, font=cv2.FONT_HERSHEY_SIMPLEX):
    cv2.putText(img, text, org, font, scale, color, thickness, cv2.LINE_AA)


class VolumeApp:
    """Top-level application: owns the camera, detector, controller, and UI."""

    def __init__(self):
        self.detector = HandDetector()
        self.volume_controller = VolumeController()
        self.cap = None

        self.current_distance = None
        self.current_percent = 0.0
        self.camera_online = False

    # ------------------------------------------------------------------
    # Camera
    # ------------------------------------------------------------------
    def _init_camera(self):
        self.cap = cv2.VideoCapture(config.CAMERA_INDEX)
        if self.cap is not None:
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)

        self.camera_online = bool(self.cap and self.cap.isOpened())
        return self.camera_online

    # ------------------------------------------------------------------
    # UI drawing
    # ------------------------------------------------------------------
    def _build_canvas(self, frame):
        """Compose the webcam frame with a dark side panel into one canvas."""
        frame_h, frame_w = frame.shape[:2]
        panel_w = config.SIDE_PANEL_WIDTH
        canvas_w = frame_w + panel_w
        canvas_h = frame_h

        canvas = np.full((canvas_h, canvas_w, 3), config.COLOR_BACKGROUND, dtype=np.uint8)
        canvas[0:frame_h, 0:frame_w] = frame

        panel_x1 = frame_w
        draw_rounded_rect(
            canvas, (panel_x1 + 10, 10), (canvas_w - 10, canvas_h - 10),
            config.COLOR_PANEL, radius=16, thickness=-1,
        )
        draw_rounded_rect(
            canvas, (panel_x1 + 10, 10), (canvas_w - 10, canvas_h - 10),
            config.COLOR_PANEL_BORDER, radius=16, thickness=1,
        )

        return canvas, panel_x1 + 34

    def _draw_side_panel(self, canvas, text_x):
        right_edge = canvas.shape[1] - 34

        y = 55
        put_text(canvas, config.APP_TITLE, (text_x, y), 0.6, config.COLOR_ACCENT, 2)

        y += 20
        cv2.line(canvas, (text_x, y), (right_edge, y), config.COLOR_PANEL_BORDER, 1)

        # Large volume percentage
        y += 70
        put_text(canvas, "VOLUME", (text_x, y - 40), 0.5, config.COLOR_TEXT_SECONDARY, 1)
        put_text(canvas, f"{int(round(self.current_percent))}%", (text_x, y), 1.6,
                  config.COLOR_TEXT_PRIMARY, 3)

        # Animated volume bar
        bar_x1, bar_y1 = text_x, y + 30
        bar_x2, bar_y2 = right_edge, bar_y1 + 26
        draw_rounded_rect(canvas, (bar_x1, bar_y1), (bar_x2, bar_y2), (50, 50, 50), radius=13, thickness=-1)
        fill_width = int((bar_x2 - bar_x1) * (self.current_percent / 100.0))
        if fill_width > 0:
            fill_x2 = bar_x1 + max(fill_width, 26)
            draw_rounded_rect(canvas, (bar_x1, bar_y1), (min(fill_x2, bar_x2), bar_y2),
                               config.COLOR_ACCENT, radius=13, thickness=-1)

        # Distance
        y = bar_y2 + 45
        dist_text = f"{int(self.current_distance)} px" if self.current_distance else "--"
        put_text(canvas, "DISTANCE", (text_x, y - 18), 0.45, config.COLOR_TEXT_SECONDARY, 1)
        put_text(canvas, dist_text, (text_x, y + 12), 0.7, config.COLOR_TEXT_PRIMARY, 2)

        # Gesture label
        y += 55
        put_text(canvas, "GESTURE", (text_x, y - 18), 0.45, config.COLOR_TEXT_SECONDARY, 1)
        put_text(canvas, "Thumb + Index Distance", (text_x, y + 12), 0.55, config.COLOR_TEXT_PRIMARY, 1)

        # Hand status
        y += 55
        hand_ok = self.detector.hand_detected()
        status_color = config.COLOR_SUCCESS if hand_ok else config.COLOR_WARNING
        status_text = "Hand detected" if hand_ok else "Show your hand to the camera"
        put_text(canvas, "STATUS", (text_x, y - 18), 0.45, config.COLOR_TEXT_SECONDARY, 1)
        put_text(canvas, status_text, (text_x, y + 12), 0.5, status_color, 1)

        # Camera status
        y += 55
        cam_color = config.COLOR_SUCCESS if self.camera_online else config.COLOR_ERROR
        cam_text = "CAMERA: ONLINE" if self.camera_online else "CAMERA: OFFLINE"
        put_text(canvas, cam_text, (text_x, y), 0.55, cam_color, 2)

        # Footer instructions
        footer_y = canvas.shape[0] - 90
        cv2.line(canvas, (text_x, footer_y - 20), (right_edge, footer_y - 20),
                  config.COLOR_PANEL_BORDER, 1)
        put_text(canvas, "Move thumb and index apart to raise volume",
                  (text_x, footer_y + 5), 0.4, config.COLOR_TEXT_SECONDARY, 1)
        put_text(canvas, "Bring them together to lower volume",
                  (text_x, footer_y + 25), 0.4, config.COLOR_TEXT_SECONDARY, 1)
        put_text(canvas, "Press Q to quit", (text_x, footer_y + 50), 0.5, config.COLOR_ACCENT, 1)

    def _draw_fingertip_overlay(self, frame, thumb_point, index_point):
        if thumb_point:
            cv2.circle(frame, thumb_point, 10, config.COLOR_FINGERTIP_THUMB, -1)
            cv2.circle(frame, thumb_point, 12, config.COLOR_TEXT_PRIMARY, 1)
        if index_point:
            cv2.circle(frame, index_point, 10, config.COLOR_FINGERTIP_INDEX, -1)
            cv2.circle(frame, index_point, 12, config.COLOR_TEXT_PRIMARY, 1)
        if thumb_point and index_point:
            cv2.line(frame, thumb_point, index_point, config.COLOR_LINE, 2)
            mid_x = (thumb_point[0] + index_point[0]) // 2
            mid_y = (thumb_point[1] + index_point[1]) // 2
            if self.current_distance is not None:
                put_text(frame, f"{int(self.current_distance)} px", (mid_x + 10, mid_y - 10),
                          0.55, config.COLOR_TEXT_PRIMARY, 2)

    def _show_camera_error(self):
        error_frame = np.full((480, 720, 3), config.COLOR_BACKGROUND, dtype=np.uint8)
        put_text(error_frame, "Unable to access webcam. Please check your",
                  (30, 220), 0.7, config.COLOR_ERROR, 2)
        put_text(error_frame, "camera connection and permissions.",
                  (30, 255), 0.7, config.COLOR_ERROR, 2)
        put_text(error_frame, "Press any key to exit", (30, 320), 0.55, config.COLOR_TEXT_SECONDARY, 1)
        cv2.imshow(config.WINDOW_NAME, error_frame)
        cv2.waitKey(0)

    # ------------------------------------------------------------------
    # Main loop
    # ------------------------------------------------------------------
    def run(self):
        if not self._init_camera():
            self._show_camera_error()
            self.cleanup()
            return

        cv2.namedWindow(config.WINDOW_NAME, cv2.WINDOW_NORMAL)

        while True:
            success, frame = self.cap.read()
            if not success or frame is None:
                self.camera_online = False
                self._show_camera_error()
                break

            self.camera_online = True
            frame = cv2.flip(frame, 1)
            frame = self.detector.find_hands(frame, draw_landmarks=True)

            thumb_point, index_point = self.detector.get_thumb_index_points(frame)
            distance = self.detector.calculate_distance(thumb_point, index_point)

            if distance is not None:
                self.current_distance = distance
                target_percent = self.volume_controller.distance_to_percent(distance)
                smoothed = self.volume_controller.smooth(target_percent)
                self.current_percent = smoothed
                self.volume_controller.set_volume(smoothed)
                self._draw_fingertip_overlay(frame, thumb_point, index_point)
            # If no hand is detected, current_percent / current_distance are
            # left untouched and set_volume() is simply not called, so the
            # system volume does not change while no hand is visible.

            canvas, text_x = self._build_canvas(frame)
            self._draw_side_panel(canvas, text_x)

            cv2.imshow(config.WINDOW_NAME, canvas)

            key = cv2.waitKey(1) & 0xFF
            if key in (ord('q'), ord('Q')):
                break

        self.cleanup()

    def cleanup(self):
        if self.cap is not None:
            self.cap.release()
        cv2.destroyAllWindows()
        self.detector.close()
        self.volume_controller.close()


def main():
    app = VolumeApp()
    try:
        app.run()
    except KeyboardInterrupt:
        pass
    finally:
        app.cleanup()
        sys.exit(0)


if __name__ == "__main__":
    main()
