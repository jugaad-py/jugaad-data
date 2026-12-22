"""
    Implements live data fetch functionality
"""
from datetime import datetime
from lxml import etree
from requests import Session
from ..util import live_cache


class NSEBlockedError(Exception):
    """Raised when NSE returns a non-JSON response (e.g. 403 Access Denied)."""


class NSELive:
    time_out = 5
    base_url = "https://www.nseindia.in/api"
    nextapi_url = "https://www.nseindia.in/api/NextApi/apiClient/GetQuoteApi"
    page_url = "https://www.nseindia.in/get-quotes/equity?symbol=LT"
    _routes = {
            "stock_meta": "/equity-meta-info",
            "stock_quote": "/quote-equity",
            "stock_derivative_quote": "/quote-derivative",
            "stock_derivatives_data": "/NextApi/apiClient/GetQuoteApi",
            "market_status": "/marketStatus",
            "chart_data": "/chart-databyindex",
            "market_turnover": "/market-turnover",
            "equity_derivative_turnover": "/equity-stock",
            "all_indices": "/allIndices",
            "live_index": "/equity-stock-indices",
            "option_chain_v3": "/option-chain-v3",
            "option_chain_contract_info": "/option-chain-contract-info",
            "currency_option_chain": "/option-chain-currency",
            "pre_open_market": "/market-data-pre-open",
            "holiday_list": "/holiday-master?type=trading",
            "corporate_announcements": "/corporate-announcements",
            "corporate_actions": "/corporates-corporateActions",
            "event_calendar": "/event-calendar",
            "corporate_share_holdings": "/corporate-share-holdings-master",
            "integrated_filing": "/integrated-filing-results",
            "annual_reports": "/annual-reports",
            "insider_trading": "/corporates-pit-gg"
    }
    
    def __init__(self):
        self.s = Session()
        h = {
            "Host": "www.nseindia.in",
            "Referer": "https://www.nseindia.in/get-quotes/equity?symbol=SBIN",
            "X-Requested-With": "XMLHttpRequest",
            "pragma": "no-cache",
            "sec-fetch-dest": "empty",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "same-origin",
            "User-Agent": "Mozilla/5.0 (Windows NT 11.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.6998.166 Safari/537.36",
            "Sec-CH-UA": '"Google Chrome";v="134", "Chromium";v="134", "Not?A_Brand";v="99"',
            "Sec-CH-UA-Mobile": "?0",
            "Sec-CH-UA-Platform": '"Windows"',
            "DNT": "1",
            "Upgrade-Insecure-Requests": "1",
            "Accept": "*/*",
            "Accept-Encoding": "gzip, deflate",
            "Accept-Language": "en-GB,en-US;q=0.9,en;q=0.8",
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            }
        self.s.headers.update(h)
        self.s.get(self.page_url)

    def _json(self, url_attr, path, params):
        """GET and parse JSON; raise NSEBlockedError on a non-JSON (blocked) response."""
        r = self.s.get(getattr(self, url_attr) + path, params=params)
        try:
            return r.json()
        except ValueError:
            raise NSEBlockedError(
                "NSE returned a non-JSON response (HTTP %s) for %s - the request "
                "was likely blocked (403 Access Denied)." % (r.status_code, r.url))

    def get(self, route, payload={}):
        return self._json("base_url", self._routes[route], payload)

    def _get_nextapi(self, function_name, **params):
        """Call NextApi endpoint with functionName and additional parameters.
        
        Args:
            function_name: The functionName parameter for NextApi
            **params: Additional query parameters
        
        Returns:
            Parsed JSON response from NextApi
        """
        query_params = {"functionName": function_name}
        query_params.update(params)
        return self._json("nextapi_url", "", query_params)

    @live_cache
    def stock_quote(self, symbol, market_type="N", series="EQ"):
        """Fetch live quote for an equity symbol.

        Args:
            symbol:      NSE stock symbol e.g. 'HDFCBANK'
            market_type: Market type code (default 'N' = Normal market)
            series:      Trading series (default 'EQ' = Equity)

        Returns:
            Dict with keys: metaData, priceInfo, tradeInfo, secInfo, orderBook, lastUpdateTime
        """
        r = self._get_nextapi("getSymbolData", marketType=market_type, series=series, symbol=symbol)
        return r["equityResponse"][0]

    @live_cache
    def stock_quote_fno(self, symbol):
        """Fetch live derivatives (futures & options) data for a symbol.
        
        Args:
            symbol: Stock/Index symbol (e.g., 'HDFC', 'NIFTY')
        
        Returns:
            Dictionary with derivatives data:
            {
                "data": [
                    {
                        "identifier": "OPTSTKHDFC30-Mar-2026CE2500.00",
                        "instrumentType": "OPTSTK",  # OPTSTK or FUTSTK
                        "underlying": "HDFC",
                        "expiryDate": "30-Mar-2026",
                        "optionType": "CE",  # CE, PE, or XX for futures
                        "strikePrice": "2500.00",
                        "lastPrice": 125.5,
                        "openInterest": 1234,
                        "totalTradedVolume": 5000,
                        "openPrice": 120.0,
                        "highPrice": 130.0,
                        "lowPrice": 119.5,
                        "changeInOpenInterest": 100,
                        ...more fields
                    },
                    ...more contracts
                ],
                "timestamp": "..."
            }
        
        Note: This uses the NSE NextApi endpoint (getSymbolDerivativesData).
        Returns all available contracts for the given symbol.
        """
        return self._get_nextapi("getSymbolDerivativesData", symbol=symbol)

    @live_cache
    def trade_info(self, symbol, market_type="N", series="EQ"):
        """Fetch trade info (order book depth, traded volumes) for an equity symbol.

        Args:
            symbol:      NSE stock symbol e.g. 'HDFCBANK'
            market_type: Market type code (default 'N' = Normal market)
            series:      Trading series (default 'EQ' = Equity)

        Returns:
            Dict with keys: metaData, priceInfo, tradeInfo, secInfo, orderBook, lastUpdateTime
        """
        r = self._get_nextapi("getSymbolData", marketType=market_type, series=series, symbol=symbol)
        return r["equityResponse"][0]

    @live_cache
    def market_status(self):
        return self.get("market_status", {})

    @live_cache
    def chart_data(self, symbol, indices=False):
        data = {"index" : symbol + "EQN"}
        if indices:
            data["index"] = symbol
            data["indices"] = "true"
        return self.get("chart_data", data)
    
    @live_cache
    def tick_data(self, symbol, indices=False):
        return self.chart_data(symbol, indices)

    @live_cache
    def market_turnover(self):
        return self.get("market_turnover")

    @live_cache
    def eq_derivative_turnover(self, type="allcontracts"):
        data = {"index": type}
        return self.get("equity_derivative_turnover", data)
    
    @live_cache
    def all_indices(self):
        return self.get("all_indices")

    def live_index(self, symbol="NIFTY 50"):
        data = {"index" : symbol}
        return self.get("live_index", data)
    
    @live_cache
    def option_chain_contract_info(self, symbol):
        """Get available expiry dates and strike prices for an option chain symbol."""
        data = {"symbol": symbol}
        return self.get("option_chain_contract_info", data)

    @live_cache
    def index_option_chain(self, symbol="NIFTY", expiry=None):
        """Fetch option chain data for index.
        
        Args:
            symbol: Index symbol (e.g., 'NIFTY', 'BANKNIFTY')
            expiry: Optional expiry date in format 'DD-MMM-YYYY' (e.g., '30-Mar-2026')
                   If not provided, fetches contract info to get the nearest expiry
        """
        # If expiry is not provided, get the nearest one
        if not expiry:
            contract_info = self.option_chain_contract_info(symbol)
            if contract_info.get("expiryDates"):
                expiry = contract_info["expiryDates"][0]
        
        # Fetch option chain data
        data = {"type": "Indices", "symbol": symbol}
        if expiry:
            data["expiry"] = expiry
        
        return self.get("option_chain_v3", data)

    @live_cache
    def equities_option_chain(self, symbol, expiry=None):
        """Fetch option chain data for equity.
        
        Args:
            symbol: Stock symbol (e.g., 'RELIANCE', 'INFY')
            expiry: Optional expiry date in format 'DD-MMM-YYYY' (e.g., '27-Mar-2026')
                   If not provided, fetches contract info to get the nearest expiry
        """
        # If expiry is not provided, get the nearest one
        if not expiry:
            contract_info = self.option_chain_contract_info(symbol)
            if contract_info.get("expiryDates"):
                expiry = contract_info["expiryDates"][0]
        
        # Fetch option chain data
        data = {"type": "Equity", "symbol": symbol}
        if expiry:
            data["expiry"] = expiry
        
        return self.get("option_chain_v3", data)

    @live_cache
    def currency_option_chain(self, symbol="USDINR"):
        data = {"symbol": symbol}
        return self.get("currency_option_chain", data)

    @live_cache
    def live_fno(self):
        return self.live_index("SECURITIES IN F&O")
    
    @live_cache
    def pre_open_market(self, key="NIFTY"):
        data = {"key": key}
        return self.get("pre_open_market", data)
    
    @live_cache
    def holiday_list(self):
        return self.get("holiday_list", {})

    def corporate_integrated_filing(self, index=None, symbol=None, issuer=None,
                                     period_ended=None, from_date=None, to_date=None,
                                     filing_type="Integrated Filing- Financials",
                                     page=1, size=20):
        """
        Returns corporate integrated filing results from NSE.
        (https://www.nseindia.in/companies-listing/corporate-filings-integrated-filing)

        Args:
            index:       Market segment - 'equities', 'sme', etc. (optional)
            symbol:      Stock symbol e.g. 'DIXON' (optional)
            issuer:      Full company name e.g. 'Dixon Technologies (India) Limited' (optional)
            period_ended: Quarter-end filter - datetime.date, a 'DD-Mon-YYYY' string
                         e.g. '30-Sep-2026', or 'all' (optional)
            from_date:   datetime.date - start date filter (optional, requires to_date)
            to_date:     datetime.date - end date filter (optional, requires from_date)
            filing_type: Type of filing (default: 'Integrated Filing- Financials')
            page:        Page number for pagination (default: 1)
            size:        Number of results per page (default: 20)

        Returns:
            Dict with keys: data (list of filing records), size, page (0-based),
                            totalCount
        """
        payload = {"type": filing_type, "page": page, "size": size}

        if index:
            payload["index"] = index
        if symbol:
            payload["symbol"] = symbol
        if issuer:
            payload["issuer"] = issuer
        if period_ended:
            if hasattr(period_ended, "strftime"):
                period_ended = period_ended.strftime("%d-%b-%Y")
            payload["period_ended"] = period_ended
        if from_date and to_date:
            payload["from_date"] = from_date.strftime("%d-%m-%Y")
            payload["to_date"] = to_date.strftime("%d-%m-%Y")
        elif from_date or to_date:
            raise Exception("Please provide both from_date and to_date")

        return self.get("integrated_filing", payload)

    def integrated_filing_financials(self, index="equities", period_ended=None, symbol=None,
                                     issuer=None, from_date=None, to_date=None,
                                     page=1, size=20):
        """
        Returns Integrated Filing - Financials (quarterly financial results) from NSE.
        (https://www.nseindia.in/companies-listing/corporate-integrated-filing)

        Args:
            index:        Market segment - 'equities' or 'sme' (default: 'equities')
            period_ended: Quarter-end filter - datetime.date, a 'DD-Mon-YYYY' string
                          e.g. '30-Sep-2026', or 'all' (optional)
            symbol:       Stock symbol e.g. 'DIXON' (optional)
            issuer:       Full company name (optional)
            from_date:    datetime.date - start date filter (optional, requires to_date)
            to_date:      datetime.date - end date filter (optional, requires from_date)
            page:         Page number for pagination (default: 1)
            size:         Number of results per page (default: 20)

        Returns:
            Dict with keys: data, size, page (0-based), totalCount.
            Each record in data has keys: symbol, cmName, type, type_Sub, qe_Date,
            audited, consolidated, broadcast_Date, revised_Date, xbrl, ixbrl, etc.
        """
        return self.corporate_integrated_filing(index=index, symbol=symbol, issuer=issuer,
                                                period_ended=period_ended,
                                                from_date=from_date, to_date=to_date,
                                                filing_type="Integrated Filing- Financials",
                                                page=page, size=size)

    def integrated_filing_governance(self, index=None, period_ended=None, symbol=None,
                                     issuer=None, from_date=None, to_date=None,
                                     page=1, size=20):
        """
        Returns Integrated Filing - Governance filings from NSE.
        (https://www.nseindia.in/companies-listing/corporate-integrated-filing)

        Args:
            index:        Market segment - 'equities' or 'sme' (optional; NSE currently
                          appears to ignore it for governance filings)
            period_ended: Quarter-end filter - datetime.date, a 'DD-Mon-YYYY' string
                          e.g. '30-Sep-2026', or 'all' (optional)
            symbol:       Stock symbol e.g. 'DIXON' (optional)
            issuer:       Full company name (optional)
            from_date:    datetime.date - start date filter (optional, requires to_date)
            to_date:      datetime.date - end date filter (optional, requires from_date)
            page:         Page number for pagination (default: 1)
            size:         Number of results per page (default: 20)

        Returns:
            Dict with keys: data, size, page (0-based), totalCount.
            Records have the same keys as integrated_filing_financials, with
            audited and consolidated set to None.
        """
        return self.corporate_integrated_filing(index=index, symbol=symbol, issuer=issuer,
                                                period_ended=period_ended,
                                                from_date=from_date, to_date=to_date,
                                                filing_type="Integrated Filing- Governance",
                                                page=page, size=size)

    def annual_reports(self, symbol, index="equities", issuer=None):
        """
        Returns the annual reports filed by a company on NSE.
        (https://www.nseindia.in/api/annual-reports)

        Args:
            symbol: Stock symbol e.g. 'YATHARTH'
            index:  Market segment - 'equities' (default) or 'sme'
            issuer: Full company name (optional; NSE works without it)

        Returns:
            Dict with key data: list of records (newest first) with keys
            companyName, fromYr, toYr, submission_type, broadcast_dttm,
            disseminationDateTime, timeTaken, fileName (URL of the PDF/zip),
            attFileSize. Older records may have None/'-' for some fields.
        """
        params = {"index": index, "symbol": symbol}
        if issuer:
            params["issuer"] = issuer
        return self.get("annual_reports", params)

    @live_cache
    def symbol_meta(self, symbol):
        """Fetch metadata for a symbol (FNO eligibility, delisting status, market type, etc.).

        Args:
            symbol: NSE stock symbol e.g. 'HDFCBANK'

        Returns:
            Dict with keys: symbol, companyName, activeSeries, isFNOSec, isCASec,
                            isSLBSec, isDebtSec, isETFSec, isDelisted, isin, marketType, etc.
        """
        return self._get_nextapi("getMetaData", symbol=symbol)

    @live_cache
    def symbol_name(self, symbol):
        """Fetch company name for a symbol.

        Args:
            symbol: NSE stock symbol e.g. 'HDFCBANK'

        Returns:
            Dict with keys: symbol, companyName
        """
        return self._get_nextapi("getSymbolName", symbol=symbol)

    @live_cache
    def top_stocks(self):
        """Fetch top gainers, losers, most active stocks by value/volume, 52-week highs/lows.

        Returns:
            Dict with keys: topGainers, topLoosers, mostActiveValue, mostActiveVolume,
                            volumeSpurtsValue, etfWatchValue, fiftyTwoWeekHigh, fiftyTwoWeekLow, timestamp
        """
        return self._get_nextapi("getTopTenStock")

    @live_cache
    def block_deal_session(self):
        """Fetch current block deal session status and deals.

        Returns:
            Dict with key: data (list of block deals)
        """
        return self._get_nextapi("getBlockDealSession")

    @live_cache
    def reg_details(self, symbol):
        """Fetch regulatory/compliance details for a symbol.

        Args:
            symbol: NSE stock symbol e.g. 'HDFCBANK'

        Returns:
            List of regulatory detail records
        """
        return self._get_nextapi("getRegDetails", symbol=symbol)

    @live_cache
    def symbol_chart_data(self, symbol, series="EQ", days="1D"):
        """Fetch intraday or historical chart data for a symbol.

        Args:
            symbol: NSE stock symbol e.g. 'HDFCBANK'
            series: Trading series (default 'EQ'). Appended as suffix to form the chart identifier.
            days:   Time period for chart data (default '1D')

        Returns:
            Dict with keys: identifier, name, grapthData, closePrice
        """
        return self._get_nextapi("getSymbolChartData", symbol=symbol + series + "N", days=days)

    @live_cache
    def yearwise_data(self, symbol, series="EQ"):
        """Fetch year-wise price/volume summary for a symbol.

        Args:
            symbol: NSE stock symbol e.g. 'HDFCBANK'
            series: Trading series (default 'EQ'). Appended as suffix to form the identifier.

        Returns:
            List of year-wise data records
        """
        return self._get_nextapi("getYearwiseData", symbol=symbol + series + "N")

    @live_cache
    def index_list(self, symbol):
        """Fetch list of indices the symbol is a constituent of.

        Args:
            symbol: NSE stock symbol e.g. 'HDFCBANK'

        Returns:
            List of index names
        """
        return self._get_nextapi("getIndexList", symbol=symbol)

    @live_cache
    def quote_index_data(self):
        """Fetch live quote data for all major indices.

        Returns:
            List of index quote records
        """
        return self._get_nextapi("getQuoteIndexData")

    def corporate_announcements(self, segment='equities', from_date=None, to_date=None, symbol=None):
        """
            This function returns the corporate annoucements 
            (https://www.nseindia.in/companies-listing/corporate-filings-announcements)
        """

        #from_date: 02-12-2024
        #to_date: 06-12-2024
        #symbol: 
        payload = {"index": segment}

        if from_date and to_date:
            payload['from_date'] = from_date.strftime("%d-%m-%Y")
            payload['to_date']   = to_date.strftime("%d-%m-%Y")
        elif from_date or to_date:
            raise Exception("Please provide both from_date and to_date")
        if symbol:
            payload['symbol'] = symbol
        return self.get("corporate_announcements", payload)

    def corporate_actions(self, segment="equities", from_date=None, to_date=None, symbol=None):
        """Corporate actions by ex-date
        (https://www.nseindia.in/companies-listing/corporate-filings-actions)
        Returns the raw NSE records (list of dicts) unchanged. The free-text
        `subject` is not parsed, e.g. "Bonus 1:1", "Rights 1:15 @ Premium Rs 1247",
        "Face Value Split (Sub-Division) - From Rs10/- Per Share To Rs 5/- Per Share".

        Fields: symbol, isin, series, comp (company name), faceVal, subject,
        exDate (DD-Mon-YYYY, "-" if none), recDate, bcStartDate, bcEndDate,
        ndStartDate, ndEndDate, caBroadcastDate, ind. Missing values are "-"
        or None.

        Behaviour observed against live NSE:
        - segment: "equities" (includes govt securities, series GS), "sme" and
          "mf" return records. "debt" (and unknown values) return
          {"data": [], "msg": "no data found"} (a dict, not a list).
          For "sme" and "mf" the isin field may not be a real ISIN.
        - A full-year range returns thousands of records in one call
          (equities 2024: ~2,700).
        - from_date/to_date filter on ex-date.
        - symbol with a date range filters inside that range (RELIANCE
          2017-2020: dividends, Bonus 1:1 on 07-Sep-2017, Rights 1:15 on
          13-May-2020; no split in that window).
        - No dates: without symbol only a short upcoming window is returned
          (a few records around today). With symbol alone the company's
          full history is returned (RELIANCE: 2011 to the next upcoming
          dividend).
        """
        payload = {"index": segment}

        if from_date and to_date:
            payload['from_date'] = from_date.strftime("%d-%m-%Y")
            payload['to_date']   = to_date.strftime("%d-%m-%Y")
        elif from_date or to_date:
            raise Exception("Please provide both from_date and to_date")
        if symbol:
            payload['symbol'] = symbol
        return self.get("corporate_actions", payload)

    def event_calendar(self, segment="equities", from_date=None, to_date=None):
        """Board meeting / event calendar from NSE
        (https://www.nseindia.in/companies-listing/corporate-filings-event-calendar)

        Returns the raw NSE records (list of dicts) unchanged.

        Fields: symbol, company, purpose, bm_desc, date (DD-Mon-YYYY).
        `purpose` is a short category such as "Financial Results"; `bm_desc`
        is the free-text board meeting description.

        Behaviour observed against live NSE:
        - segment: "equities" and "sme" return records, but with different
          schemas. The "sme" records use bm_symbol, sm_name, bm_purpose,
          bm_desc, bm_date, attachment, etc.
        - from_date/to_date filter on the event date, inclusive.
        - With no dates, NSE returns a short upcoming window around today.

        Args:
            segment: "equities" (default) or "sme"
            from_date: datetime.date - start date (requires to_date)
            to_date: datetime.date - end date (requires from_date)
        """
        payload = {"index": segment}

        if from_date and to_date:
            payload['from_date'] = from_date.strftime("%d-%m-%Y")
            payload['to_date'] = to_date.strftime("%d-%m-%Y")
        elif from_date or to_date:
            raise Exception("Please provide both from_date and to_date")
        return self.get("event_calendar", payload)

    def shareholding_pattern(self, segment="equities", from_date=None, to_date=None, symbol=None):
        """Shareholding pattern filings by broadcast/submission date
        (https://www.nseindia.in/companies-listing/corporate-filings-shareholding-pattern)

        Returns the raw NSE records (list of dicts) unchanged. Each record
        describes one filing and includes the ``xbrl`` URL of the actual
        shareholding pattern document, which can be parsed with
        ``shareholding_pattern_xml()``.

        Fields include: symbol, isin, name, date, broadcastDate,
        submissionDate, pr_and_prgrp (promoter %), public_val (public %),
        revisedData, revisedStatus, xbrl, xbrlFileSize.

        Args:
            segment: "equities" (default), "sme", etc.
            from_date: datetime.date - start date (requires to_date)
            to_date: datetime.date - end date (requires from_date)
            symbol: Optional NSE symbol to filter by
        """
        payload = {"index": segment}

        if from_date and to_date:
            payload['from_date'] = from_date.strftime("%d-%m-%Y")
            payload['to_date'] = to_date.strftime("%d-%m-%Y")
        elif from_date or to_date:
            raise Exception("Please provide both from_date and to_date")
        if symbol:
            payload['symbol'] = symbol
        return self.get("corporate_share_holdings", payload)

    def shareholding_pattern_xml(self, entry):
        """Download the raw XBRL document for one shareholding filing.

        Args:
            entry: Either an entry from ``shareholding_pattern()`` (a dict
                containing an ``xbrl`` URL) or the URL itself as a string.

        Returns:
            str: Raw XML text of the filing, ready to be handed to a parser
            such as the one in ``jugaad-xbrl``.
        """
        if isinstance(entry, str):
            url = entry
        else:
            url = entry.get("xbrl")
        if not url:
            raise ValueError("Shareholding entry does not contain an 'xbrl' URL")
        host = url.split("://", 1)[-1].split("/", 1)[0]
        r = self.s.get(url, headers={"Host": host}, timeout=30)
        r.raise_for_status()
        return r.text

    def insider_trading(self, segment="equities", from_date=None, to_date=None, symbol=None):
        """Insider trading disclosures under SEBI's PIT regulations, newest first
        (https://www.nseindia.in/companies-listing/corporate-filings-insider-trading)

        Each record describes one filing, not the trades in it. Pass a record to
        ``insider_trades()`` for the trades: who, buy/sell/pledge, how many, value.

        Args:
            segment:   "equities" (default) or "sme"
            from_date: datetime.date - broadcast date filter (requires to_date)
            to_date:   datetime.date - broadcast date filter (requires from_date)
            symbol:    Stock symbol e.g. 'SASKEN' (optional)

        Returns:
            Dict with key data: list of raw NSE records with keys symbol,
            companyName, appId, prevAppId, regulation, typeOfSubmission
            ('Original' or 'Revision'), revisionRemark, broadcastDateTime,
            exchdisstime, xmlFileName (XBRL URL), ixbrl (HTML URL), etc.

        Behaviour observed against live NSE:
        - Filings start on 03-May-2026; earlier ranges return an empty list.
        - The list is not paged. Without dates every filing since then is
          returned (over 4,000 for equities by Dec 2026).
        """
        payload = {"index": segment}

        if from_date and to_date:
            payload["from_date"] = from_date.strftime("%d-%m-%Y")
            payload["to_date"] = to_date.strftime("%d-%m-%Y")
        elif from_date or to_date:
            raise ValueError("Please provide both from_date and to_date")
        if symbol:
            payload["symbol"] = symbol
        return self.get("insider_trading", payload)

    def insider_trading_xml(self, entry):
        """Download the raw XBRL document for one insider trading filing.

        Args:
            entry: Either a record from ``insider_trading()`` (a dict containing
                an ``xmlFileName`` URL) or the URL itself as a string.

        Returns:
            str: Raw XML text of the filing.
        """
        url = entry if isinstance(entry, str) else entry.get("xmlFileName")
        if not url:
            raise ValueError("Insider trading entry does not contain an 'xmlFileName' URL")
        host = url.split("://", 1)[-1].split("/", 1)[0]
        r = self.s.get(url, headers={"Host": host}, timeout=30)
        r.raise_for_status()
        # NSE sends no charset, so r.text would have to guess; the files are UTF-8.
        return r.content.decode("utf-8")

    def insider_trades(self, entry):
        """Fetch the individual trades disclosed in one insider trading filing.

        Args:
            entry: Either a record from ``insider_trading()`` or its
                ``xmlFileName`` URL as a string.

        Returns:
            List of dicts, one per trade, keyed by the filing's own XBRL element
            names, e.g. NameOfThePerson, CategoryOfPerson, TypeOfInstrument,
            SecuritiesAcquiredOrDisposedTransactionType ('Buy', 'Sell',
            'Pledge', ...), SecuritiesAcquiredOrDisposedNumberOfSecurity,
            SecuritiesAcquiredOrDisposedValueOfSecurity, ModeOfAcquisitionOrDisposal.
            Values are strings exactly as filed, or None when blank. Companies
            type these by hand, so expect occasional wrong dates or percentages.
        """
        parser = etree.XMLParser(resolve_entities=False, no_network=True)
        root = etree.fromstring(self.insider_trading_xml(entry).encode("utf-8"), parser)

        # Each trade has its own XBRL context: Disclosure1, Disclosure2, ...
        prefix = "Disclosure"
        trades = {}
        for fact in root.iterchildren(etree.Element):
            context = fact.get("contextRef", "")
            number = context[len(prefix):]
            if not (context.startswith(prefix) and number.isdigit()):
                continue
            value = (fact.text or "").strip() or None
            trades.setdefault(int(number), {})[etree.QName(fact).localname] = value
        return [trades[number] for number in sorted(trades)]
