# Lazydoro Mk V

Lazydoro is a small device that helps writers and programmers to practice the
[Pomodoro technique](https://en.wikipedia.org/wiki/Pomodoro_Technique).

![Lazydoro Mk V hardware](docs/img/lazydoro.jpg)

If you're writing text or code, you probably work at a desk. Lazydoro can see if you're at your desk.

When you sit down it assumes you're starting a Pomorodo. It will show you how
time is passing and will remind you 
to tak a break when the pomodoro is complete.

Lazydoro assumes that you will get up from your desk when taking a break.
It will start timing the break when you leave your desk, and it will buzz 
to alert you when the break time is over.

When you've completed a pomodoro/break cycle, Lazydoro will be ready for
you to start again.

I documented this behaviour more formally in [a use case](docs/use-case.md).

The current version of Lazydoro Mk 5 is driven by a Raspberry Pi Zero. Other models could be used instead.

The additional hardware for the Pi is described [here](docs/hardware.md).

## Development setup

1. Clone this repository.

2. Create and activate a virtual environment:

   ```shell
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install dependencies:

   ```shell
   pip install -r requirements.txt
   ```

4. Run the tests:

   ```shell
   pytest
   ```

The Device Connect driver tests run only when `device-connect-edge` is installed
(`pip install -r requirements-dc.txt`), which needs Python 3.11 or later.

## Discovering lazydoro with Device Connect

Lazydoro is a [Device Connect](https://github.com/arm/device-connect) device, so
AI agents and other devices on your network can find it and follow your pomodoros.

* **Device type:** `pomodoro_timer`, device id is the Pi's hostname
* **Labels:** `category: [timer, sensor]`, `location: home/office/desk`, `modality: presence`
* **RPCs (read only):** `get_state`, `get_settings`, `get_distance`
* **Events:** `presence_changed`, `pomodoro_started`, `pomodoro_abandoned`,
  `break_due`, `break_started`, `break_over`

An agent can find it with the selector `device(category:timer)`.

## Installing the software on a Pi

Once you have built the hardware:

1. Clone this repository on the Raspberry Pi.

2. Device Connect needs Python 3.11 or later. On an older Raspberry Pi OS,
   [uv](https://docs.astral.sh/uv/) can provide one:

   ```shell
   uv venv --python 3.12
   source .venv/bin/activate
   ```

3. Install the build tools that `pynacl` and `cffi` need on 32-bit ARM, then the required software:

   ```shell
   sudo apt install -y build-essential libffi-dev libsodium-dev
   SODIUM_INSTALL=system uv pip install -r requirements-dc.txt
   ```

## Running the software on the Pi

```shell
source .venv/bin/activate
cd <project root>/src
ZENOH_LISTEN=tcp/0.0.0.0:7447 DEVICE_CONNECT_ALLOW_INSECURE=true python3 runner.py
```

With no broker configured, lazydoro runs in device-to-device (D2D) mode and is
discovered by other Device Connect peers on the same network.
`DEVICE_CONNECT_ALLOW_INSECURE=true` skips TLS, so use it only on a network you trust.

You can stop it by typing `ctrl-C`.

`ZENOH_LISTEN=tcp/0.0.0.0:7447` also lets clients that need a fixed endpoint, such as
the Device Connect MCP bridge, connect with `ZENOH_CONNECT=tcp/<pi-hostname>.local:7447`.

To start lazydoro at boot and keep it running, install it as a systemd service using
[scripts/lazydoro.service](scripts/lazydoro.service), and see its log with
`journalctl -u lazydoro -f`.

To see lazydoro working without Device Connect, run `python3 demo.py`, which runs
fast and prints each pomodoro event.

## Future plans

I'm now using this project, and will start blogging about the implementation.





