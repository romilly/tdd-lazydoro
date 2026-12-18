from tdd_lazydoro.listener import PomodoroListener


class PrintingListener(PomodoroListener):
    def pomodoro_started(self, duration_min):
        print('pomodoro started: %d minutes' % duration_min)

    def pomodoro_abandoned(self, minutes_worked):
        print('pomodoro abandoned after %d minutes' % minutes_worked)

    def break_due(self, minutes_worked):
        print('break due after %d minutes' % minutes_worked)

    def break_started(self, break_min):
        print('break started: %d minutes' % break_min)

    def break_over(self):
        print('break over')

    def presence_changed(self, present):
        print('person present' if present else 'person left')
