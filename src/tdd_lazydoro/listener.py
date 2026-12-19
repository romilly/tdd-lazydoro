class PomodoroListener:
    """Told about every pomodoro transition.

    Kept free of abc and typing so that it also runs under MicroPython.
    """
    def pomodoro_started(self, duration_min):
        pass

    def pomodoro_abandoned(self, minutes_worked):
        pass

    def break_due(self, minutes_worked):
        pass

    def break_started(self, break_min):
        pass

    def break_over(self):
        pass

    def presence_changed(self, present):
        pass


class NoOpListener(PomodoroListener):
    pass
