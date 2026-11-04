# Freebox OS for Home Assistant

[![HACS](https://img.shields.io/badge/HACS-Custom-orange.svg?style=for-the-badge)](https://hacs.xyz/docs/faq/custom_repositories)
[![Active installations](https://img.shields.io/badge/dynamic/json?style=for-the-badge&color=41BDF5&label=Active%20installations&cacheSeconds=15600&url=https://analytics.home-assistant.io/custom_integrations.json&query=$.freebox_os.total)](https://analytics.home-assistant.io/)
[![Release](https://img.shields.io/github/v/release/Xaoimoon/ha-freebox?style=for-the-badge)](https://github.com/Xaoimoon/ha-freebox/releases)
[![License](https://img.shields.io/badge/license-MIT-green.svg?style=for-the-badge)](https://github.com/Xaoimoon/ha-freebox/blob/main/LICENSE)

[![Maintained](https://img.shields.io/badge/maintained-yes-green.svg?style=for-the-badge)](https://github.com/Xaoimoon/ha-freebox/commits/main)
[![Activity](https://img.shields.io/github/commit-activity/y/Xaoimoon/ha-freebox?style=for-the-badge)](https://github.com/Xaoimoon/ha-freebox/commits/main)
[![Discussions](https://img.shields.io/github/discussions/Xaoimoon/ha-freebox?style=for-the-badge&logo=github&color=7289DA)](https://github.com/Xaoimoon/ha-freebox/discussions)
[![Issues](https://img.shields.io/github/issues/Xaoimoon/ha-freebox?style=for-the-badge&logo=github&color=E05D44)](https://github.com/Xaoimoon/ha-freebox/issues)
[![Stars](https://img.shields.io/github/stars/Xaoimoon/ha-freebox?style=for-the-badge&logo=github&color=DFB317)](https://github.com/Xaoimoon/ha-freebox/stargazers)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-support-FF5E5B?style=for-the-badge&logo=ko-fi&logoColor=white)](https://ko-fi.com/xaoimoon)

Unofficial Home Assistant integration for Freebox routers. It talks to the box locally, through the Freebox OS API, and shows in Home Assistant the state of the connection and the fiber, traffic, parental control, connected devices and the state of the box. It is an alternative to the official `freebox` integration, closer to recent Freebox models such as the Freebox Ultra.

## Features

- Real-time Internet connection status and last outage, to be alerted of a failure.
- Upload and download speeds, and received and sent data volumes, directly usable in statistics and meters (`utility_meter`).
- Fiber quality: signal and received and transmitted optical power.
- Parental control: cut or restore Internet for each Freebox OS profile, for a given duration or until further notice.
- Ethernet ports of the box: link, speed and traffic of each port.
- State of the box: temperatures, fan, boot time, disk space; restart and Wi-Fi.
- Firmware update: reported in Home Assistant as soon as Free publishes a new version.
- Missed calls on the landline.
- Presence of the devices on the local network.
- Local operation: no online account, no cloud. The only exception is the list of firmware versions, read from Free's blog (see below).

## Installation

### Via HACS (recommended)

[![Open the repository in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Xaoimoon&repository=ha-freebox&category=integration)

Click the button above, or add the repository manually:

1. In HACS, open the **⋮ > Custom repositories** menu and add `https://github.com/Xaoimoon/ha-freebox` with the **Integration** type.
2. Search for "Freebox OS" in HACS, then **Download**.
3. Restart Home Assistant.

HACS will then offer new versions automatically.

### Manual

1. Find the Home Assistant configuration folder (the one that contains `configuration.yaml`).
2. Create a `custom_components` folder in it if it does not exist yet.
3. Copy the `custom_components/freebox_os` folder of this repository into it, to get `<config>/custom_components/freebox_os/`.
4. Restart Home Assistant.

## Configuration

[![Add the integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=freebox_os)

Click the button above, or:

1. **Settings > Devices & services > Add integration**.
2. Search for "Freebox OS". The Freebox is often already listed among the discovered devices.
3. Keep the suggested address (`mafreebox.freebox.fr`, port `80`) or enter the IP address of the box.
4. Confirm, then **accept the access request on the Freebox display** (right arrow). Home Assistant waits for up to two minutes.
5. In Freebox OS (**Paramètres de la Freebox > Gestion des accès > Applications**, i.e. Freebox settings > Access management > Applications), give the "Home Assistant (Freebox OS)" application the permissions for the features you want:
   - **Modification des réglages de la Freebox** (change the Freebox settings): restart and Wi-Fi;
   - **Accès au gestionnaire d'appels** (access the call manager): missed calls;
   - **Accès au contrôle parental** (access parental control): parental control profiles.

Home Assistant Core 2026.11 or later is required. If the integration does not show up in the search, check **Settings > System > Logs**: the most likely cause is a Home Assistant version that is too old.

## Devices and entities

The integration creates four kinds of devices:

- **The Freebox** (model, firmware, MAC address):
  - **Internet connection** (online / offline) and **Last outage**, with its end and duration;
  - **Download speed** and **Upload speed**;
  - **Data received** and **Data sent**: the box counters, in GB;
  - **Wi-Fi** (switch), **Restart** (button);
  - in diagnostics:
    - **Fiber signal**, **Optical power received** and **Optical power transmitted** (in dBm, on fiber only);
    - **Last boot**: time of the last boot of the box;
    - **Firmware** (update entity): version installed on the box and latest version published by Free for this model, with its release notes. The box only looks for a new version when it restarts: the update is therefore installed by restarting the box, not from Home Assistant. The latest version is read every 6 hours from Free's blog ([dev.freebox.fr/blog](https://dev.freebox.fr/blog/));
    - temperatures and fan, with the names given by the box;
    - for each Ethernet port and the SFP port: **link**, **speed** and **data received / sent**;
    - **Missed calls** and **Mark calls as read** (button).
- **One device per disk**: free space of each partition.
- **One device per parental control profile**:

  | Entity | Role |
  |---|---|
  | **Internet access** (switch) | Off: cuts Internet until further notice. On: restores access, until the next change planned by the profile schedule. |
  | **Mode** | Allowed or Blocked, as currently applied by the box. |
  | **Next change** | End of a pause, or next change of the schedule. |
  | **Connected devices** | Number of devices of the profile that are online; the full list is in an attribute. |
  | **Resume schedule** (button) | Cancels a pause or a manual authorization. |

- **One device tracker per device on the local network**, disabled by default, attached to the device that carries its MAC address and named after it. The tracker of the Freebox itself is enabled by default.

Disks and profiles are attached to the Freebox device.

## Good to know

### Parental control

- Profiles are created and configured in Freebox OS (**Paramètres de la Freebox > Contrôle parental**, i.e. Freebox settings > Parental control). There is nothing to configure in Home Assistant: each profile shows up on its own, including those created later, without a restart.
- Regular hours are still set in the profile schedule, in Freebox OS. Home Assistant is for exceptions: punishment, homework, meals…
- For a given duration, use the **Block Internet access** (`freebox_os.block_internet`) and **Allow Internet access** (`freebox_os.allow_internet`) actions, which target the "Internet access" switch of one or more profiles. When the time is up, the box goes back to the schedule on its own. **Resume schedule** (`freebox_os.resume_schedule`) brings it back immediately.

  ```yaml
  # Cut Internet during dinner
  action: freebox_os.block_internet
  target:
    entity_id: switch.alice_internet_access
  data:
    duration: "01:00:00"
  ```

- A profile deleted in Freebox OS becomes "unavailable". You can then delete its device from its page in Home Assistant.

### Application permissions

When a permission is missing, a warning in the logs says so and the integration asks again every 10 minutes: there is nothing to do after granting the permission in Freebox OS. Parental control profiles then show up on their own; however, if the permission was missing when the integration was added, the Wi-Fi switch, the restart button and the missed calls only appear after reloading the integration. If the application is deleted in Freebox OS, Home Assistant offers to pair again.

### Restarting the box

The box counters (data received and sent, port traffic) and its connection log start from zero on every restart. Home Assistant statistics and `utility_meter` handle this: nothing is lost. However, **Last outage** only knows about the outages that occurred since the last boot, and a restart does not count as an outage.

### Freebox models

The integration is developed and tested on a Freebox Ultra (v9). A feature the box does not offer is simply absent: no fiber sensors on ADSL/VDSL, no call counters without the matching permission. Freebox Delta home automation (alarm, cameras) is not supported.

### Running alongside the official integration

The integration can run next to the official `freebox` integration, while you move the entities over in dashboards and automations. Each one has its own "Freebox" device: the box therefore appears twice in the device list until the official integration is removed, and the entity IDs of this integration are prefixed with the model name (for example `sensor.freebox_v9_r1_upload_speed`).

## Disclaimer

This project is not affiliated with Free or Iliad. The integration relies on the local Freebox OS API, part of which is undocumented and may change with box updates.

## For developers

How the API works, the development environment, the tests and the release process are described in [TECHNIQUE.md](https://github.com/Xaoimoon/ha-freebox/blob/main/TECHNIQUE.md) (in French).

## License

MIT — see [LICENSE](https://github.com/Xaoimoon/ha-freebox/blob/main/LICENSE).
