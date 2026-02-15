"""
Gestor de base de datos SQLite para la aplicación de inversiones.
Maneja todas las operaciones CRUD sobre las inversiones.
"""

import sqlite3
from datetime import date, datetime
from pathlib import Path
from typing import Optional

from .models import Investment


class DatabaseManager:
    """Gestiona la conexión y operaciones con la base de datos SQLite."""

    def __init__(self, db_path: str = "investments.db"):
        """
        Inicializa el gestor de base de datos.

        Args:
            db_path: Ruta al archivo de base de datos SQLite.
        """
        self.db_path = Path(db_path)
        self._init_database()

    def _get_connection(self) -> sqlite3.Connection:
        """Obtiene una conexión a la base de datos."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_database(self) -> None:
        """Inicializa la base de datos creando las tablas necesarias."""
        with self._get_connection() as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS investments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ticker TEXT NOT NULL,
                    purchase_date TEXT NOT NULL,
                    amount_invested REAL NOT NULL,
                    purchase_price REAL NOT NULL,
                    shares REAL NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Tabla para historial de valores del portfolio (para gráficos)
            conn.execute('''
                CREATE TABLE IF NOT EXISTS portfolio_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL UNIQUE,
                    total_value REAL NOT NULL,
                    total_invested REAL NOT NULL,
                    gain_loss_usd REAL NOT NULL,
                    gain_loss_percent REAL NOT NULL
                )
            ''')
            conn.commit()

    def add_investment(self, investment: Investment) -> int:
        """
        Agrega una nueva inversión a la base de datos.

        Args:
            investment: Objeto Investment a guardar.

        Returns:
            ID de la inversión creada.
        """
        with self._get_connection() as conn:
            cursor = conn.execute('''
                INSERT INTO investments (ticker, purchase_date, amount_invested, purchase_price, shares)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                investment.ticker.upper(),
                investment.purchase_date.isoformat() if isinstance(investment.purchase_date, date) else investment.purchase_date,
                investment.amount_invested,
                investment.purchase_price,
                investment.shares
            ))
            conn.commit()
            return cursor.lastrowid

    def get_all_investments(self) -> list[Investment]:
        """
        Obtiene todas las inversiones de la base de datos.

        Returns:
            Lista de objetos Investment.
        """
        with self._get_connection() as conn:
            rows = conn.execute('SELECT * FROM investments ORDER BY purchase_date DESC').fetchall()

        investments = []
        for row in rows:
            inv = Investment(
                id=row['id'],
                ticker=row['ticker'],
                purchase_date=datetime.fromisoformat(row['purchase_date']).date(),
                amount_invested=row['amount_invested'],
                purchase_price=row['purchase_price'],
                shares=row['shares']
            )
            investments.append(inv)

        return investments

    def get_investment_by_id(self, investment_id: int) -> Optional[Investment]:
        """
        Obtiene una inversión por su ID.

        Args:
            investment_id: ID de la inversión.

        Returns:
            Objeto Investment o None si no existe.
        """
        with self._get_connection() as conn:
            row = conn.execute(
                'SELECT * FROM investments WHERE id = ?',
                (investment_id,)
            ).fetchone()

        if row:
            return Investment(
                id=row['id'],
                ticker=row['ticker'],
                purchase_date=datetime.fromisoformat(row['purchase_date']).date(),
                amount_invested=row['amount_invested'],
                purchase_price=row['purchase_price'],
                shares=row['shares']
            )
        return None

    def delete_investment(self, investment_id: int) -> bool:
        """
        Elimina una inversión de la base de datos.

        Args:
            investment_id: ID de la inversión a eliminar.

        Returns:
            True si se eliminó correctamente, False en caso contrario.
        """
        with self._get_connection() as conn:
            cursor = conn.execute(
                'DELETE FROM investments WHERE id = ?',
                (investment_id,)
            )
            conn.commit()
            return cursor.rowcount > 0

    def update_investment(self, investment: Investment) -> bool:
        """
        Actualiza una inversión existente.

        Args:
            investment: Objeto Investment con los datos actualizados.

        Returns:
            True si se actualizó correctamente.
        """
        with self._get_connection() as conn:
            cursor = conn.execute('''
                UPDATE investments
                SET ticker = ?, purchase_date = ?, amount_invested = ?,
                    purchase_price = ?, shares = ?
                WHERE id = ?
            ''', (
                investment.ticker.upper(),
                investment.purchase_date.isoformat() if isinstance(investment.purchase_date, date) else investment.purchase_date,
                investment.amount_invested,
                investment.purchase_price,
                investment.shares,
                investment.id
            ))
            conn.commit()
            return cursor.rowcount > 0

    def get_unique_tickers(self) -> list[str]:
        """
        Obtiene la lista de tickers únicos en el portfolio.

        Returns:
            Lista de tickers únicos.
        """
        with self._get_connection() as conn:
            rows = conn.execute('SELECT DISTINCT ticker FROM investments').fetchall()
        return [row['ticker'] for row in rows]

    def save_portfolio_snapshot(self, total_value: float, total_invested: float,
                                gain_loss_usd: float, gain_loss_percent: float) -> None:
        """
        Guarda un snapshot del estado actual del portfolio para historial.

        Args:
            total_value: Valor total actual del portfolio.
            total_invested: Total invertido.
            gain_loss_usd: Ganancia/pérdida en USD.
            gain_loss_percent: Ganancia/pérdida en porcentaje.
        """
        today = date.today().isoformat()
        with self._get_connection() as conn:
            conn.execute('''
                INSERT OR REPLACE INTO portfolio_history
                (date, total_value, total_invested, gain_loss_usd, gain_loss_percent)
                VALUES (?, ?, ?, ?, ?)
            ''', (today, total_value, total_invested, gain_loss_usd, gain_loss_percent))
            conn.commit()

    def get_portfolio_history(self, days: int = 30) -> list[dict]:
        """
        Obtiene el historial del portfolio.

        Args:
            days: Número de días de historial a obtener.

        Returns:
            Lista de diccionarios con el historial.
        """
        with self._get_connection() as conn:
            rows = conn.execute('''
                SELECT * FROM portfolio_history
                ORDER BY date DESC
                LIMIT ?
            ''', (days,)).fetchall()

        return [dict(row) for row in reversed(rows)]
