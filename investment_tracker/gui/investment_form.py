"""
Formulario para agregar y editar inversiones.
"""

import customtkinter as ctk
from datetime import date, datetime
from tkinter import messagebox
from typing import Callable, Optional

from database.models import Investment
from api.market_data import MarketDataAPI


class InvestmentForm(ctk.CTkToplevel):
    """Ventana de formulario para agregar/editar inversiones."""

    def __init__(self, parent, market_api: MarketDataAPI,
                 on_save: Callable[[Investment], None],
                 investment: Optional[Investment] = None):
        """
        Inicializa el formulario.

        Args:
            parent: Ventana padre.
            market_api: Cliente de API de mercado.
            on_save: Callback al guardar la inversión.
            investment: Inversión a editar (None para nueva).
        """
        super().__init__(parent)

        self.market_api = market_api
        self.on_save = on_save
        self.investment = investment
        self.is_edit = investment is not None

        self._setup_window()
        self._create_widgets()

        if self.is_edit:
            self._populate_form()

    def _setup_window(self) -> None:
        """Configura la ventana."""
        title = "Editar Inversión" if self.is_edit else "Nueva Inversión"
        self.title(title)
        self.geometry("450x400")
        self.resizable(False, False)

        # Centrar en pantalla
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 450) // 2
        y = (self.winfo_screenheight() - 400) // 2
        self.geometry(f"+{x}+{y}")

        # Modal
        self.transient(self.master)
        self.grab_set()

    def _create_widgets(self) -> None:
        """Crea los widgets del formulario."""
        # Frame principal
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Título
        title = "Editar Inversión" if self.is_edit else "Agregar Nueva Inversión"
        ctk.CTkLabel(
            main_frame,
            text=title,
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(0, 20))

        # Ticker
        ticker_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        ticker_frame.pack(fill="x", pady=5)

        ctk.CTkLabel(ticker_frame, text="Ticker:", width=120, anchor="w").pack(side="left")
        self.ticker_entry = ctk.CTkEntry(ticker_frame, width=200, placeholder_text="Ej: AAPL, SPY")
        self.ticker_entry.pack(side="left", padx=(10, 0))

        self.validate_btn = ctk.CTkButton(
            ticker_frame, text="Validar", width=60,
            command=self._validate_ticker
        )
        self.validate_btn.pack(side="left", padx=(10, 0))

        # Indicador de validación
        self.ticker_status = ctk.CTkLabel(main_frame, text="", text_color="gray")
        self.ticker_status.pack(anchor="w", padx=130)

        # Fecha de compra
        date_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        date_frame.pack(fill="x", pady=5)

        ctk.CTkLabel(date_frame, text="Fecha de compra:", width=120, anchor="w").pack(side="left")
        self.date_entry = ctk.CTkEntry(date_frame, width=200, placeholder_text="YYYY-MM-DD")
        self.date_entry.pack(side="left", padx=(10, 0))

        # Botón para fecha actual
        ctk.CTkButton(
            date_frame, text="Hoy", width=60,
            command=lambda: self._set_today_date()
        ).pack(side="left", padx=(10, 0))

        # Monto invertido
        amount_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        amount_frame.pack(fill="x", pady=5)

        ctk.CTkLabel(amount_frame, text="Monto (USD):", width=120, anchor="w").pack(side="left")
        self.amount_entry = ctk.CTkEntry(amount_frame, width=200, placeholder_text="1000.00")
        self.amount_entry.pack(side="left", padx=(10, 0))

        # Precio de compra
        price_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        price_frame.pack(fill="x", pady=5)

        ctk.CTkLabel(price_frame, text="Precio unitario:", width=120, anchor="w").pack(side="left")
        self.price_entry = ctk.CTkEntry(price_frame, width=200, placeholder_text="150.50")
        self.price_entry.pack(side="left", padx=(10, 0))

        # Botón para obtener precio actual
        self.get_price_btn = ctk.CTkButton(
            price_frame, text="Actual", width=60,
            command=self._get_current_price
        )
        self.get_price_btn.pack(side="left", padx=(10, 0))

        # Número de acciones
        shares_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        shares_frame.pack(fill="x", pady=5)

        ctk.CTkLabel(shares_frame, text="Acciones:", width=120, anchor="w").pack(side="left")
        self.shares_entry = ctk.CTkEntry(shares_frame, width=200, placeholder_text="10")
        self.shares_entry.pack(side="left", padx=(10, 0))

        # Botón para calcular
        ctk.CTkButton(
            shares_frame, text="Calcular", width=60,
            command=self._calculate_shares
        ).pack(side="left", padx=(10, 0))

        # Nota explicativa
        ctk.CTkLabel(
            main_frame,
            text="Ingresa monto y precio para calcular acciones automáticamente",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        ).pack(pady=(10, 0))

        # Botones de acción
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(30, 0))

        ctk.CTkButton(
            btn_frame, text="Cancelar", width=120,
            fg_color="gray", hover_color="darkgray",
            command=self.destroy
        ).pack(side="left", expand=True)

        save_text = "Actualizar" if self.is_edit else "Guardar"
        ctk.CTkButton(
            btn_frame, text=save_text, width=120,
            command=self._save_investment
        ).pack(side="right", expand=True)

    def _set_today_date(self) -> None:
        """Establece la fecha actual en el campo de fecha."""
        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, date.today().isoformat())

    def _validate_ticker(self) -> None:
        """Valida el ticker ingresado."""
        ticker = self.ticker_entry.get().strip().upper()
        if not ticker:
            self.ticker_status.configure(text="Ingresa un ticker", text_color="orange")
            return

        self.ticker_status.configure(text="Validando...", text_color="gray")
        self.update()

        if self.market_api.validate_ticker(ticker):
            info = self.market_api.get_ticker_info(ticker)
            name = info.get('name', ticker) if info else ticker
            self.ticker_status.configure(text=f"Válido: {name}", text_color="green")
        else:
            self.ticker_status.configure(text="Ticker no encontrado", text_color="red")

    def _get_current_price(self) -> None:
        """Obtiene el precio actual del ticker."""
        ticker = self.ticker_entry.get().strip()
        if not ticker:
            messagebox.showwarning("Advertencia", "Ingresa un ticker primero")
            return

        price = self.market_api.get_current_price(ticker)
        if price:
            self.price_entry.delete(0, "end")
            self.price_entry.insert(0, f"{price:.2f}")
        else:
            messagebox.showerror("Error", f"No se pudo obtener el precio de {ticker}")

    def _calculate_shares(self) -> None:
        """Calcula el número de acciones basado en monto y precio."""
        try:
            amount = float(self.amount_entry.get())
            price = float(self.price_entry.get())

            if price > 0:
                shares = amount / price
                self.shares_entry.delete(0, "end")
                self.shares_entry.insert(0, f"{shares:.6f}")
        except ValueError:
            messagebox.showwarning("Advertencia", "Ingresa monto y precio válidos")

    def _populate_form(self) -> None:
        """Rellena el formulario con datos de la inversión a editar."""
        if not self.investment:
            return

        self.ticker_entry.insert(0, self.investment.ticker)
        self.date_entry.insert(0, self.investment.purchase_date.isoformat())
        self.amount_entry.insert(0, f"{self.investment.amount_invested:.2f}")
        self.price_entry.insert(0, f"{self.investment.purchase_price:.2f}")
        self.shares_entry.insert(0, f"{self.investment.shares:.6f}")

    def _validate_form(self) -> tuple[bool, str]:
        """
        Valida los datos del formulario.

        Returns:
            Tupla (es_válido, mensaje_error).
        """
        ticker = self.ticker_entry.get().strip()
        if not ticker:
            return False, "El ticker es requerido"

        date_str = self.date_entry.get().strip()
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            return False, "Fecha inválida. Usa formato YYYY-MM-DD"

        try:
            amount = float(self.amount_entry.get())
            if amount <= 0:
                return False, "El monto debe ser mayor a 0"
        except ValueError:
            return False, "Monto inválido"

        try:
            price = float(self.price_entry.get())
            if price <= 0:
                return False, "El precio debe ser mayor a 0"
        except ValueError:
            return False, "Precio inválido"

        try:
            shares = float(self.shares_entry.get())
            if shares <= 0:
                return False, "El número de acciones debe ser mayor a 0"
        except ValueError:
            return False, "Número de acciones inválido"

        return True, ""

    def _save_investment(self) -> None:
        """Guarda la inversión."""
        is_valid, error_msg = self._validate_form()
        if not is_valid:
            messagebox.showerror("Error de validación", error_msg)
            return

        investment = Investment(
            id=self.investment.id if self.is_edit else None,
            ticker=self.ticker_entry.get().strip().upper(),
            purchase_date=datetime.strptime(self.date_entry.get().strip(), "%Y-%m-%d").date(),
            amount_invested=float(self.amount_entry.get()),
            purchase_price=float(self.price_entry.get()),
            shares=float(self.shares_entry.get())
        )

        self.on_save(investment)
        self.destroy()
