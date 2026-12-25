"""
utils/alert.py
Audio Alert and Statistics System
"""

import time


class AlertSystem:
    """
    Manages weapon detection alerts with cooldown to prevent alert fatigue.
    Audio is triggered on the frontend via Web Audio API;
    this backend module tracks state and statistics.
    """

    COOLDOWN_SECONDS = 5  # Seconds between consecutive alerts (from report)

    def __init__(self):
        self._last_alert_time = 0
        self._alert_count     = 0
        self._detection_count = 0
        self._session_start   = time.time()

    def check_and_alert(self, weapon_detected: bool) -> bool:
        """
        Decide whether to trigger an alert.
        Returns True if alert should be played NOW.
        """
        if not weapon_detected:
            return False

        self._detection_count += 1
        now = time.time()

        if (now - self._last_alert_time) >= self.COOLDOWN_SECONDS:
            self._last_alert_time = now
            self._alert_count += 1
            return True

        return False

    def get_stats(self) -> dict:
        elapsed = round(time.time() - self._session_start, 1)
        return {
            'alert_count':     self._alert_count,
            'detection_count': self._detection_count,
            'session_seconds': elapsed,
            'cooldown':        self.COOLDOWN_SECONDS
        }

    def reset(self):
        self.__init__()
