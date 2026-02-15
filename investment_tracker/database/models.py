"""
Modelos de datos para la aplicación de seguimiento de inversiones.
Define las estructuras de datos utilizadas en toda la aplicación.
"""

from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class Investment:
    """Representa una inversión individual en un activo."""

    id: Optional[int]
    ticker: str
    purchase_date: date
    amount_invested: float  # Monto en USD
    purchase_price: float   # Precio por unidad al momento de la compra
    shares: float           # Número de acciones/unidades

    # Campos calculados (no se almacenan en DB)
    current_price: Optional[float] = None
    current_value: Optional[float] = None
    gain_loss_usd: Optional[float] = None
    gain_loss_percent: Optional[float] = None

    def calculate_metrics(self, current_price: float) -> None:
        """Calcula las métricas de rendimiento basadas en el precio actual."""
        self.current_price = current_price
        self.current_value = self.shares * current_price
        self.gain_loss_usd = self.current_value - self.amount_invested
        if self.amount_invested > 0:
            self.gain_loss_percent = (self.gain_loss_usd / self.amount_invested) * 100
        else:
            self.gain_loss_percent = 0.0

    def to_dict(self) -> dict:
        """Convierte la inversión a diccionario."""
        return {
            'id': self.id,
            'ticker': self.ticker,
            'purchase_date': self.purchase_date.isoformat() if isinstance(self.purchase_date, date) else self.purchase_date,
            'amount_invested': self.amount_invested,
            'purchase_price': self.purchase_price,
            'shares': self.shares,
            'current_price': self.current_price,
            'current_value': self.current_value,
            'gain_loss_usd': self.gain_loss_usd,
            'gain_loss_percent': self.gain_loss_percent
        }


@dataclass
class PortfolioSummary:
    """Resumen del portfolio completo."""

    total_invested: float
    current_value: float
    total_gain_loss_usd: float
    total_gain_loss_percent: float
    num_investments: int

    @classmethod
    def from_investments(cls, investments: list[Investment]) -> 'PortfolioSummary':
        """Crea un resumen a partir de una lista de inversiones."""
        if not investments:
            return cls(0, 0, 0, 0, 0)

        total_invested = sum(inv.amount_invested for inv in investments)
        current_value = sum(inv.current_value or inv.amount_invested for inv in investments)
        total_gain_loss_usd = current_value - total_invested
        total_gain_loss_percent = (total_gain_loss_usd / total_invested * 100) if total_invested > 0 else 0

        return cls(
            total_invested=total_invested,
            current_value=current_value,
            total_gain_loss_usd=total_gain_loss_usd,
            total_gain_loss_percent=total_gain_loss_percent,
            num_investments=len(investments)
        )
