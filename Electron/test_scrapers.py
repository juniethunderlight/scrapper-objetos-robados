import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from urllib.parse import parse_qs, urlparse
from unittest.mock import patch

import app
import ebay
import wallapop
import requests
from bs4 import BeautifulSoup
from selenium.common.exceptions import WebDriverException


class FakeCard:
    def __init__(self, href, title):
        self.href = href
        self.text = title

    def get_attribute(self, name):
        return self.href if name == "href" else None

    def find_elements(self, by, selector):
        return []


class FakeWorksheet:
    def __init__(self):
        self.cells = []

    def write(self, row, column, value):
        self.cells.append((row, column, value))


class ForbiddenResponse:
    text = ""

    def raise_for_status(self):
        raise requests.exceptions.HTTPError("403 Client Error: Forbidden")


class ScraperTests(unittest.TestCase):
    def test_wallapop_url_encodes_search_and_uses_default_coordinates(self):
        url = wallapop.montar_url("cámara antigua", "", "")

        self.assertEqual(
            parse_qs(urlparse(url).query),
            {
                "keywords": ["cámara antigua"],
                "longitude": ["-3.69196"],
                "latitude": ["40.41956"],
            },
        )

    def test_wallapop_keeps_direct_links_and_skips_duplicates(self):
        worksheet = FakeWorksheet()
        products = [
            FakeCard("/item/camara-123", "Cámara"),
            FakeCard("https://es.wallapop.com/item/camara-123", "Cámara duplicada"),
            FakeCard("/search?keywords=camara", "No es un anuncio"),
        ]

        next_id, result = wallapop.sacar_info_de_tarjeta(
            products, 1, None, worksheet, {}
        )

        self.assertEqual(next_id, 2)
        self.assertEqual(result, {1: {"Cámara": "https://es.wallapop.com/item/camara-123"}})
        self.assertEqual(len(worksheet.cells), 3)

    def test_ebay_builds_encoded_search_url(self):
        url = ebay.montar_url("flexo pez", "29001")

        self.assertEqual(
            parse_qs(urlparse(url).query),
            {
                "_nkw": ["flexo pez"],
                "_stpos": ["29001"],
                "LH_PrefLoc": ["99"],
                "_sadis": ["10"],
                "_fspt": ["1"],
            },
        )

    def test_ebay_parses_listing_cards_and_skips_promotions(self):
        html = """
        <ul id="srp-river-results">
          <li class="s-item"><span class="s-item__title">Flexo azul</span>
            <a class="s-item__link" href="https://ebay.test/item/1"></a></li>
          <li class="s-item"><span class="s-item__title">Shop on eBay</span>
            <a class="s-item__link" href="https://ebay.test/shop"></a></li>
        </ul>
        """
        worksheet = FakeWorksheet()

        next_id, result = ebay.sacar_info_productos(
            BeautifulSoup(html, "html.parser"), 1, None, worksheet, {}
        )

        self.assertEqual(next_id, 2)
        self.assertEqual(result, {1: {"Flexo azul": "https://ebay.test/item/1"}})
        self.assertEqual(len(worksheet.cells), 3)

    def test_ebay_reports_and_skips_http_403(self):
        errors = io.StringIO()

        with patch("ebay.requests.get", return_value=ForbiddenResponse()), redirect_stderr(
            errors
        ):
            soup = ebay.rescatar_contenido(
                "https://www.ebay.es/sch/i.html?_nkw=flexo+pez", {}
            )

        self.assertIsNone(soup)
        self.assertIn("403", errors.getvalue())

    def test_ebay_main_stops_when_request_is_blocked(self):
        errors = io.StringIO()
        worksheet = FakeWorksheet()
        with patch("ebay.rescatar_contenido", return_value=None), redirect_stderr(
            errors
        ):
            next_id, result = ebay.main("flexo pez", 1, None, worksheet, {}, "")

        self.assertEqual(next_id, 1)
        self.assertEqual(result, {})

    def test_ebay_reports_missing_result_container(self):
        errors = io.StringIO()
        with redirect_stderr(errors):
            next_id, result = ebay.sacar_info_productos(
                BeautifulSoup("<html><body>Other page</body></html>", "html.parser"),
                1,
                None,
                FakeWorksheet(),
                {},
            )

        self.assertEqual(next_id, 1)
        self.assertEqual(result, {})
        self.assertIn("no devolvió el contenedor", errors.getvalue())

    def test_app_closes_workbook_and_continues_after_wallapop_driver_error(self):
        workbook = unittest.mock.Mock()
        workbook.add_worksheet.return_value = unittest.mock.Mock()
        results = {1: {"Camara": "https://example.test/camera"}}

        with patch("app.xlsxwriter.Workbook", return_value=workbook), patch(
            "app.w.main", side_effect=WebDriverException("blocked")
        ), patch("app.e.main", return_value=(2, results)) as ebay_main:
            with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
                actual_results = app.main("camara", "", "", "")

        self.assertTrue(workbook.close.called)
        self.assertTrue(ebay_main.called)
        self.assertEqual(actual_results, results)


if __name__ == "__main__":
    unittest.main()
