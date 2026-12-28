from pytest_homeassistant.components.infrared import EMITTER_ENTITY_ID
from infrared_protocols.commands.aeha import AehaCommand


async def test_flow(hass, mock_infrared_emitter_entity):
    flow = await hass.config_entries.flow.async_init(
        "fujitsu_test", context={"source": "user"}
    )
    result = await hass.config_entries.flow.async_configure(
        flow["flow_id"],
        user_input={
            "infrared_emitter_entity_id": EMITTER_ENTITY_ID,
            "protocol": "ar_jw11",
            "hvac_modes": ["cool", "dry", "fan_only"],
        },
    )
    assert result["type"] == "create_entry"
    await hass.async_block_till_done()
    entity = "climate.fujitsu_ar_jw11"
    assert hass.states.get(entity).state == "off"
    assert not mock_infrared_emitter_entity.send_command_calls
    for mode, payload in [
        ("cool", "1463001010fc08306101040000006a"),
        ("off", "146300101002"),
    ]:
        await hass.services.async_call(
            "climate",
            "set_hvac_mode",
            {"entity_id": entity, "hvac_mode": mode},
            blocking=True,
        )
        assert (
            AehaCommand.from_raw_timings(
                mock_infrared_emitter_entity.send_command_calls[-1].get_raw_timings()
            ).data.hex()
            == payload
        )


async def test_ambient(
    hass, mock_infrared_emitter_entity, entity_registry, device_registry
):
    flow = await hass.config_entries.flow.async_init(
        "fujitsu_test", context={"source": "user"}
    )
    result = await hass.config_entries.flow.async_configure(
        flow["flow_id"],
        user_input={
            "infrared_emitter_entity_id": EMITTER_ENTITY_ID,
            "protocol": "ar_jw11",
            "hvac_modes": ["cool", "dry", "fan_only"],
        },
    )
    await hass.async_block_till_done()
    dev = device_registry.async_get_or_create(
        config_entry_id=result["result"].entry_id, identifiers={("test", "one")}
    )
    entity_registry.async_update_entity(EMITTER_ENTITY_ID, device_id=dev.id)

    def add(kind):
        return entity_registry.async_get_or_create(
            "sensor", "test", kind, device_id=dev.id, original_device_class=kind
        ).entity_id

    temp = add("temperature")
    rh = add("humidity")
    hass.states.async_set(temp, "68", {"unit_of_measurement": "°F"})
    hass.states.async_set(rh, "56.79", {"unit_of_measurement": "%"})
    await hass.async_block_till_done()

    def read():
        return hass.states.get("climate.fujitsu_ar_jw11").attributes

    assert read()["current_temperature"] == 20
    assert read()["current_humidity"] == 56.79
    hass.states.async_set(temp, "19.8", {"unit_of_measurement": "°C"})
    hass.states.async_set(rh, "unavailable")
    await hass.async_block_till_done()
    assert read()["current_temperature"] == 19.8
    assert read().get("current_humidity") is None
    assert read()["temperature"] == 22
    assert not mock_infrared_emitter_entity.send_command_calls
    for service, mode in [("turn_on", "cool"), ("turn_off", "off")]:
        await hass.services.async_call(
            "climate", service, {"entity_id": "climate.fujitsu_ar_jw11"}, blocking=True
        )
        assert hass.states.get("climate.fujitsu_ar_jw11").state == mode
    assert len(mock_infrared_emitter_entity.send_command_calls) == 2
