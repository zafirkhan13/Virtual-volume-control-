"""
volume_controller.py

Controls the real Windows system (master) volume using pycaw + comtypes.
Includes exponential smoothing (applied by the caller via smooth()) and
debouncing so volume changes feel natural and the underlying Windows Core
Audio API is not called more often than necessary.
"""

import time

import config

try:
    from ctypes import cast, POINTER
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    PYCAW_AVAILABLE = True
except (ImportError, OSError):
    # pycaw / comtypes are Windows-only. Importing on another OS (e.g. while
    # editing the code on macOS/Linux) should not crash the module -- the
    # app will simply run with real volume control disabled.
    PYCAW_AVAILABLE = False


class VolumeController:
    """Maps a 0-100 percentage onto the real Windows master volume level."""

    def __init__(self):
        self._smoothed_percent = None
        self._last_applied_percent = None
        self._last_update_time = 0.0
        self._endpoint_volume = None

        if PYCAW_AVAILABLE:
            self._endpoint_volume = self._init_windows_endpoint()

    @staticmethod
    def _init_windows_endpoint():
        """Initialize the Windows Core Audio endpoint-volume interface.

        Returns None (instead of raising) if initialization fails, so the
        rest of the app can keep running and simply skip real volume calls.
        """
        try:
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(
                IAudioEndpointVolume._iid_, CLSCTX_ALL, None
            )
            return cast(interface, POINTER(IAudioEndpointVolume))
        except Exception:
            return None

    def is_ready(self):
        """Return True if real Windows volume control is available."""
        return self._endpoint_volume is not None

    def distance_to_percent(self, distance):
        """Map a thumb-index pixel distance to a 0-100 volume percentage."""
        if distance is None:
            return None

        min_dist = config.MIN_HAND_DISTANCE
        max_dist = config.MAX_HAND_DISTANCE

        clamped = max(min_dist, min(distance, max_dist))
        percent = (clamped - min_dist) / float(max_dist - min_dist) * 100.0
        return max(0.0, min(100.0, percent))

    def smooth(self, target_percent):
        """Apply exponential smoothing to reduce frame-to-frame jitter."""
        if target_percent is None:
            return self._smoothed_percent

        if self._smoothed_percent is None:
            self._smoothed_percent = target_percent
        else:
            alpha = config.SMOOTHING_FACTOR
            self._smoothed_percent = (
                alpha * target_percent + (1 - alpha) * self._smoothed_percent
            )

        self._smoothed_percent = max(0.0, min(100.0, self._smoothed_percent))
        return self._smoothed_percent

    def set_volume(self, percent):
        """Apply a 0-100 percentage to the real Windows system volume.

        Debounced: only calls the underlying Windows API when enough time
        has passed AND the change is larger than VOLUME_CHANGE_THRESHOLD,
        to avoid unnecessary/noisy calls to the audio API.
        """
        if percent is None:
            return

        percent = max(0.0, min(100.0, percent))
        now = time.time()

        enough_time_passed = (
            now - self._last_update_time >= config.VOLUME_UPDATE_INTERVAL
        )
        changed_enough = (
            self._last_applied_percent is None
            or abs(percent - self._last_applied_percent) >= config.VOLUME_CHANGE_THRESHOLD
        )

        if not (enough_time_passed and changed_enough):
            return

        self._last_update_time = now
        self._last_applied_percent = percent

        if self._endpoint_volume is not None:
            try:
                scalar = percent / 100.0
                self._endpoint_volume.SetMasterVolumeLevelScalar(scalar, None)
            except Exception:
                # Never let a transient audio-API error crash the UI loop.
                pass

    def get_last_applied_percent(self):
        """Return the last percentage value actually sent to the Windows API."""
        return self._last_applied_percent

    def close(self):
        """Release references to the audio endpoint."""
        self._endpoint_volume = None
