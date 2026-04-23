"""Device Sets integration."""
from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry
from homeassistant.components.http import HomeAssistantView
from homeassistant.components.frontend import async_register_built_in_panel
from homeassistant.helpers import device_registry as dr

from .const import DOMAIN, CONF_API_URL, CONF_API_KEY

# Stockage en mémoire pour le prototype
_sets: dict = {}


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Set up via configuration.yaml (non utilisé avec config_flow)."""
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Device Sets from a config entry."""
    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = {
        CONF_API_URL: entry.data.get(CONF_API_URL, ""),
        CONF_API_KEY: entry.data.get(CONF_API_KEY, ""),
        "sets": {},
    }

    # Enregistre les endpoints API
    hass.http.register_view(DevicesView(hass))
    hass.http.register_view(SetsView(hass, entry.entry_id))

    # Enregistre le panneau dans la sidebar
    async_register_built_in_panel(
        hass,
        component_name="custom",
        sidebar_title="Device Sets",
        sidebar_icon="mdi:format-list-group",
        frontend_url_path="device-sets",
        config={
            "_panel_custom": {
                "name": "device-sets-panel",
                "js_url": "/local/device-sets-panel.js",
            }
        },
        require_admin=False,
    )

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    hass.data[DOMAIN].pop(entry.entry_id)
    return True


class DevicesView(HomeAssistantView):
    """Retourne la liste des appareils HA."""

    url = "/api/device_sets/devices"
    name = "api:device_sets:devices"

    def __init__(self, hass: HomeAssistant):
        self._hass = hass

    async def get(self, request):
        registry = dr.async_get(self._hass)
        devices = [
            {
                "id": d.id,
                "name": d.name_by_user or d.name,
                "manufacturer": d.manufacturer,
                "model": d.model,
                "area_id": d.area_id,
            }
            for d in registry.devices.values()
        ]
        return self.json(devices)


class SetsView(HomeAssistantView):
    """CRUD sur les ensembles d'appareils."""

    url = "/api/device_sets/sets"
    name = "api:device_sets:sets"

    def __init__(self, hass: HomeAssistant, entry_id: str):
        self._hass = hass
        self._entry_id = entry_id

    def _store(self):
        return self._hass.data[DOMAIN][self._entry_id]["sets"]

    async def get(self, request):
        return self.json(list(self._store().values()))

    async def post(self, request):
        data = await request.json()
        store = self._store()
        set_id = str(len(store) + 1)
        store[set_id] = {"id": set_id, **data}

        # TODO: envoyer au tier
        # api_url = self._hass.data[DOMAIN][self._entry_id][CONF_API_URL]
        # api_key = self._hass.data[DOMAIN][self._entry_id][CONF_API_KEY]
        # if api_url:
        #     await self._send_to_tier(api_url, api_key, store[set_id])

        return self.json(store[set_id])
