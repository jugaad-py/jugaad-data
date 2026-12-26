"""A holiday must not come back as the previous trading day's full bhavcopy (#131).

NSE answers a weekday holiday with the previous trading day's file and a 200 OK,
so the DATE1 column is the only thing that says what was really served.
"""

from datetime import date

import pytest

from jugaad_data.nse import NSEArchives


HEADER = (" SYMBOL, SERIES, DATE1, PREV_CLOSE, OPEN_PRICE, HIGH_PRICE, LOW_PRICE, "
          "LAST_PRICE, CLOSE_PRICE, AVG_PRICE, TTL_TRD_QNTY, TURNOVER_LACS, "
          "NO_OF_TRADES, DELIV_QTY, DELIV_PER")


class _Response:
    def __init__(self, text):
        self.text = text


def _file_for(day):
    return (HEADER + "\n"
            "SBIN, EQ, {}, 640.0, 645.0, 650.0, 638.0, 647.0, 646.0, 644.0, "
            "12345, 800.5, 900, 4000, 65.5\n".format(day))


def _archives_serving(monkeypatch, text):
    archives = NSEArchives()
    monkeypatch.setattr(archives, "get", lambda *args, **kwargs: _Response(text))
    return archives


def test_a_holiday_raises_instead_of_returning_the_previous_trading_day(monkeypatch):
    archives = _archives_serving(monkeypatch, _file_for("25-Jan-2024"))
    with pytest.raises(ValueError) as caught:
        archives.full_bhavcopy_raw(date(2024, 1, 26))
    assert "26-Jan-2024" in str(caught.value)
    assert "25-Jan-2024" in str(caught.value)


def test_a_matching_date_is_returned_unchanged(monkeypatch):
    text = _file_for("02-Jan-2024")
    archives = _archives_serving(monkeypatch, text)
    assert archives.full_bhavcopy_raw(date(2024, 1, 2)) == text


def test_a_file_without_a_date1_column_is_returned_unchanged(monkeypatch):
    text = "SYMBOL, SERIES, CLOSE\nSBIN, EQ, 646.0\n"
    archives = _archives_serving(monkeypatch, text)
    assert archives.full_bhavcopy_raw(date(2024, 1, 2)) == text


def test_save_writes_nothing_when_the_date_does_not_match(monkeypatch, tmp_path):
    archives = _archives_serving(monkeypatch, _file_for("25-Jan-2024"))
    with pytest.raises(ValueError):
        archives.full_bhavcopy_save(date(2024, 1, 26), str(tmp_path))
    assert list(tmp_path.iterdir()) == []
