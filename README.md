# getAir SmartControl Hub for Home Assistant

[![HACS validation](https://github.com/DrLippe/homeassistant-getair-smartcontrol-hub/actions/workflows/validate.yml/badge.svg)](https://github.com/DrLippe/homeassistant-getair-smartcontrol-hub/actions/workflows/validate.yml)
[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=DrLippe&repository=homeassistant-getair-smartcontrol-hub&category=integration)

A completely local Home Assistant integration for the **getAir SmartControl
Hub** and its independently controlled ventilation zones. Communication uses
the hub's existing local protocol; no cloud account, internet connection, or
vendor API is required.

## Supported functionality

- Automatic hub discovery through UDP port **9987**.
- Persistent local TCP communication through port **9986**.
- Discovery of **all ventilation zones**, including names configured in the app.
- One hub device and one linked device for each ventilation zone.
- A fan entity for every zone, including on/off and percentage-based control.
- An exact fan-stage slider from **0.5 to 4.0** in steps of **0.1**. Values such
  as **1.6** remain floating-point values and are not rounded to whole stages.
- Per-zone operating modes: exhaust, supply, and alternating ventilation.
- Per-zone target temperature, temperature measurement, and relative humidity.
- Hub sensors for air quality, air pressure, operating hours, and calibration.
- English and German user-interface translations.
- Redacted diagnostics and reconfiguration after a hub IP address changes.

## Requirements

- Home Assistant **2024.1.0** or newer.
- A getAir SmartControl Hub connected to the same local network.
- TCP port **9986** accessible from Home Assistant.
- UDP broadcasts on port **9987** for automatic discovery. If broadcasts cannot
  cross your network segments, enter the hub's IP address manually.

## Installation with HACS

1. Open **HACS** in Home Assistant.
2. Add `https://github.com/DrLippe/homeassistant-getair-smartcontrol-hub` as a
   custom repository with category **Integration**.
3. Download **getAir SmartControl Hub**.
4. Restart Home Assistant completely.
5. Open **Settings → Devices & services → Add integration**.
6. Search for **getAir SmartControl Hub**, confirm the suggested IP address, and
   finish the setup.

## Manual installation

Copy `custom_components/smartcontrol_hub` into Home Assistant's
`config/custom_components/` directory, restart Home Assistant, and add the
integration through **Settings → Devices & services**.

## Device and entity model

The hub is represented as its own device with system-wide sensors. Each
ventilation zone is represented as a separate linked device with these entities:

| Entity | Function |
| --- | --- |
| Fan | Enable/disable the zone and control fan percentage. |
| Fan stage | Select the exact native speed between 0.5 and 4.0. |
| Ventilation mode | Choose exhaust, supply, or alternating operation. |
| Target temperature | Set the zone's target temperature. |
| Temperature | Read the zone's current temperature. |
| Humidity | Read the zone's relative humidity. |

The integration polls its persistent local connection every 15 seconds.
Available measurements depend on the connected hub and its firmware.

## Example automation

```yaml
automation:
  - alias: Increase bedroom ventilation at night
    triggers:
      - trigger: time
        at: "22:00:00"
    actions:
      - action: number.set_value
        target:
          entity_id: number.bedroom_fan_stage
        data:
          value: 1.6
```

Replace the example entity ID with the actual entity ID assigned in your Home
Assistant installation.

## Troubleshooting

- If setup cannot find the hub automatically, enter its IP address manually.
- If the hub cannot be reached, verify network routing and TCP port 9986.
- If an expected zone is missing, first verify that it appears in the vendor app.
- If the hub receives a new IP address, use the integration's **Reconfigure**
  action and enter the new address.
- Standard HTTP/HTTPS ports are not required; the hub does not need to expose a
  web interface.

## Removal

Delete the integration from **Settings → Devices & services**, remove the
repository from HACS if desired, and restart Home Assistant.

## License and attribution

Released under the MIT license. The protocol implementation derives from the
MIT-licensed predecessor
[`homeassistant-getair-smarthub-control`](https://github.com/DrLippe/homeassistant-getair-smarthub-control);
the original copyright notice is retained in `LICENSE`.
