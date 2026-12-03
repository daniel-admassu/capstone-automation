"""Shared helpers for the capstone automation scripts.

Every script uses these to load the device inventory, ask for login
details, and connect to a device with clear error messages.
"""
from getpass import getpass
from pathlib import Path

import yaml
from netmiko import ConnectHandler
from netmiko.exceptions import (
    NetmikoAuthenticationException,
    NetmikoTimeoutException,
)

INVENTORY_FILE = Path(__file__).parent / "inventory.yaml"
REQUIRED_FIELDS = {"name", "host", "device_type", "role"}


class DeviceError(Exception):
    """Raised when a device can't be reached or logged in to."""


def load_inventory(path=INVENTORY_FILE):
    """Return the list of devices from the inventory file, checking each entry."""
    try:
        with open(path) as f:
            data = yaml.safe_load(f)
    except FileNotFoundError:
        raise SystemExit(f"Inventory file not found: {path}")
    except yaml.YAMLError as err:
        raise SystemExit(f"Inventory file has a YAML error:\n{err}")

    if not data or "devices" not in data:
        raise SystemExit(f"No 'devices:' list found in {path}")

    for entry in data["devices"]:
        missing = REQUIRED_FIELDS - entry.keys()
        if missing:
            name = entry.get("name", "unnamed device")
            raise SystemExit(f"{name} is missing: {', '.join(sorted(missing))}")
    return data["devices"]


def get_credentials():
    """Ask once for the username and password used on every device."""
    username = input("Username: ")
    password = getpass("Password: ")
    return username, password


def connect(device, username, password):
    """Open an SSH session to one device and return the connection."""
    params = {
        "device_type": device["device_type"],
        "host": device["host"],
        "username": username,
        "password": password,
        "timeout": 10,
    }
    try:
        return ConnectHandler(**params)
    except NetmikoTimeoutException:
        raise DeviceError("unreachable (device off or wrong IP?)") from None
    except NetmikoAuthenticationException:
        raise DeviceError("login failed (wrong username or password?)") from None
