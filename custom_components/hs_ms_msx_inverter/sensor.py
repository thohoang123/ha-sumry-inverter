"""Sensor entities cho Sumry Inverter."""
from __future__ import annotations

from homeassistant.components.sensor import SensorEntity, SensorDeviceClass, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, DEVICE_MODES

# key data -> (tên hiển thị, đơn vị, device_class, state_class)
SENSOR_DEFS = {
    "grid_voltage": ("Grid Voltage", "V", SensorDeviceClass.VOLTAGE, SensorStateClass.MEASUREMENT),
    "grid_frequency": ("Grid Frequency", "Hz", SensorDeviceClass.FREQUENCY, SensorStateClass.MEASUREMENT),
    "ac_output_voltage": ("AC Output Voltage", "V", SensorDeviceClass.VOLTAGE, SensorStateClass.MEASUREMENT),
    "ac_output_frequency": ("AC Output Frequency", "Hz", SensorDeviceClass.FREQUENCY, SensorStateClass.MEASUREMENT),
    "ac_output_apparent_power": ("AC Output Apparent Power", "VA", SensorDeviceClass.APPARENT_POWER, SensorStateClass.MEASUREMENT),
    "ac_output_active_power": ("AC Output Active Power", "W", SensorDeviceClass.POWER, SensorStateClass.MEASUREMENT),
    "output_load_percent": ("Output Load Percent", "%", None, SensorStateClass.MEASUREMENT),
    "bus_voltage": ("Bus Voltage", "V", SensorDeviceClass.VOLTAGE, SensorStateClass.MEASUREMENT),
    "battery_voltage": ("Battery Voltage", "V", SensorDeviceClass.VOLTAGE, SensorStateClass.MEASUREMENT),
    "battery_charging_current": ("Battery Charging Current", "A", SensorDeviceClass.CURRENT, SensorStateClass.MEASUREMENT),
    "battery_capacity": ("Battery Capacity", "%", SensorDeviceClass.BATTERY, SensorStateClass.MEASUREMENT),
    "inverter_heatsink_temp": ("Inverter Heatsink Temp", "°C", SensorDeviceClass.TEMPERATURE, SensorStateClass.MEASUREMENT),
    "pv_input_current": ("PV Input Current", "A", SensorDeviceClass.CURRENT, SensorStateClass.MEASUREMENT),
    "pv_input_voltage": ("PV Input Voltage", "V", SensorDeviceClass.VOLTAGE, SensorStateClass.MEASUREMENT),
    "battery_voltage_scc": ("Battery Voltage (SCC)", "V", SensorDeviceClass.VOLTAGE, SensorStateClass.MEASUREMENT),
    "battery_discharge_current": ("Battery Discharge Current", "A", SensorDeviceClass.CURRENT, SensorStateClass.MEASUREMENT),
    "pv_charging_power": ("PV Charging Power", "W", SensorDeviceClass.POWER, SensorStateClass.MEASUREMENT),
    "pv_power_calculated": ("PV Power (Calculated V×I)", "W", SensorDeviceClass.POWER, SensorStateClass.MEASUREMENT),
    "battery_charging_power": ("Battery Charging Power", "W", SensorDeviceClass.POWER, SensorStateClass.MEASUREMENT),
    "battery_discharging_power": ("Battery Discharging Power", "W", SensorDeviceClass.POWER, SensorStateClass.MEASUREMENT),
}


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]

    entities = [
        InverterSensor(coordinator, entry, key, *meta) for key, meta in SENSOR_DEFS.items()
    ]
    entities.append(InverterModeSensor(coordinator, entry))
    async_add_entities(entities)


class InverterSensor(CoordinatorEntity, SensorEntity):
    def __init__(self, coordinator, entry, key, name, unit, device_class, state_class):
        super().__init__(coordinator)
        self._key = key
        self._entry = entry
        self._attr_name = f"Sumry Inverter {name}"
        self._attr_native_unit_of_measurement = unit
        self._attr_device_class = device_class
        self._attr_state_class = state_class
        self._attr_unique_id = f"{entry.entry_id}_{key}"

    @property
    def native_value(self):
        return self.coordinator.data.get(self._key)

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self._entry.entry_id)},
            name="Sumry Inverter",
            manufacturer="Sumry",
            model="HS/MS/MSX",
        )


class InverterModeSensor(CoordinatorEntity, SensorEntity):
    """Sensor riêng cho chế độ hoạt động (QMOD), map code -> tên dễ đọc."""

    def __init__(self, coordinator, entry):
        super().__init__(coordinator)
        self._entry = entry
        self._attr_name = "Sumry Inverter Mode"
        self._attr_unique_id = f"{entry.entry_id}_mode"

    @property
    def native_value(self):
        code = self.coordinator.data.get("mode_code")
        return DEVICE_MODES.get(code, code)

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(identifiers={(DOMAIN, self._entry.entry_id)})
