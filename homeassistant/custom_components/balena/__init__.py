"""A Home Assistant component that shows the host balena device information"""
import os

DOMAIN = "balena"


def get_device_uuid():
    """
    Returns the balena uuid of the device,
    if running a local docker build,
    run before starting docker:
    export BALENA_DEVICE_UUID="chosen_uuid"
    """
    return os.environ['BALENA_DEVICE_UUID']


def get_device_name():
    """
    Returns the balena name of the device,
    if running a local docker build,
    run before starting docker:
    export BALENA_DEVICE_NAME_AT_INIT="chosen_name"
    """
    return os.environ['BALENA_DEVICE_NAME_AT_INIT']


def setup(hass, config):
    """Setup a component to show Balena device information in HA"""
    hass.states.set('balena.BALENA_DEVICE_UUID', get_device_uuid())
    hass.states.set('balena.BALENA_DEVICE_NAME_AT_INIT', get_device_name())
    return True
