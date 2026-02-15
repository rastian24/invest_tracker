"""
API para obtener datos de mercado usando yfinance.
Proporciona precios actuales e históricos de activos.
"""

from datetime import datetime, timedelta
from typing import Optional
import yfinance as yf
import pandas as pd


class MarketDataAPI:
    """Cliente para obtener datos de mercado de Yahoo Finance."""

    def __init__(self):
        """Inicializa el cliente de datos de mercado."""
        self._price_cache: dict[str, tuple[float, datetime]] = {}
        self._cache_duration = timedelta(minutes=5)

    def get_current_price(self, ticker: str, use_cache: bool = True) -> Optional[float]:
        """
        Obtiene el precio actual de un ticker.

        Args:
            ticker: Símbolo del activo (ej: 'AAPL', 'SPY').
            use_cache: Si usar caché para evitar llamadas repetidas.

        Returns:
            Precio actual o None si hay error.
        """
        ticker = ticker.upper()

        # Verificar caché
        if use_cache and ticker in self._price_cache:
            price, cached_time = self._price_cache[ticker]
            if datetime.now() - cached_time < self._cache_duration:
                return price

        try:
            stock = yf.Ticker(ticker)
            # Intentar obtener el precio de diferentes formas
            info = stock.info

            # Prioridad: regularMarketPrice > currentPrice > previousClose
            price = info.get('regularMarketPrice') or info.get('currentPrice') or info.get('previousClose')

            if price is None:
                # Intentar con historial reciente
                hist = stock.history(period="1d")
                if not hist.empty:
                    price = hist['Close'].iloc[-1]

            if price is not None:
                self._price_cache[ticker] = (float(price), datetime.now())
                return float(price)

        except Exception as e:
            print(f"Error obteniendo precio de {ticker}: {e}")

        return None

    def get_multiple_prices(self, tickers: list[str]) -> dict[str, Optional[float]]:
        """
        Obtiene precios actuales de múltiples tickers.

        Args:
            tickers: Lista de símbolos de activos.

        Returns:
            Diccionario con ticker: precio.
        """
        prices = {}
        for ticker in tickers:
            prices[ticker.upper()] = self.get_current_price(ticker)
        return prices

    def get_historical_data(self, ticker: str, period: str = "1mo") -> Optional[pd.DataFrame]:
        """
        Obtiene datos históricos de un ticker.

        Args:
            ticker: Símbolo del activo.
            period: Período de datos ('1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', 'max').

        Returns:
            DataFrame con datos históricos o None si hay error.
        """
        try:
            stock = yf.Ticker(ticker.upper())
            hist = stock.history(period=period)
            return hist if not hist.empty else None
        except Exception as e:
            print(f"Error obteniendo historial de {ticker}: {e}")
            return None

    def validate_ticker(self, ticker: str) -> bool:
        """
        Valida si un ticker existe y es válido.

        Args:
            ticker: Símbolo del activo a validar.

        Returns:
            True si el ticker es válido.
        """
        try:
            stock = yf.Ticker(ticker.upper())
            info = stock.info
            # Verificar que tiene información básica
            return info.get('regularMarketPrice') is not None or info.get('previousClose') is not None
        except Exception:
            return False

    def get_ticker_info(self, ticker: str) -> Optional[dict]:
        """
        Obtiene información detallada de un ticker.

        Args:
            ticker: Símbolo del activo.

        Returns:
            Diccionario con información del activo.
        """
        try:
            stock = yf.Ticker(ticker.upper())
            info = stock.info
            return {
                'name': info.get('shortName', info.get('longName', ticker)),
                'sector': info.get('sector', 'N/A'),
                'currency': info.get('currency', 'USD'),
                'exchange': info.get('exchange', 'N/A'),
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': info.get('trailingPE', 0),
                'dividend_yield': info.get('dividendYield', 0),
            }
        except Exception as e:
            print(f"Error obteniendo info de {ticker}: {e}")
            return None

    def clear_cache(self) -> None:
        """Limpia la caché de precios."""
        self._price_cache.clear()
