# Jugaad Data - API Reference

## Table of Contents

1. [NSE Live Data Module](#nse-live-data-module)
2. [NSE Historical Data Module](#nse-historical-data-module)
3. [BSE Module](#bse-module)
4. [RBI Module](#rbi-module)

---

## NSE Live Data Module

The `NSELive` class provides access to real-time market data from NSE.

### Initialization

```python
from jugaad_data.nse import NSELive

n = NSELive()
```

### Market Status and Indices

#### `market_status()`
Get status of different market segments.

```python
status = n.market_status()
# Returns list of market segments with status, index, and current value
# Includes: Capital Market, Currency, Commodity, Debt, Currency Futures
```

#### `all_indices()`
Get data for all indices at NSE.

```python
all_indices = n.all_indices()
# Returns dict with keys:
# - 'data': List of all indices with OHLC, PE, PB, DY values
# - 'timestamp': Last update time
# - 'advances': Number of stocks advanced
# - 'declines': Number of stocks declined
# - 'unchanged': Number of stocks unchanged
```

#### `live_index(symbol)`
Get detailed data for a specific index.

**Parameters:**
- `symbol` (str): Index name (e.g., "NIFTY 50", "NIFTY BANK")

**Returns:**
```python
{
    'name': str,                  # Index name
    'timestamp': str,             # Last update time
    'data': list,                 # OHLC and market data
    'metadata': dict,             # Repeated market data
    'marketStatus': dict,         # Market open/close status
    'advance': dict,              # Advances/declines
    'date30dAgo': str,           # 30-day performance
    'date365dAgo': str           # 1-year performance
}
```

#### `market_turnover()`
Get turnover across different market segments.

```python
turnover = n.market_turnover()
# Returns dict with 'data' containing:
# - Equities
# - Index Futures
# - Index Options
# - Stock Futures
# - Stock Options
# - Currency Futures
# - Currency Options
# - Commodity Futures
# - Commodity Options
# - Interest Rate Futures/Options
```

### Stock Data

#### `stock_quote(symbol)`
Get detailed quote for a stock.

**Parameters:**
- `symbol` (str): Stock symbol (e.g., "HDFC", "SBIN", "RELIANCE")

**Returns:**
```python
{
    'priceInfo': dict,           # OHLC, change, VWAP, price bands
    'info': dict,                # Company info, series, ISINflagsuspension
    'metadata': dict,            # ISIN, listing date, industry, PE ratios
    'securityInfo': dict,        # Board status, derivatives, face value
    'preOpenMarket': dict,       # Pre-open prices, order book, IEP
    'sddDetails': dict,          # SDD status
    'industryInfo': dict,        # Sector, macro data
}
```

#### `tick_data(symbol)`
Get minute-by-minute tick data for a stock.

**Parameters:**
- `symbol` (str): Stock symbol

**Returns:**
```python
{
    'grapthData': list,          # List of [timestamp (ms), price] tuples
    'timestamp': str
}
```

#### `trade_info(symbol)`
Get detailed trade information for a stock.

**Parameters:**
- `symbol` (str): Stock symbol

**Returns:**
```python
{
    'noBlockDeals': bool,
    'bulkBlockDeals': list,
    'marketDeptOrderBook': dict, # Order book with bid/ask
    'securityWiseDP': dict,      # Delivery info
}
```

#### `stock_quote_fno(symbol)` - [BREAKING CHANGE v0.33]
Get futures and options quotes for a symbol.

**Parameters:**
- `symbol` (str): Stock or index symbol (e.g., 'RELIANCE', 'NIFTY')

**Returns:**
```python
{
    'data': [
        {
            'identifier': 'FUTSTKRELIANCE30-Mar-2026XX0.00',
            'instrumentType': 'FUTSTK',           # FUTSTK (Futures) or OPTSTK (Options)
            'underlying': 'RELIANCE',
            'expiryDate': '30-Mar-2026',
            'optionType': 'XX',                  # XX (Futures), CE (Call), PE (Put)
            'strikePrice': '0.00',
            'lastPrice': 2850.5,
            'change': 15.2,
            'pchange': 0.54,
            'openPrice': 2835.0,
            'highPrice': 2860.0,
            'lowPrice': 2820.0,
            'closePrice': 2835.3,
            'prevClose': 2835.3,
            'totalTradedVolume': 45678,
            'totalTurnover': 1296789420,
            'openInterest': 123456,
            'changeinOpenInterest': 1234,
            'pchangeinOpenInterest': 1.01,
            'underlyingValue': 2850.5,
            'volumeFreezeQuantity': 240001,
            'ticksize': 0.05,
            ...other fields
        },
        ...more contracts
    ],
    'timestamp': '16-Mar-2026 15:30:00'
}
```

**Note:** Response includes all available contracts (futures + all expiries of calls and puts) for the given symbol.

### Option Chains

#### `index_option_chain(symbol, expiry_date=None)`
Get option chain for an index.

**Parameters:**
- `symbol` (str): Index symbol (e.g., "NIFTY")
- `expiry_date` (str, optional): Filter by expiry date

**Returns:**
```python
{
    'records': dict,             # Metadata and expiry dates
    'filtered': dict,            # Filtered option chain data
    # Each row contains:
    # - strikePrice
    # - CE (Call option data)
    # - PE (Put option data)
}
```

#### `equities_option_chain(symbol, expiry_date=None)`
Get option chain for equity stock.

**Parameters:**
- `symbol` (str): Stock symbol

#### `currency_option_chain(symbol, expiry_date=None)`
Get option chain for currency pair.

**Parameters:**
- `symbol` (str): Currency pair (e.g., "USDINR")

### Derivatives Data

#### `eq_derivative_turnover()`
Get equity derivative turnover data.

```python
turnover = n.eq_derivative_turnover()
# Returns derivatives ordered by turnover
# Each contract shows:
# - identifier, instrumentType, expiryDate
# - lastPrice, change, pChange
# - numberOfContractsTraded, totalTurnover
# - openInterest, underlyingValue
```

### Market Data Indices

#### `get_expiry_dates(date, contract_type=None)`
Get available contract expiry dates for a given date.

**Parameters:**
- `date` (date): Reference date
- `contract_type` (str, optional): Filter by type (e.g., "FUTSTK", "OPTIDX")

**Returns:**
```python
list  # List of datetime.date objects for contract expiries
```

### Corporate Announcements

#### `corporate_actions(segment="equities", from_date=None, to_date=None, symbol=None)`
Get corporate actions (dividend, bonus, split, rights, etc.) by ex-date. Records are returned raw; `subject` is free text.

**Parameters:**
- `segment` (str, optional): `"equities"`, `"sme"` or `"mf"` (`"debt"` returns `{"data": [], "msg": "no data found"}`)
- `from_date`, `to_date` (date, optional): Ex-date range; provide both or neither
- `symbol` (str, optional): Stock symbol filter. With no dates, returns the symbol's full history

**Returns:**
```python
[{
    'symbol': 'RELIANCE', 'isin': 'INE002A01018', 'series': 'EQ',
    'comp': 'Reliance Industries Limited', 'faceVal': '10',
    'subject': 'Bonus 1:1', 'exDate': '07-Sep-2017', 'recDate': '08-Sep-2017',
    'bcStartDate': '-', 'bcEndDate': '-', 'ndStartDate': '-', 'ndEndDate': '-',
    'caBroadcastDate': None, 'ind': '-'
}]
```

#### `corporate_announcements(symbol=None, from_date=None, to_date=None)`
Get corporate announcements/disclosures.

**Parameters:**
- `symbol` (str, optional): Stock symbol filter
- `from_date` (date, optional): Start date
- `to_date` (date, optional): End date

**Returns:**
```python
{
    'an_dt': str,                # Announcement datetime
    'symbol': str,               # Stock symbol
    'desc': str,                 # Description type
    'attchmntText': str,        # Announcement text
    'attchmntFile': str,        # PDF URL
    'fileSize': str,            # File size
    'sm_name': str,             # Company name
    'sm_isin': str,             # ISIN
    'sort_date': str            # Sort timestamp
}
```

#### `corporate_integrated_filing(index=None, symbol=None, issuer=None, period_ended=None, from_date=None, to_date=None, filing_type="Integrated Filing- Financials", page=1, size=20)`
Get corporate integrated filing results (financial results, annual reports, etc.).

**Parameters:**
- `index` (str, optional): Market segment - `'equities'`, `'sme'`, etc.
- `symbol` (str, optional): Stock symbol e.g. `'DIXON'`
- `issuer` (str, optional): Full company name e.g. `'Dixon Technologies (India) Limited'`
- `period_ended` (date or str, optional): Quarter-end filter — a `datetime.date`, a `'DD-Mon-YYYY'` string e.g. `'30-Sep-2026'`, or `'all'`
- `from_date` (date, optional): Start date filter (requires `to_date`)
- `to_date` (date, optional): End date filter (requires `from_date`)
- `filing_type` (str): Type of filing (default: `'Integrated Filing- Financials'`; also `'Integrated Filing- Governance'`)
- `page` (int): Page number for pagination (default: 1)
- `size` (int): Results per page (default: 20)

**Returns:** `{'data': [...], 'size': int, 'page': int, 'totalCount': int}` (`page` in the response is 0-based)

#### `integrated_filing_financials(index="equities", period_ended=None, symbol=None, issuer=None, from_date=None, to_date=None, page=1, size=20)`
Get Integrated Filing - Financials (quarterly financial results). Shortcut for `corporate_integrated_filing(filing_type="Integrated Filing- Financials")`.

**Parameters:**
- `index` (str): `'equities'` or `'sme'` (default: `'equities'`)
- `period_ended` (date or str, optional): Quarter end, e.g. `date(2026, 9, 30)` or `'30-Sep-2026'`
- `symbol`, `issuer`, `from_date`, `to_date`, `page`, `size`: as in `corporate_integrated_filing`

**Example:**
```python
from datetime import date
from jugaad_data.nse import NSELive
n = NSELive()
r = n.integrated_filing_financials(index="equities", period_ended=date(2026, 9, 30))
r['totalCount']        # 263
r['data'][0]['symbol'] # 'VARMORA'
r['data'][0]['xbrl']   # link to XBRL file
```

**Record format:**
```python
{
    'symbol': 'VARMORA',
    'cmName': 'Varmora Granito Limited',   # Company name
    'type': 'Integrated Filing- Financials',
    'type_Sub': 'Original',                # Original / Revised
    'qe_Date': '30-SEP-2026',              # Quarter end
    'audited': 'Un-Audited',
    'consolidated': 'Consolidated',        # Consolidated / Standalone
    'broadcast_Date': '20-Oct-2026 01:54:12',
    'revised_Date': None,
    'revision_Remark': None,
    'seq_Id': '202495',
    'xbrl': 'https://nsearchives.nseindia.com/corporate/xbrl/...xml',
    'ixbrl': 'https://nsearchives.nseindia.com/corporate/ixbrl/...html',
    'pdf_attach': '...',
    'xbrlFileSize': '61.85 KB',
    'ixbrlFileSize': '81.42 KB',
}
```

#### `integrated_filing_governance(index=None, period_ended=None, symbol=None, issuer=None, from_date=None, to_date=None, page=1, size=20)`
Get Integrated Filing - Governance filings. Rarely used. Shortcut for `corporate_integrated_filing(filing_type="Integrated Filing- Governance")`.

**Parameters:** same as `integrated_filing_financials`, except `index` defaults to `None` (NSE currently appears to ignore it for governance filings).

**Returns:** same structure as `integrated_filing_financials`; `audited` and `consolidated` are `None`, `type_Sub` is e.g. `'New'`.

#### `insider_trading(segment="equities", from_date=None, to_date=None, symbol=None)`
Get insider trading (SEBI PIT) filings, newest first. Filings start on 03-May-2026.

**Parameters:**
- `segment` (str): `"equities"` (default) or `"sme"`
- `from_date`, `to_date` (date, optional): broadcast date range; give both or neither
- `symbol` (str, optional): stock symbol

**Returns:** dict with `data`, a list of raw NSE records (`symbol`, `companyName`, `appId`, `regulation`, `typeOfSubmission`, `broadcastDateTime`, `xmlFileName`, ...)

#### `insider_trades(entry)`
Get the trades inside one filing. `entry` is a record from `insider_trading()` or its `xmlFileName` URL.

**Returns:** list of dicts, one per trade, keyed by XBRL element name (`NameOfThePerson`, `SecuritiesAcquiredOrDisposedTransactionType`, ...). Values are strings as filed, or `None`.

#### `insider_trading_xml(entry)`
Download the raw XBRL document for one filing. Takes the same `entry` as `insider_trades()`.

---

## NSE Historical Data Module

Download historical OHLC data and bhavcopies.

### Bhavcopies

#### `bhavcopy_save(date, path)`
Download equity bhavcopy for a date.

**Parameters:**
- `date` (datetime.date): Date to download
- `path` (str): Directory to save CSV file

**File format:** `cm{date}bhav.csv`

#### `full_bhavcopy_save(date, path)`
Download full equity bhavcopy (includes delivery data).

**Parameters:**
- `date` (datetime.date): Date to download
- `path` (str): Directory to save CSV file

**File format:** `cm{date}bhav.csv` with delivery percentage

#### `bhavcopy_fo_save(date, path)`
Download futures & options bhavcopy.

**Parameters:**
- `date` (datetime.date): Date to download
- `path` (str): Directory to save CSV file

**File format:** `fo{date}bhav.csv`

#### `bhavcopy_index_save(date, path)`
Download index bhavcopy.

**Parameters:**
- `date` (datetime.date): Date to download
- `path` (str): Directory to save CSV file

**File format:** `ind{date}bhav.csv`

### Historical Stock Data

#### `stock_df(symbol, from_date, to_date, series="EQ")`
Download historical stock data as pandas DataFrame.

**Parameters:**
- `symbol` (str): Stock symbol
- `from_date` (datetime.date): Start date
- `to_date` (datetime.date): End date
- `series` (str): Series type - "EQ" (default), "BE", etc.

**Returns:** pandas DataFrame with columns:
```
DATE, SERIES, OPEN, HIGH, LOW, PREV. CLOSE, LTP, CLOSE, 
VWAP, 52W H, 52W L, VOLUME, VALUE, NO OF TRADES, SYMBOL
```

#### `stock_csv(symbol, from_date, to_date, series="EQ", output=None)`
Download historical stock data and save to CSV.

**Parameters:**
- Same as `stock_df()`
- `output` (str): Path for output CSV file

### Historical Index Data

#### `index_df(symbol, from_date, to_date)`
Download historical index data as pandas DataFrame.

**Parameters:**
- `symbol` (str): Index name (e.g., "NIFTY 50")
- `from_date` (datetime.date): Start date
- `to_date` (datetime.date): End date

**Returns:** DataFrame with columns:
```
Index Name, INDEX_NAME, HistoricalDate, OPEN, HIGH, LOW, CLOSE
```

#### `index_csv(symbol, from_date, to_date, output=None)`
Download historical index data and save to CSV.

### Derivatives Data

#### `expiry_dates(date, contract_type=None)`
Get available expiry dates for contracts.

**Parameters:**
- `date` (datetime.date): Reference date
- `contract_type` (str, optional): Filter (e.g., "FUTSTK", "OPTIDX", "OPTIDX")

**Returns:**
```python
list  # List of datetime.date objects
```

#### `derivatives_df(symbol, from_date, to_date, expiry_date, instrument_type, option_type=None, strike_price=None)`
Download derivatives historical data as DataFrame.

**Parameters:**
- `symbol` (str): Stock/Index symbol
- `from_date` (datetime.date): Start date
- `to_date` (datetime.date): End date
- `expiry_date` (datetime.date): Contract expiry date
- `instrument_type` (str): "FUTSTK", "FUTIDX", "OPTSTK", "OPTIDX"
- `option_type` (str): "CE" or "PE" (for options only)
- `strike_price` (float): Strike price (for options only)

**Returns:** DataFrame with contract-specific columns

#### `derivatives_csv(symbol, from_date, to_date, expiry_date, instrument_type, option_type=None, strike_price=None, output=None)`
Download derivatives data and save to CSV.

**Parameters:**
- Same as `derivatives_df()`
- `output` (str): Path for output CSV file

**Note on Historical Data:**
- As of v0.34.0+, the derivatives API endpoint has been updated to use NSE's new `/api/historicalOR/foCPV` endpoint
- Historical data is available for recent periods (typically current and past few months)
- Data availability depends on NSE's data retention policies
- For very old historical data (prior to ~6 months), data may not be available

### NSE Daily Reports

#### `list_available_reports()`
Discover all available daily reports from NSE.

**Parameters:** None

**Returns:**
```python
list  # List of dictionaries with 'key' and 'name' for each report
```

**Example:**
```python
from jugaad_data.nse import list_available_reports

reports = list_available_reports()
# Returns: [{'key': 'CM-VOLATILITY', 'name': 'CM Volatility'}, ...]
```

#### `download_report(report_key, to_date=None, output=None)`
Download any NSE daily report (39+ report types available).

**Parameters:**
- `report_key` (str): Report key (e.g., "CM-VOLATILITY", "NIFTY-50-ADVANCE-DECLINE")
- `to_date` (datetime.date, optional): Date for report (defaults to NSE current date)
- `output` (str, optional): Path for output file

**Returns:** File saved at `output` path or temp directory

**Example:**
```python
from jugaad_data.nse import download_report

# List available reports first
download_report("CM-VOLATILITY", output="/path/to/file.csv")
```

#### `stock_df(symbol, from_date, to_date)` - Format Note
As of July 8, 2024, NSE transitioned from direct CSV format to compressed UDiff format. The library handles this automatically:
- Dates >= July 8, 2024: Returns UDiff format (newer column structure)
- Historical dates: Falls back to BHAVDATA-FULL format

Both formats are returned as raw CSV data with no column mapping. See [HISTORICAL_DATA_GUIDE](HISTORICAL_DATA_GUIDE.md) for detailed column specifications.

---

## BSE Module

Currently includes live data fetching for BSE stocks.

```python
from jugaad_data.bse import BSELive

# Note: BSE module implementation varies by version
```

---

## RBI Module

Fetch economic data from Reserve Bank of India website.

### Initialization

```python
from jugaad_data.rbi import RBI

r = RBI()
```

### Methods

#### `current_rates()`
Get current rates from the RBI home page. Percentages are fractions (`5.5%` -> `0.055`), ranges are `{"min", "max"}` dicts, and values RBI shows as `-` are `None`.

**Returns:**
```python
{
    'policy_repo_rate': float,
    'standing_deposit_facility_rate': float,
    'marginal_standing_facility_rate': float,
    'bank_rate': float,
    'fixed_reverse_repo_rate': float,
    'crr': float,
    'slr': float,
    'base_rate': {'min': float, 'max': float},
    'mclr_overnight': {'min': float, 'max': float},
    'savings_deposit_rate': float,
    'term_deposit_rate_gt_1y': {'min': float, 'max': float},
    'call_rate': {'min': float, 'max': float},
    'fx': [{'currency': str, 'units': int, 'inr': float}],           # INR per `units` of currency
    'gsec': [{'coupon': float, 'maturity_year': int, 'yield': float | None}],
    'tbill': [{'days': int, 'yield': float | None}],                  # 91, 182, 364
    'indices': {'sensex': float, 'nifty_50': float}
}
```

#### `tbill_rate(days)`
Cut-off yield (fraction) of the 91, 182 or 364 day T-bill. Raises `jugaad_data.rbi.RateNotAvailable` when RBI shows no value.

---

## Data Structures

### Price Information

Standard price info returned in live quotes:

```python
{
    'lastPrice': float,
    'change': float,
    'pChange': float,              # Percentage change
    'previousClose': float,
    'open': float,
    'high': float,
    'low': float,
    'close': float,
    'vwap': float,                 # Volume weighted average price
    'lowerCP': str,                # Lower circuit
    'upperCP': str,                # Upper circuit
    'pPriceBand': str,
    'basePrice': float,
    'weekHighLow': dict,
    'yearHighLow': dict,
    'intraDayHighLow': dict
}
```

### Market Depth

Order book information:

```python
{
    'totalBuyQuantity': int,
    'totalSellQuantity': int,
    'bid': list,                   # Bid levels
    'ask': list,                   # Ask levels
    # Each level: {'price': float, 'quantity': int}
}
```

---

## Error Handling

Common exceptions:

```python
try:
    df = stock_df(symbol="INVALID", from_date=date(2020,1,1), to_date=date(2020,1,31))
except Exception as e:
    print(f"Error: {e}")
```

---

## Rate Limiting

- NSE may have rate limits during high traffic
- Add delays between requests for production systems
- Corporate actions and holidays may affect data availability

---

## Date Formats

All dates should be `datetime.date` objects:

```python
from datetime import date
from_date = date(2020, 1, 1)
to_date = date(2020, 12, 31)
```

Not strings: Use `date(2020,1,1)` not `"2020-01-01"`

---

## Additional Resources

- GitHub: https://github.com/jugaad-py/jugaad-data
- Issues & Feature Requests: https://github.com/jugaad-py/jugaad-data/issues
