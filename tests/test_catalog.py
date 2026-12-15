"""Regression tests for the SIR station lists, without network access."""

import unittest
from unittest.mock import AsyncMock, MagicMock

from aiohttp import ClientConnectionError
from custom_components.sir_toscana.api import (
    SirToscanaApi,
    SirToscanaConnectionError,
    SirToscanaInvalidResponseError,
    parse_station_list,
)
from custom_components.sir_toscana.const import STATION_URL, STATIONS_URL


def response(payload):
    """Build an aiohttp request context with an asynchronous JSON decoder."""
    request = MagicMock()
    request.__aenter__.return_value = MagicMock()
    request.__aenter__.return_value.json = AsyncMock(return_value=payload)
    return request


class StationCatalogTests(unittest.IsolatedAsyncioTestCase):
    """Check station identity and handling of partial service failures."""

    def setUp(self):
        self.session = MagicMock()
        self.api = SirToscanaApi(self.session)
        self.primary = {
            "IDStazione": "TOS01001029",
            "Nome": "Dicomano ",
            "Provincia": "FI",
        }
        self.river = {"IDStazione": "TOS01004625", "Nome": "Dicomano"}
        self.well = {"IDStazione": "TOS19000601", "Nome": "5A", "Comune": "Cecina"}
        self.catalogs = {
            "": [self.primary],
            "idro": [self.river, self.primary],
            "freati": [self.well],
        }

        def get(url):
            gauge = url.split("type_gauge=")[1]
            return response(
                {"type": "featureCollection", "features": self.catalogs[gauge]}
            )

        self.session.get.side_effect = get

    async def test_merge_by_id_preserves_homonyms(self):
        catalog = await self.api.async_get_stations()
        self.assertFalse(catalog.incomplete)
        self.assertEqual(
            [x.station_id for x in catalog.stations],
            ["TOS19000601", "TOS01001029", "TOS01004625"],
        )
        self.assertEqual(catalog.stations[1].label, "Dicomano (FI) · TOS01001029")
        self.assertEqual(catalog.stations[2].name, "Dicomano")
        self.assertCountEqual(
            [call.args[0] for call in self.session.get.call_args_list],
            [STATIONS_URL.format(gauge=gauge) for gauge in self.catalogs],
        )

    async def test_missing_secondary_catalog_is_reported(self):
        self.catalogs["freati"] = []
        with self.assertLogs("custom_components.sir_toscana.api", "WARNING"):
            catalog = await self.api.async_get_stations()
        self.assertTrue(catalog.incomplete)
        self.assertEqual(len(catalog.stations), 2)

    async def test_missing_primary_catalog_is_rejected(self):
        self.catalogs[""] = []
        with self.assertRaises(SirToscanaInvalidResponseError):
            await self.api.async_get_stations()

    def test_bad_rows_do_not_hide_valid_stations(self):
        station = dict(self.primary, Comune="Rignano sull&acute;Arno ")
        catalog = parse_station_list({"features": [None, {}, station]})
        self.assertTrue(catalog.incomplete)
        self.assertEqual(len(catalog.stations), 1)
        self.assertEqual(catalog.stations[0].municipality, "Rignano sull'Arno")

    def test_invalid_lists(self):
        for data in ({}, {"features": {}}, {"features": [None, {"Nome": "X"}]}):
            with (
                self.subTest(data=data),
                self.assertRaises(SirToscanaInvalidResponseError),
            ):
                parse_station_list(data)

    async def test_station_poll_is_one_request_and_ignores_mime_type(self):
        payload = {"freati": {"value": "-7.44"}}
        request = response(payload)
        self.session.get.side_effect = None
        self.session.get.return_value = request
        data = await self.api.async_get_station_data("TOS19000601")
        self.assertEqual(data, payload)
        self.session.get.assert_called_once_with(
            STATION_URL.format(station_id="TOS19000601")
        )
        request.__aenter__.return_value.json.assert_awaited_once_with(content_type=None)

    async def test_invalid_json(self):
        request = response(None)
        request.__aenter__.return_value.json.side_effect = ValueError("invalid JSON")
        self.session.get.side_effect = None
        self.session.get.return_value = request
        with self.assertRaises(SirToscanaInvalidResponseError):
            await self.api.async_get_station_data("TOS01001029")

    async def test_transport_failure(self):
        self.session.get.side_effect = ClientConnectionError
        with self.assertRaises(SirToscanaConnectionError):
            await self.api.async_get_stations()
