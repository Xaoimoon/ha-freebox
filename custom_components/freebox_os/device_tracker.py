"""Suivi de présence des appareils du LAN, et de la box elle-même.

Comme pour tout `ScannerEntity`, le suivi d'un hôte du LAN arrive désactivé
(~130 hôtes) ; seul celui de la box est activé par défaut.

Depuis HA 2026.11, un `ScannerEntity` doit décrire lui-même l'appareil suivi
(`device_info` avec sa MAC en connexion), faute de quoi HA le fait à sa place
et le signale (repli supprimé en 2027.11). Chaque traceur est donc rattaché à
l'appareil qui porte sa MAC, et prend le nom de cet appareil (`name = None`) :
avec un nom d'entité, l'appareil et l'entité portant le même nom, il
apparaîtrait en double (« Freebox v9 (r1) Freebox v9 (r1) »).
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from homeassistant.components.device_tracker import ScannerEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import CONNECTION_NETWORK_MAC, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from . import FreeboxConfigEntry
from .const import DOMAIN
from .coordinator import FreeboxDataUpdateCoordinator

DEFAULT_DEVICE_NAME = "Unknown device"

DEVICE_ICONS = {
    "freebox_delta": "mdi:television-guide",
    "freebox_hd": "mdi:television-guide",
    "freebox_mini": "mdi:television-guide",
    "freebox_player": "mdi:television-guide",
    "ip_camera": "mdi:cctv",
    "ip_phone": "mdi:phone-voip",
    "laptop": "mdi:laptop",
    "multimedia_device": "mdi:play-network",
    "nas": "mdi:nas",
    "networking_device": "mdi:network",
    "printer": "mdi:printer",
    "router": "mdi:router-wireless",
    "smartphone": "mdi:cellphone",
    "tablet": "mdi:tablet",
    "television": "mdi:television",
    "vg_console": "mdi:gamepad-variant",
    "workstation": "mdi:desktop-tower-monitor",
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: FreeboxConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data.coordinator
    router_mac = coordinator.data.system["mac"]
    async_add_entities([FreeboxRouterTracker(coordinator)])

    tracked: set[str] = {router_mac}

    @callback
    def add_new_hosts() -> None:
        new = [
            FreeboxHostTracker(coordinator, mac)
            for mac in coordinator.data.hosts
            if mac not in tracked
        ]
        tracked.update(entity.mac_address for entity in new)
        if new:
            async_add_entities(new)

    add_new_hosts()
    entry.async_on_unload(coordinator.async_add_listener(add_new_hosts))


class FreeboxHostTracker(CoordinatorEntity[FreeboxDataUpdateCoordinator], ScannerEntity):
    """Un appareil vu par le navigateur LAN de la box."""

    _attr_has_entity_name = True
    _attr_name = None

    def __init__(self, coordinator: FreeboxDataUpdateCoordinator, mac: str) -> None:
        super().__init__(coordinator)
        host = coordinator.data.hosts[mac]
        name = (host.get("primary_name") or "").strip() or DEFAULT_DEVICE_NAME
        self._attr_mac_address = mac
        self._attr_hostname = name
        self._attr_device_info = DeviceInfo(
            connections={(CONNECTION_NETWORK_MAC, mac)}, name=name
        )
        self._attr_icon = DEVICE_ICONS.get(host.get("host_type"), "mdi:help-network")

    @property
    def _host(self) -> dict[str, Any]:
        return self.coordinator.data.hosts.get(self.mac_address, {})

    @property
    def is_connected(self) -> bool:
        return bool(self._host.get("active"))

    @property
    def ip_address(self) -> str | None:
        return next(
            (
                l3["addr"]
                for l3 in self._host.get("l3connectivities") or []
                if l3.get("af") == "ipv4" and l3.get("active")
            ),
            None,
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        host = self._host
        attrs: dict[str, Any] = {}
        if host.get("last_time_reachable"):
            attrs["last_time_reachable"] = datetime.fromtimestamp(host["last_time_reachable"])
        if host.get("last_activity"):
            attrs["last_time_activity"] = datetime.fromtimestamp(host["last_activity"])
        return attrs


class FreeboxRouterTracker(CoordinatorEntity[FreeboxDataUpdateCoordinator], ScannerEntity):
    """La box elle-même, toujours présente, avec l'état de la connexion en attributs."""

    _attr_has_entity_name = True
    _attr_name = None
    _attr_icon = DEVICE_ICONS["router"]
    _attr_entity_registry_enabled_default = True

    def __init__(self, coordinator: FreeboxDataUpdateCoordinator) -> None:
        super().__init__(coordinator)
        system = coordinator.data.system
        self._attr_mac_address = system["mac"]
        self._attr_hostname = (system.get("model_info") or {}).get("pretty_name") or "Freebox"
        # L'appareil de la box, créé au démarrage (`router_device_info`).
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, system["mac"])})

    @property
    def is_connected(self) -> bool:
        return True

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        system = self.coordinator.data.system
        connection = self.coordinator.data.connection
        # Arrondi à la minute : sinon l'attribut bouge à chaque relevé.
        boot = dt_util.utcnow() - timedelta(seconds=system["uptime_val"])
        return {
            "IPv4": connection.get("ipv4"),
            "IPv6": connection.get("ipv6"),
            "connection_type": connection.get("media"),
            "uptime": boot.replace(second=0, microsecond=0),
            "firmware_version": system.get("firmware_version"),
            "serial": system.get("serial"),
        }
