"""Offline regression for the full bhavcopy archive's overwrite option."""

from datetime import date
from unittest.mock import patch

import pytest

from jugaad_data.nse import NSEArchives


@pytest.mark.parametrize("options,existing,fetch", [
    ({}, True, False),
    ({"skip_if_present": True}, True, False),
    ({"skip_if_present": False}, True, True),
    ({"skip_if_present": True}, False, True),
    ({"skip_if_present": False}, False, True),
])
def test_full_bhavcopy_save_refresh(tmp_path, options, existing, fetch):
    day = date(2024, 1, 25)
    path = tmp_path / day.strftime("sec_bhavdata_full_%d%b%Ybhav.csv")
    old = "SYMBOL,CLOSE\nSBIN,600\n"
    new = "SYMBOL,CLOSE\nSBIN,610\n"
    if existing:
        path.write_text(old)

    archives = NSEArchives()
    with patch.object(archives, "full_bhavcopy_raw", return_value=new) as raw:
        result = archives.full_bhavcopy_save(day, str(tmp_path), **options)

    assert result == str(path)
    assert path.read_text() == (new if fetch else old)
    if fetch:
        raw.assert_called_once_with(day)
    else:
        raw.assert_not_called()


def test_full_bhavcopy_save_failed_refresh_keeps_existing_file(tmp_path):
    day = date(2024, 1, 25)
    path = tmp_path / day.strftime("sec_bhavdata_full_%d%b%Ybhav.csv")
    old = "SYMBOL,CLOSE\nSBIN,600\n"
    path.write_text(old)
    archives = NSEArchives()
    with patch.object(archives, "full_bhavcopy_raw", side_effect=ValueError("download failed")):
        with pytest.raises(ValueError, match="download failed"):
            archives.full_bhavcopy_save(day, str(tmp_path), skip_if_present=False)
    assert path.read_text() == old
