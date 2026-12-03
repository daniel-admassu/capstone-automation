"""Quick test: SSH to one device with Netmiko and run one show command."""
from getpass import getpass

from netmiko import ConnectHandler

device = {
    "device_type": "cisco_ios",
    "host": input("Device IP: "),
    "username": input("Username: "),
    "password": getpass("Password: "),
}

with ConnectHandler(**device) as conn:
    print("Connected. Prompt is:", conn.find_prompt())
    output = conn.send_command("show ip interface brief")
    print(output)
