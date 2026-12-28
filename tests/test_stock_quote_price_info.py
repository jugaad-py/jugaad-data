"""Offline tests for the price fields NSELive.stock_quote returns.

The payload below is a real response from NSE's NextApi quote endpoint
(functionName=getSymbolData, symbol=AWL, 28 Dec 2026), trimmed to the fields
these tests read. NSE keeps lastPrice in orderBook, the rest in metaData, and
reports closePrice as 0 for the whole of a trading session.
"""
import pytest

from jugaad_data.nse.live import NSELive, _fill_price_info


def quote(**overrides):
    payload = {
        "orderBook": {
            "lastPrice": 152.62,
            "buyPrice1": 152.56,
            "sellPrice1": 152.6,
            "totalBuyQuantity": 181841,
            "totalSellQuantity": 247501,
        },
        "metaData": {
            "identifier": "AWLEQN",
            "symbol": "AWL",
            "series": "EQ",
            "open": 153.1,
            "dayHigh": 153.77,
            "dayLow": 151.55,
            "previousClose": 152.83,
            "averagePrice": 152.23,
            "change": -0.21,
            "pChange": -0.1374,
            "closePrice": 0,
            "basePrice": 152.83,
        },
        "priceInfo": {"tickSize": 0.01, "priceBand": "122.27-183.39"},
        "tradeInfo": {"totalTradedVolume": 1234567, "totalTradedValue": 18.8},
        "secInfo": {"listingDate": "26-Jun-2020"},
        "lastUpdateTime": "28-Dec-2026 12:08:43",
    }
    for key, value in overrides.items():
        payload[key] = value
    return payload


def live():
    """An NSELive that never opens a socket: the constructor is skipped."""
    client = NSELive.__new__(NSELive)
    client.s = None
    return client


def test_stock_quote_fills_last_price_and_close_from_the_current_payload(monkeypatch):
    client = live()
    monkeypatch.setattr(client, "_get_nextapi", lambda *a, **k: {"equityResponse": [quote()]})

    result = client.stock_quote("AWL")
    price = result["priceInfo"]

    # The README example reads these two directly and both raised KeyError.
    assert price["lastPrice"] == 152.62
    assert price["close"] == 152.83
    assert price["previousClose"] == 152.83
    assert price["open"] == 153.1
    assert price["dayHigh"] == 153.77
    assert price["dayLow"] == 151.55
    assert price["vwap"] == 152.23
    assert price["change"] == -0.21
    assert price["pChange"] == -0.1374


def test_the_rest_of_the_quote_is_returned_untouched(monkeypatch):
    client = live()
    payload = quote()
    monkeypatch.setattr(client, "_get_nextapi", lambda *a, **k: {"equityResponse": [payload]})

    result = client.stock_quote("AWL")

    assert result["metaData"]["closePrice"] == 0
    assert result["orderBook"]["lastPrice"] == 152.62
    assert result["tradeInfo"]["totalTradedVolume"] == 1234567
    assert result["lastUpdateTime"] == "28-Dec-2026 12:08:43"


def test_a_reported_close_price_wins_over_the_previous_close(monkeypatch):
    client = live()
    payload = quote()
    payload["metaData"]["closePrice"] = 151.4
    monkeypatch.setattr(client, "_get_nextapi", lambda *a, **k: {"equityResponse": [payload]})

    assert client.stock_quote("AWL")["priceInfo"]["close"] == 151.4


def test_a_field_nse_supplies_is_not_overwritten():
    payload = quote(priceInfo={"lastPrice": 152.5, "close": 149.0, "tickSize": 0.01})

    price = _fill_price_info(payload)["priceInfo"]

    assert price["lastPrice"] == 152.5
    assert price["close"] == 149.0
    assert price["previousClose"] == 152.83


def test_a_quote_without_price_info_is_returned_as_is():
    payload = quote()
    payload.pop("priceInfo")

    assert _fill_price_info(payload) == payload


def test_a_price_field_nse_reports_as_none_is_left_alone(monkeypatch):
    client = live()
    payload = quote()
    payload["metaData"]["open"] = None
    payload["metaData"]["closePrice"] = None
    monkeypatch.setattr(client, "_get_nextapi", lambda *a, **k: {"equityResponse": [payload]})

    price = client.stock_quote("AWL")["priceInfo"]

    assert "open" not in price
    assert price["close"] == 152.83  # falls back to previousClose
