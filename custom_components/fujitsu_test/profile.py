"""Local AR-JW11 transmitter for the experimental integration."""

from infrared_protocols.commands.fujitsu_ac import FujitsuAcSwing
from infrared_protocols.commands.aeha import AehaCommand
from infrared_protocols.commands.fujitsu_ac import (
    FujitsuAcCommand,
    FujitsuAcFanSpeed,
    FujitsuAcMode,
)

_COMMON_SIGNATURE = (0x14, 0x63, 0, 0x10, 0x10)


class _FujitsuAcMessage(AehaCommand):
    TIMING = FujitsuAcCommand.TIMING


def ar_jw11_off() -> AehaCommand:
    """Build the six-byte off signal from the AR-JW11 profile."""
    return _FujitsuAcMessage(data=bytes((*_COMMON_SIGNATURE, 0x02)))


def ar_jw11_state(
    *, temperature: float, mode: FujitsuAcMode, fan: FujitsuAcFanSpeed
) -> AehaCommand:
    """Build a transmit-only state matching SmartIR profile 1282.

    This table mixes two layouts. Fan and non-auto dry use a vertical-swing
    16-byte frame with an offset setpoint. This mapping reproduces the table,
    including its saturation, and may differ from a physical remote.
    """
    if temperature not in range(16, 31):
        raise ValueError("Expected a whole degree from 16 to 30")
    if mode is FujitsuAcMode.FAN_ONLY or (
        mode is FujitsuAcMode.DRY and fan is not FujitsuAcFanSpeed.AUTO
    ):
        message = bytearray(
            FujitsuAcCommand(
                mode=mode,
                fan=fan,
                power=True,
                swing=FujitsuAcSwing.VERTICAL,
                temperature=temperature,
            ).data
        )
        # The reference uses field 15 even though the standard API stops at 14.
        message[8] = (min(int(temperature) - 14, 15) << 4) | 1
        message[-1] = -sum(message[7:15]) & 255
    else:
        degrees = (
            int(temperature)
            if mode is FujitsuAcMode.HEAT
            else max(18, int(temperature))
        )
        message = bytearray(
            (
                *_COMMON_SIGNATURE,
                0xFC,
                8,
                0x30,
                ((degrees - 16) << 4) | 1,
                mode.value,
                fan.value,
                0,
                0,
                0,
            )
        )
        # The sum of all 15 bytes is 0x9B modulo 256.
        message.append((0x9B - sum(message)) & 0xFF)
    return _FujitsuAcMessage(data=bytes(message))
