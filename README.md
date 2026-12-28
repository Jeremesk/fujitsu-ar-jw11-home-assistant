# Fujitsu AR-JW11 for Home Assistant

Control a Fujitsu air conditioner that uses an **AR-JW11** remote with a Home Assistant infrared emitter. This community integration supports the short 15-byte cooling messages used by SmartIR profile 1282. It works locally and does not require SmartIR.

[![Add repository to HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Jeremesk&repository=fujitsu-ar-jw11-home-assistant&category=integration)

## Before you install

- Use Home Assistant 2026.12.3 or later. The tested version is 2026.12.3.
- Configure an [infrared emitter](https://www.home-assistant.io/integrations/infrared/) in Home Assistant. For a Broadlink RM4 Mini, keep the [Broadlink integration](https://www.home-assistant.io/integrations/broadlink/) enabled. Check that it provides an infrared emitter entity and point the device at the AC.
- Check the model printed on your remote. For other remote families, try [Fujitsu Infrared](https://www.home-assistant.io/integrations/fujitsu_infrared/) first.

## Install with HACS

1. Click **Add repository to HACS** above. Alternatively, open HACS, select the three-dot menu, choose **Custom repositories**, and add `https://github.com/Jeremesk/fujitsu-ar-jw11-home-assistant` as **Integration**.
2. Find **Fujitsu AR-JW11** in HACS, select **Download**, and restart Home Assistant.
3. Open **Settings → Devices & services → Add integration** and select **Fujitsu AR-JW11**.
4. Choose your emitter, leave the receiver empty, select the modes you need and submit. Setup starts in the off state and sends no IR command.

[![Set up in Home Assistant](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=fujitsu_test)

**Already running the manual version?** Back up the installation, then follow steps 1 and 2 only. The internal domain remains `fujitsu_test` to preserve existing entries and entity IDs. Check the existing climate entity after restarting. Avoid creating a second entry.

For manual installation, copy the entire [fujitsu_test directory](custom_components/fujitsu_test) into `config/custom_components/`, restart Home Assistant and follow steps 3 and 4.

## Controls and feedback

| Control | Behavior |
| --- | --- |
| Power | Turning on resumes the last active mode. |
| Operating modes | Cool, dry and fan only. |
| Fan speeds | Auto, quiet, low, medium and high. |
| Setpoint | Whole degrees from 16 to 30 °C. Cooling and automatic-fan dry encode a minimum of 18 °C. |
| Room readings | Temperature and humidity update independently when the emitter device has exactly one enabled sensor of the corresponding class. |

**The climate entity shows the last requested state.** Infrared is one-way. A blocked signal or a change made with the physical remote can leave the dashboard out of sync. Ambient measurements come from the emitter device and cannot confirm that the AC is running.

## Compatibility and testing

Cooling at 22 °C with quiet fan and power-off were tested on a physical unit using a Broadlink RM4 Mini. All 225 mode, speed and temperature combinations and the off command matched the decoded payloads in [SmartIR 1282](https://github.com/smartHomeHub/SmartIR/blob/cab2eae59134f5248d26e1043d5cacd5196ecdd1/codes/climate/1282.json).

Fan-only and dry with a manually selected speed reproduce the reference table's 16-byte frames, including vertical swing and a temperature field offset by two degrees, capped at 31 °C. These settings still need physical verification. No heating, independent swing control or receiver tracking is provided.

When migrating from SmartIR, keep the old configuration until you have checked your unit. Use one controller at a time. If you reuse an existing entity ID, check automations that explicitly set fan speed. The medium speed is named `medium` here and `med` in SmartIR.

## Credits

Based on [Fujitsu Infrared in Home Assistant Core](https://github.com/home-assistant/core/tree/2026.12.3/homeassistant/components/fujitsu_infrared) and [infrared-protocols](https://github.com/home-assistant-libs/infrared-protocols). See [NOTICE](NOTICE) for sources and attribution. This is an independent community project.
