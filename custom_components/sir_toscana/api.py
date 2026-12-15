"""HTTP client for SIR CFR Toscana."""

from __future__ import annotations

import asyncio
import html
import logging
from dataclasses import dataclass
from typing import Any

from aiohttp import ClientError, ClientSession

from .const import (
    CATALOG_GAUGES,
    CATALOG_TIMEOUT,
    REQUEST_TIMEOUT,
    STATION_URL,
    STATIONS_URL,
)

_LOGGER = logging.getLogger(__name__)


class SirToscanaApiError(Exception):
    """Base exception for SIR Toscana API errors."""


class SirToscanaConnectionError(SirToscanaApiError):
    """Raised when SIR Toscana cannot be reached."""


class SirToscanaInvalidResponseError(SirToscanaApiError):
    """Raised when SIR Toscana returns an invalid response."""


@dataclass(frozen=True, slots=True)
class SirStation:
    """A station identified by its SIR code, even when names coincide."""

    station_id: str
    name: str
    municipality: str = ""
    province: str = ""

    @property
    def label(self) -> str:
        """Show the location only in the station picker."""
        location = self.name
        if self.municipality and self.municipality.casefold() != self.name.casefold():
            location += f" — {self.municipality}"
        if self.province:
            location += f" ({self.province})"
        return f"{location} · {self.station_id}"


@dataclass(frozen=True, slots=True)
class SirStationCatalog:
    """Stations available to this config flow."""

    stations: list[SirStation]
    incomplete: bool = False


def _text(value: Any) -> str:
    """Trim padding in SIR fields without turning null into a name."""
    if not isinstance(value, str):
        return ""
    return " ".join(html.unescape(value).replace("´", "'").split())


def parse_station_list(data: dict[str, Any]) -> SirStationCatalog:
    """Read the flat records in the SIR featureCollection."""
    features = data.get("features")
    if not isinstance(features, list) or not features:
        raise SirToscanaInvalidResponseError("Missing or empty SIR station list")

    stations: list[SirStation] = []
    for row in features:
        if not isinstance(row, dict):
            continue

        station_id = _text(row.get("IDStazione")).upper()
        name = _text(row.get("Nome"))
        if not station_id or not station_id.isalnum() or not name:
            continue

        stations.append(
            SirStation(
                station_id=station_id,
                name=name,
                municipality=_text(row.get("Comune")),
                province=_text(row.get("Provincia")),
            )
        )

    if not stations:
        raise SirToscanaInvalidResponseError("No valid SIR stations")

    return SirStationCatalog(stations, incomplete=len(stations) != len(features))


class SirToscanaApi:
    """Async client for the public SIR Toscana monitoring endpoints."""

    def __init__(self, session: ClientSession) -> None:
        """Initialize the API client."""
        self._session = session

    async def _async_get_json(
        self, url: str, *, timeout: int = REQUEST_TIMEOUT
    ) -> dict[str, Any]:
        """SIR also serves JSON as text/html."""
        try:
            async with asyncio.timeout(timeout):
                async with self._session.get(url) as response:
                    response.raise_for_status()
                    data = await response.json(content_type=None)
        except (TimeoutError, ClientError) as err:
            raise SirToscanaConnectionError(f"SIR request failed: {url}") from err
        except ValueError as err:
            raise SirToscanaInvalidResponseError(f"Invalid JSON: {url}") from err

        if not isinstance(data, dict) or not data:
            raise SirToscanaInvalidResponseError(f"Invalid SIR response: {url}")
        return data

    async def async_get_station_data(self, station_id: str) -> dict[str, Any]:
        """Return the full measurement payload for one station."""
        return await self._async_get_json(STATION_URL.format(station_id=station_id))

    async def _async_get_catalog(self, gauge: str) -> SirStationCatalog:
        """Fetch one public JSON catalog."""
        data = await self._async_get_json(
            STATIONS_URL.format(gauge=gauge), timeout=CATALOG_TIMEOUT
        )
        return parse_station_list(data)

    async def async_get_stations(self) -> SirStationCatalog:
        """Merge the general and complementary lists, preferring general names."""
        results = await asyncio.gather(
            *(self._async_get_catalog(gauge) for gauge in CATALOG_GAUGES),
            return_exceptions=True,
        )
        stations: dict[str, SirStation] = {}
        incomplete = False

        for gauge, result in zip(CATALOG_GAUGES, results, strict=True):
            if isinstance(result, SirToscanaApiError):
                if not gauge:
                    raise result
                _LOGGER.warning("Unable to load SIR catalog %s: %s", gauge, result)
                incomplete = True
                continue
            if isinstance(result, BaseException):
                raise result

            if result.incomplete:
                _LOGGER.warning(
                    "Skipped invalid SIR station records for %s", gauge or "all"
                )
                incomplete = True

            for station in result.stations:
                stations.setdefault(station.station_id, station)

        return SirStationCatalog(
            sorted(stations.values(), key=lambda s: (s.name.casefold(), s.station_id)),
            incomplete=incomplete,
        )
