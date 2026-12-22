from datetime import date, timedelta

import pytest

from jugaad_data.nse.live import NSELive

NS = "http://www.bseindia.com/xbrl/co/2017-09-15/in-bse-co"
URL = "https://nsearchives.nseindia.in/corporate/xbrl/IT_1.xml"

FILING_XML = """<?xml version="1.0" encoding="UTF-8"?>
<!--PIT V2.0 (30-04-2026)-->
<xbrli:xbrl xmlns:in-bse-co="%s" xmlns:xbrli="http://www.xbrl.org/2003/instance">
  <xbrli:context id="MainI"/><xbrli:context id="Disclosure1"/><xbrli:context id="Disclosure2"/>
  <in-bse-co:Symbol contextRef="MainI">ABC</in-bse-co:Symbol>
  <in-bse-co:NameOfThePerson contextRef="Disclosure2">Zo\u00eb Rao</in-bse-co:NameOfThePerson>
  <in-bse-co:NameOfThePerson contextRef="Disclosure1">A &amp; B Trust</in-bse-co:NameOfThePerson>
  <in-bse-co:SecuritiesAcquiredOrDisposedNumberOfSecurity contextRef="Disclosure1" unitRef="shares" decimals="INF">4100</in-bse-co:SecuritiesAcquiredOrDisposedNumberOfSecurity>
  <in-bse-co:SecuritiesAcquiredOrDisposedTransactionType contextRef="Disclosure1"> Sell </in-bse-co:SecuritiesAcquiredOrDisposedTransactionType>
  <in-bse-co:ExchangeOnWhichTheTradeWasExecuted contextRef="Disclosure2"/>
</xbrli:xbrl>""" % NS


class FakeSession:
    """Serves FILING_XML as bytes and records the requests made."""

    def __init__(self):
        self.calls = []

    def get(self, url, **kwargs):
        self.calls.append((url, kwargs))

        class Response:
            content = FILING_XML.encode("utf-8")

            def raise_for_status(self):
                pass

        return Response()


@pytest.fixture
def nse():
    n = object.__new__(NSELive)
    n.s = FakeSession()
    n.get = lambda route, payload={}: {"route": route, "payload": payload}
    return n


def test_insider_trading_payload(nse):
    result = nse.insider_trading(
        segment="sme",
        from_date=date(2026, 12, 1),
        to_date=date(2026, 12, 18),
        symbol="SASKEN",
    )

    assert result["route"] == "insider_trading"
    assert result["payload"] == {
        "index": "sme",
        "from_date": "01-12-2026",
        "to_date": "18-12-2026",
        "symbol": "SASKEN",
    }


def test_insider_trading_defaults_to_all_equities(nse):
    assert nse.insider_trading()["payload"] == {"index": "equities"}


@pytest.mark.parametrize("dates", [
    {"from_date": date(2026, 12, 1)},
    {"to_date": date(2026, 12, 1)},
])
def test_insider_trading_requires_both_dates(nse, dates):
    with pytest.raises(ValueError):
        nse.insider_trading(**dates)


@pytest.mark.parametrize("entry", [{"xmlFileName": URL}, URL])
def test_insider_trading_xml_downloads_entry_as_utf8(nse, entry):
    assert nse.insider_trading_xml(entry) == FILING_XML

    url, kwargs = nse.s.calls[0]
    assert url == URL
    assert kwargs["headers"] == {"Host": "nsearchives.nseindia.in"}


@pytest.mark.parametrize("entry", [{}, {"xmlFileName": None}, ""])
def test_insider_trading_xml_requires_url(nse, entry):
    with pytest.raises(ValueError):
        nse.insider_trading_xml(entry)


def test_insider_trades_returns_one_dict_per_disclosure_in_filing_order(nse):
    assert nse.insider_trades(URL) == [
        {
            "NameOfThePerson": "A & B Trust",
            "SecuritiesAcquiredOrDisposedNumberOfSecurity": "4100",
            "SecuritiesAcquiredOrDisposedTransactionType": "Sell",
        },
        {
            "NameOfThePerson": "Zo\u00eb Rao",
            "ExchangeOnWhichTheTradeWasExecuted": None,
        },
    ]


@pytest.mark.live
def test_insider_trading_live():
    n = NSELive()
    to_date = date.today()

    filings = n.insider_trading(from_date=to_date - timedelta(days=7), to_date=to_date)["data"]

    assert filings
    assert {"symbol", "appId", "regulation", "broadcastDateTime", "xmlFileName"} <= set(filings[0])
    trades = n.insider_trades(filings[0])
    assert trades
    assert trades[0]["NameOfThePerson"]
