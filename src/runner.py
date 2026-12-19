#!/usr/bin/env python3
"""Run lazydoro on the Pi as a discoverable Device Connect device.

With no messaging URLs the runtime starts in device-to-device (D2D) mode and
is found by other Device Connect peers on the local network.
"""
import asyncio
import logging
import signal
import socket

from device_connect_edge import DeviceRuntime

from tdd_lazydoro.device_connect.driver import LazydoroDriver
from tdd_lazydoro.raspi.build import build


async def main():
    driver = LazydoroDriver(lambda listener: build(listener=listener))
    runtime = DeviceRuntime(driver=driver, device_id=socket.gethostname())

    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, stop.set)

    task = asyncio.create_task(runtime.run())
    await stop.wait()
    await runtime.stop()
    task.cancel()


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
