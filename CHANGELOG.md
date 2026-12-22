# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.37.5] - 2026-12-22

### Added
- `NSELive.insider_trading()` — insider trading (SEBI PIT) filings for `equities` and `sme`; raw NSE records with optional `symbol` and date range (filings from 03-May-2026)
- `NSELive.insider_trades()` — the individual trades inside one filing, parsed from its XBRL
- `NSELive.insider_trading_xml()` — download the raw XBRL document for one filing

## [0.37.1] - 2026-11-11

### Added
- `NSELive.event_calendar()` — board meeting / event calendar for `equities` and `sme`; raw NSE records with optional date range
- `NSELive.shareholding_pattern()` — shareholding pattern filings by broadcast/submission date for `equities`, `sme`, etc.; raw NSE records with optional `symbol` and date range
- `NSELive.shareholding_pattern_xml()` — download the raw XBRL document for one filing (entry dict or `xbrl` URL)

## [0.37.0] - 2026-10-22

### Changed
- **Breaking:** `RBI.current_rates()` now returns structured JSON-style data instead of display strings. Percentages are fractions (`5.5%` -> `0.055`), ranges are `{"min", "max"}`, values RBI shows as `-` are `None`. Keys are snake_case (`policy_repo_rate`, `crr`, ...); FX, G-Secs and T-bills are lists (`fx`, `gsec`, `tbill`); index levels are under `indices`.

### Added
- `NSELive.corporate_actions()` — corporate actions (dividends, bonus, splits, rights, etc.) by ex-date for `equities`, `sme` or `mf`; raw NSE records, optional `symbol` and date range
- `RBI.tbill_rate(days)` and `jugaad_data.rbi.RateNotAvailable` — raises when RBI shows no T-bill cut-off

### Fixed
- `current_rates()` no longer returns `'-%'` for T-bills without a recent auction
- "Standing Deposit Facility Rate" was mapped onto the `Savings Deposit Rate` key
- `BSELive` requests were rejected with 403 Access Denied: send `Referer`/`Origin` as the site root and a current Chrome `User-Agent`; non-2xx responses now raise `HTTPError` instead of failing with `JSONDecodeError`
- `BSELive.corporate_announcements()` — BSE now requires both dates; with neither given the last 30 days are used, and giving only one raises `ValueError`

## [0.36.0] - 2026-10-22

### Added
- `NSELive.integrated_filing_financials()` — quarterly financial results (Integrated Filing- Financials) for `equities` or `sme`, filterable by `period_ended` quarter end
- `NSELive.integrated_filing_governance()` — Integrated Filing- Governance filings

### Changed
- `NSELive.corporate_integrated_filing()` — `period_ended` now also accepts a `datetime.date` (sent as `DD-Mon-YYYY`, e.g. `30-Sep-2026`)

## [0.35.10] - 2026-10-06

### Added
- `jugaad_data.amfi` — download mutual fund NAV history from AMFI
  (`DownloadNAVHistoryReport_Po.aspx`)
  - `nav_history_raw(from_date, to_date, mf="")` — flat list of rows, each
    carrying `scheme_type`, `category` and `amc` context columns
  - `nav_history_df(...)` — pandas DataFrame (`nav` float, `date` datetime)
  - `nav_history_csv(...)` — save to CSV
  - `scheme_type_list()`, `category_list(...)`, `amc_list(...)` — discovery helpers
  - `jdata nav -f <from> -t <to> [-a <amc code>] [-o <file>]` — CLI command

## [0.35.5] - 2026-08-25

### Changed
- `bhavcopy_raw` now falls back to the old bhavcopy format (which includes the
  ISIN field) instead of the full bhavcopy (`sec_bhavdata_full`) when UDiff is
  unavailable
- Added `bhavcopy_old_raw` which fetches the legacy `cm{dd}{MMM}{yyyy}bhav.csv.zip`
  through the NSE reports API
  (`/api/reports?archives=[{"name": "CM - Bhavcopy(csv)", ...}]&date={DD-MMM-YYYY}&type=equities&mode=single`)
- Marked network-dependent tests in `tests/test_bhav.py` as `@pytest.mark.live`
  and added mocked offline tests for the fallback logic (CI-safe)

## [0.35.4] - 2026-08-21

### Fixed
- `bhavcopy_raw` returns legacy 15-column format for historical dates >= Jul 8, 2024
  - The daily-reports API only serves the last two trading days, so older UDiFF-era
    dates silently fell back to the legacy `sec_bhavdata_full` format
  - Added `bhavcopy_udiff_raw` which fetches the 34-column UDiFF archive
    (`/content/cm/BhavCopy_NSE_CM_0_0_0_{YYYYMMDD}_F_0000.csv.zip`) for all
    UDiFF-era dates, keeping the daily-reports API and legacy BHAVDATA-FULL as
    fallbacks

## [0.35.3] - 2026-08-21

### Added
- NSE holiday list for 2026 (Republic Day, Holi, Good Friday, Diwali, Christmas, etc.)

## [0.35.1] - 2026-08-02

### Added
- `AGENTS.md` with repo guidance for AI coding agents (commands, architecture, conventions)

## [0.35.0] - 2026-07-31

### Added
- `index_tri_raw(name, index_name, from_date, to_date)` — Total Return Index values from niftyindices.com
  - `name`: short ticker code (e.g. `"NIFTYM150MOMNTM50"`); for standard indices same as `index_name`
  - `index_name`: full display name (e.g. `"NIFTY MIDCAP150 MOMENTUM 50"`)
- `index_type_list()` — returns top-level asset class types (`Equity`, `Fixed Income`, `Multi Asset`)
- `index_subtype_list(index_type, index_group)` — returns sub-categories (e.g. `Broad Market Indices`, `Sectoral Indices`, `Strategy Indices`, `Thematic Indices`)
- `index_name_list(index_type, index_group)` — returns all available index names for a given sub-category; use to discover valid symbols for `index_raw`, `index_pe_raw`, and `index_tri_raw`

### Fixed
- `index_raw` / `index_pe_raw` broken due to niftyindices.com API path change
  - Updated endpoint paths from `/Backpage.aspx/` to `/BackPage/`
  - Updated request format: params now wrapped in `cinfo` key with added `indexName` field
  - Updated response parsing: API now returns a direct JSON array (was previously `r.json()['d']`)

## [0.34.0] - 2026-07-31

### Added
- `NSELive.corporate_integrated_filing()` — fetch corporate integrated filing results from NSE
  - Supports filtering by market segment (`index`), `symbol`, `issuer`, `period_ended`, and date range
  - Supports pagination via `page` and `size` parameters
  - `filing_type` parameter allows fetching different filing categories (default: `'Integrated Filing- Financials'`)

## [0.33.1] - 2026-03-16

### Fixed
- Issue #97: `derivatives_df()` and `derivatives_csv()` returning empty or failing with 404 error
  - NSE deprecated `/api/historical/fo/derivatives` endpoint
  - Now uses updated `/api/historicalOR/foCPV` endpoint
  - Added `year` parameter to API requests as required by new endpoint
  - Historical data availability limited to recent periods per NSE data retention

### Added
- Test coverage for `derivatives_df()` with both futures (FUTIDX) and options (OPTIDX) data
- Test coverage for `derivatives_raw()` with different instrument types
- Documentation note about historical data availability for derivatives

## [0.33.0] - 2026-03-16

### Changed
- **BREAKING CHANGE**: `stock_quote_fno()` now returns NSE NextApi response format (see API_REFERENCE.md)
  - **Old format**: Nested structure with `stocks[*].metadata` and `stocks[*].tradeInfo`
  - **New format**: Flat array structure with `data[*]` containing all contract info
  - Returns all available contracts (futures + all expiries of calls and puts) in single response
  - Each contract now includes comprehensive fields: `identifier`, `instrumentType`, `expiryDate`, `optionType`, `strikePrice`, `lastPrice`, `openInterest`, etc.
  - Response also includes `timestamp` field

### Fixed
- Issue #105: `stock_quote_fno()` returning empty data - NSE deprecated old `/api/quote-derivative` endpoint
  - Now uses NSE NextApi endpoint (`getSymbolDerivativesData`) which provides current derivatives data
  - Resolves `IndexError: list index out of range` when accessing `stocks[0]`

### Updated
- Enhanced test coverage: `test_stock_quote_fno()` now validates actual data presence, not just structure
- Updated API documentation with new response fields and format
- Updated LIVE_DATA_GUIDE with examples for processing new response format
- Updated QUICKSTART guide with new usage examples

## [0.32.0] - 2026-03-16

### Added
- New `NSEDailyReports` class to handle NSE daily-reports API (39+ report types)
- `NSEArchives.download_report()` method to download any NSE report by file key
- `NSEArchives.list_available_reports()` method to discover available report types
- Hybrid bhavcopy format support: UDiff (recent) + BHAVDATA-FULL (historical)
- Tests for new report discovery and download functionality

### Fixed
- Issue #81: NSE bhavcopy downloads failing for dates >= July 8, 2024 (BadZipFile error)
- Issue #83: Bhavcopy format change - implemented automatic fallback to BHAVDATA-FULL
- Bhavcopy now works for all dates using hybrid approach:
  - Recent dates (Jul 8, 2024+): Uses new UDiff format from daily-reports API
  - Historical dates: Uses BHAVDATA-FULL format (available for all dates)

### Changed
- `bhavcopy_raw()` now automatically handles both UDiff and BHAVDATA-FULL formats
- Data returned as-is per NSE updates (no backward compatibility guarantee)

## [0.31.2] - 2026-03-16

### Fixed
- Fixed NSE option chain APIs to work with new v3 endpoint
- Updated `index_option_chain()` and `equities_option_chain()` to use `/api/option-chain-v3` endpoint
- Added `option_chain_contract_info()` method to fetch available expiry dates
- Both option chain methods now accept optional `expiry` parameter, automatically defaulting to nearest available expiry
- Issue #112: Option chain tests were failing due to NSE API changes

## [0.31.1] - 2026-03-14

### Changed
- Added guidelines for debug/test script cleanup after development
- Enhanced branch naming requirements to clearly reflect the problem being solved
- Improved developer workflow documentation with emphasis on branch naming conventions

## [0.31] - 2026-03-14

### Changed
- Refined developer workflow documentation with explicit step-by-step guide
- Improved clarity on workflow sequence and mandatory steps
- Added detailed descriptions and best practices for each workflow step
- Updated developer workflow to use GitHub CLI (gh) for PR creation
- Added detailed examples for gh pr create command
