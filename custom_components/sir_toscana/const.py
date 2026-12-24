"""Constants for the SIR Toscana integration."""

from datetime import timedelta

DOMAIN = "sir_toscana"

CONF_STATION_ID = "station_id"
CONF_STATION_NAME = "station_name"
CONF_DATA_TYPES = "data_types"

BASE_URL = "https://www.cfr.toscana.it/monitoraggio"
STATION_URL = BASE_URL + "/actions.php?action=station&id={station_id}"
STATIONS_URL = BASE_URL + "/actions.php?action=list&type_gauge={gauge}"

# The general catalog omits groundwater stations and some hydrometric sites.
CATALOG_GAUGES = ("", "idro", "freati")

SUPPORTED_DATA_TYPES = (
    "anemo",
    "radio",
    "pluvio",
    "termo",
    "igro",
    "idro",
    "nivo",
    "freati",
)

DEFAULT_UPDATE_INTERVAL = timedelta(minutes=15)
REQUEST_TIMEOUT = 20
CATALOG_TIMEOUT = 35
