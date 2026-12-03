# Capstone Automation

Python scripts that automate the virtual enterprise network I built in EVE-NG for my CSS 497 capstone at UW Bothell ("Building and Automating a Virtual Enterprise Network").

The scripts connect to Cisco IOSv routers and IOSvL2 switches over SSH using [Netmiko](https://github.com/ktbyers/netmiko).

## Scripts

| Script | What it does | Status |
|---|---|---|
| `show_commands.py` | Runs show commands on every device and saves the output | Done |
| Config backup | Backs up running configs to GitHub | Planned |
| Network check | Tests connectivity and routing after changes | Planned |

`netlib.py` holds the shared code every script uses: loading the inventory, asking for login details, and connecting with clear error messages.

## Lab setup

- Scripts run on the EVE-NG host (Ubuntu 22.04), which connects to the management VLAN (VLAN 99, 10.1.99.0/24) through a Cloud network.
- Devices: HQ-R1 (router, 10.1.99.1) and HQ-SW1 (switch, 10.1.99.2). Branch devices will be added to the inventory in Quarter 2.
- Devices need SSH enabled with a local admin user (privilege 15).

## Setup
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt


## Usage
python show_commands.py


The script asks for a username and password once and uses them for every device. Passwords are never stored in a file.

Each device's output is saved to `output/<device>_<timestamp>.txt`. Timestamps use the EVE-NG host's clock, which is set to UTC. A summary prints at the end, for example `Done: 2 succeeded, 0 failed`.

## Inventory

Devices are listed in `inventory.yaml`. To add a device, add an entry; no code changes are needed.

```yaml
devices:
  - name: HQ-R1
    host: 10.1.99.1
    device_type: cisco_ios
    role: router
```

Every entry needs `name`, `host`, `device_type`, and `role`. The role (`router` or `switch`) decides which commands run. Commands are listed in the `COMMANDS` dictionary in `show_commands.py`.

## Testing

| Test | Result |
|---|---|
| Normal run, all devices up | All devices saved |
| Wrong password | "login failed" for each device; run continues |
| Router turned off | Router "unreachable"; switch still saved |
| Switch turned off | Both "unreachable" (see Known issues) |
| Wrong IP in inventory | That device "unreachable"; others saved |
| Missing field in inventory | Names the device and missing field; stops before asking for a password |
| Tab instead of spaces in YAML | Clear YAML error with line and column |
| Inventory file missing | "Inventory file not found" |

## Known issues

- **Paramiko is pinned below version 4.** IOSv only supports older SHA-1 SSH key exchange methods, which newer Paramiko versions removed. This is acceptable in an isolated lab; in a production network the better fix is upgrading device software.
- **Single management path.** The EVE-NG host reaches HQ-R1 through HQ-SW1, so if the switch is down, no device can be managed. Real networks solve this with out-of-band management.
