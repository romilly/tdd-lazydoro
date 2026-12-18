from typing import Callable, Dict, List, Union

from device_connect_edge.drivers import DeviceDriver, emit, periodic, rpc
from device_connect_edge.types import DeviceIdentity, DeviceStatus

from tdd_lazydoro.clockwatcher import ClockWatcher
from tdd_lazydoro.device_connect.emitting_listener import EmittingListener
from tdd_lazydoro.listener import PomodoroListener
from tdd_lazydoro.pomodoro import Pomodoro

LOCATION = 'home/office/desk'

STATE_NAMES = {
    Pomodoro.WAITING: 'waiting',
    Pomodoro.WORKING: 'working',
    Pomodoro.BREAK_DUE: 'break_due',
    Pomodoro.ON_BREAK: 'on_break',
}

Labels = Dict[str, Union[str, List[str]]]

EVENT_LABELS: Labels = {'modality': 'presence', 'safety': 'informational'}
READ: Labels = {'direction': 'read'}


class LazydoroDriver(DeviceDriver):
    """Makes a lazydoro discoverable and observable through Device Connect."""

    device_type = 'pomodoro_timer'
    labels = {
        'category': ['timer', 'sensor'],
        'location': LOCATION,
        'modality': 'presence',
    }

    def __init__(self, build_watcher: Callable[[PomodoroListener], ClockWatcher]):
        super().__init__()
        self.listener = EmittingListener(self)
        self.watcher = build_watcher(self.listener)

    @property
    def pomodoro(self) -> Pomodoro:
        return self.watcher.pomodoro

    @property
    def identity(self) -> DeviceIdentity:
        return DeviceIdentity(
            device_type=self.device_type,
            manufacturer='romilly',
            model='Lazydoro Mk V',
            description='Pomodoro timer that starts when you sit at your desk and '
                        'times your break when you leave',
        )

    @property
    def status(self) -> DeviceStatus:
        return DeviceStatus(location=LOCATION, availability='available')

    async def connect(self) -> None:
        pass

    async def disconnect(self) -> None:
        pass

    @periodic(interval=1.0)
    async def tick(self) -> None:
        """Advance the pomodoro clock and check whether someone is at the desk."""
        self.watcher.tick()

    @rpc(labels=READ)
    async def get_state(self) -> dict:
        """Return the pomodoro state, elapsed and remaining minutes, and presence."""
        pomodoro = self.pomodoro
        elapsed = pomodoro.minute_timer if pomodoro.state in (Pomodoro.WORKING, Pomodoro.ON_BREAK) else 0
        if pomodoro.state == Pomodoro.WORKING:
            remaining = pomodoro.duration - elapsed
        elif pomodoro.state == Pomodoro.ON_BREAK:
            remaining = pomodoro.break_time - elapsed
        else:
            remaining = 0
        return {
            'state': STATE_NAMES[pomodoro.state],
            'minutes_elapsed': elapsed,
            'minutes_remaining': remaining,
            'duration_min': pomodoro.duration,
            'break_min': pomodoro.break_time,
            'present': self.watcher.person_was_present,
        }

    @rpc(labels=READ)
    async def get_settings(self) -> dict:
        """Return the pomodoro and break lengths and the presence threshold."""
        return {
            'duration_min': self.pomodoro.duration,
            'break_min': self.pomodoro.break_time,
            'range_threshold_mm': self.watcher.range_threshold,
        }

    @rpc(labels=READ)
    async def get_distance(self) -> dict:
        """Return the latest time-of-flight distance reading in millimetres."""
        return {'distance_mm': self.watcher.rangefinder.distance()}

    @emit(labels=EVENT_LABELS)
    async def pomodoro_started(self, duration_min: int):
        """Someone sat down and a pomodoro started.

        Args:
            duration_min: Length of the pomodoro in minutes
        """

    @emit(labels=EVENT_LABELS)
    async def pomodoro_abandoned(self, minutes_worked: int):
        """Someone left the desk before the pomodoro ended.

        Args:
            minutes_worked: Whole minutes worked before leaving
        """

    @emit(labels=EVENT_LABELS)
    async def break_due(self, minutes_worked: int):
        """The pomodoro is complete and it is time for a break.

        Args:
            minutes_worked: Length of the completed pomodoro in minutes
        """

    @emit(labels=EVENT_LABELS)
    async def break_started(self, break_min: int):
        """Someone left the desk after a completed pomodoro; the break timer started.

        Args:
            break_min: Length of the break in minutes
        """

    @emit(labels=EVENT_LABELS)
    async def break_over(self):
        """The break is over and the buzzer has sounded."""

    @emit(labels=EVENT_LABELS)
    async def presence_changed(self, present: bool):
        """Someone arrived at or left the desk.

        Args:
            present: True if someone is now at the desk
        """
