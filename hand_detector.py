"""
hand_detector.py

Wraps MediaPipe Hands to provide real-time hand-landmark detection and
convenience helpers for locating the thumb tip / index fingertip and the
pixel distance between them. All processing runs locally on-device.
"""

import math

import cv2
import mediapipe as mp

import config


class HandDetector:
    """Thin wrapper around MediaPipe Hands focused on fingertip tracking."""

    THUMB_TIP_ID = 4
    INDEX_TIP_ID = 8

    def __init__(self,
                 max_num_hands=config.MAX_NUM_HANDS,
                 min_detection_confidence=config.MIN_DETECTION_CONFIDENCE,
                 min_tracking_confidence=config.MIN_TRACKING_CONFIDENCE):
        self._mp_hands = mp.solutions.hands
        self._mp_drawing = mp.solutions.drawing_utils
        self._mp_styles = mp.solutions.drawing_styles

        self.hands = self._mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_num_hands,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )

        self._results = None

    def find_hands(self, frame, draw_landmarks=True):
        """Run hand detection on a BGR frame and optionally draw landmarks.

        Returns the same frame (modified in place if draw_landmarks=True)
        so callers can chain this into their rendering pipeline.
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb_frame.flags.writeable = False
        self._results = self.hands.process(rgb_frame)

        if draw_landmarks and self._results.multi_hand_landmarks:
            for hand_landmarks in self._results.multi_hand_landmarks:
                self._mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self._mp_hands.HAND_CONNECTIONS,
                    self._mp_styles.get_default_hand_landmarks_style(),
                    self._mp_styles.get_default_hand_connections_style(),
                )
        return frame

    def hand_detected(self):
        """Return True if at least one hand was detected in the last frame."""
        return bool(self._results and self._results.multi_hand_landmarks)

    def get_landmark_positions(self, frame, hand_index=0):
        """Return a list of (landmark_id, x_px, y_px) for the requested hand."""
        positions = []
        if not self.hand_detected():
            return positions

        if hand_index >= len(self._results.multi_hand_landmarks):
            return positions

        height, width = frame.shape[:2]
        hand_landmarks = self._results.multi_hand_landmarks[hand_index]

        for landmark_id, landmark in enumerate(hand_landmarks.landmark):
            x_px, y_px = int(landmark.x * width), int(landmark.y * height)
            positions.append((landmark_id, x_px, y_px))

        return positions

    def get_thumb_index_points(self, frame, hand_index=0):
        """Return ((thumb_x, thumb_y), (index_x, index_y)).

        Either element is None if no hand (or that landmark) was found.
        """
        positions = self.get_landmark_positions(frame, hand_index)
        if not positions:
            return None, None

        points_by_id = {pid: (x, y) for pid, x, y in positions}
        thumb_point = points_by_id.get(self.THUMB_TIP_ID)
        index_point = points_by_id.get(self.INDEX_TIP_ID)
        return thumb_point, index_point

    @staticmethod
    def calculate_distance(point_a, point_b):
        """Euclidean distance, in pixels, between two (x, y) points."""
        if point_a is None or point_b is None:
            return None
        return math.hypot(point_b[0] - point_a[0], point_b[1] - point_a[1])

    def close(self):
        """Release MediaPipe resources. Call this on application exit."""
        self.hands.close()
