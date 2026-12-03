"""Script 1: run show commands on every device in the inventory.

Saves each device's output to output/<device>_<timestamp>.txt and
prints a summary. Read-only: makes no changes to any device.
"""
from datetime import datetime
from pathlib import Path

import netlib

OUTPUT_DIR = Path(__file__).parent / "output"

COMMANDS = {
    "common": ["show version"],
    "router": ["show ip interface brief", "show ip route"],
    "switch": ["show vlan brief", "show interfaces trunk"],
}


def commands_for(role):
    """Return the list of commands to run for a device role."""
    return COMMANDS["common"] + COMMANDS.get(role, [])


def run_on_device(device, username, password, timestamp):
    """Run one device's commands and save the output to a file."""
    with netlib.connect(device, username, password) as conn:
        sections = []
        for command in commands_for(device["role"]):
            output = conn.send_command(command)
            sections.append(f"===== {command} =====\n{output}\n")

    out_file = OUTPUT_DIR / f"{device['name']}_{timestamp}.txt"
    out_file.write_text("\n".join(sections))
    return out_file


def main():
    """Load the inventory, run on every device, and print a summary."""
    devices = netlib.load_inventory()
    username, password = netlib.get_credentials()
    OUTPUT_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M")

    succeeded, failed = 0, 0
    for device in devices:
        try:
            out_file = run_on_device(device, username, password, timestamp)
            print(f"{device['name']}: saved {out_file.name}")
            succeeded += 1
        except netlib.DeviceError as err:
            print(f"{device['name']}: {err}")
            failed += 1

    print(f"\nDone: {succeeded} succeeded, {failed} failed")


if __name__ == "__main__":
    main()
