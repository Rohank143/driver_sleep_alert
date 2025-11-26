import threading
import winsound
import time

class Alarm:
    def __init__(self):
        self.alarm_active = False
        self.thread = None

    def play_alarm_loop(self):
        while self.alarm_active:
            try:
                winsound.Beep(2500, 800)  # frequency=2500 Hz, duration=800 ms
                time.sleep(0.2)  # small gap between beeps
            except Exception as e:
                print(f"Alarm error: {e}")
                time.sleep(1)

    def start(self):
        if not self.alarm_active:
            self.alarm_active = True
            self.thread = threading.Thread(target=self.play_alarm_loop)
            self.thread.daemon = True
            self.thread.start()

    def stop(self):
        self.alarm_active = False
        if self.thread:
            self.thread.join(timeout=0.1)
            self.thread = None
