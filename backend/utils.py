# backend/utils.py

CRYPTO_SYMBOL_MAP = {
    "BTC": "BTC-USD", "ETH": "ETH-USD", "DOGE": "DOGE-USD", "XRP": "XRP-USD",
    "SOL": "SOL-USD", "ADA": "ADA-USD", "LTC": "LTC-USD", "BCH": "BCH-USD",
    "DOT": "DOT-USD", "AVAX": "AVAX-USD", "MATIC": "MATIC-USD", "SHIB": "SHIB-USD",
    "TRX": "TRX-USD", "LINK": "LINK-USD", "UNI": "UNI-USD", "ATOM": "ATOM-USD",
    "XLM": "XLM-USD", "ETC": "ETC-USD", "FIL": "FIL-USD", "APT": "APT-USD",
}

def to_yfinance_symbol(symbol: str) -> str:
    """Maps a clean display symbol (e.g. 'BTC') to yfinance's actual ticker (e.g. 'BTC-USD')."""
    return CRYPTO_SYMBOL_MAP.get(symbol, symbol)

def is_known_crypto(symbol: str) -> bool:
    return symbol in CRYPTO_SYMBOL_MAP