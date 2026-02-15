"""
Componentes de gráficos para visualización del portfolio.
"""

import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.dates as mdates
from datetime import datetime
from typing import Optional


class PortfolioCharts(ctk.CTkFrame):
    """Widget de gráficos del portfolio."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)

        self._setup_style()
        self._create_widgets()

    def _setup_style(self) -> None:
        """Configura el estilo de matplotlib."""
        plt.style.use('dark_background')
        self.colors = {
            'bg': '#2b2b2b',
            'fg': '#ffffff',
            'positive': '#00d26a',
            'negative': '#ff6b6b',
            'neutral': '#4a9eff',
            'grid': '#3d3d3d'
        }

    def _create_widgets(self) -> None:
        """Crea los widgets de gráficos."""
        # Título
        ctk.CTkLabel(
            self,
            text="Evolución del Portfolio",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=(10, 5))

        # Frame para selección de tipo de gráfico
        selector_frame = ctk.CTkFrame(self, fg_color="transparent")
        selector_frame.pack(fill="x", padx=10)

        self.chart_type = ctk.StringVar(value="value")

        ctk.CTkRadioButton(
            selector_frame, text="Valor Total",
            variable=self.chart_type, value="value",
            command=self._update_chart
        ).pack(side="left", padx=10)

        ctk.CTkRadioButton(
            selector_frame, text="Ganancia/Pérdida USD",
            variable=self.chart_type, value="gain_usd",
            command=self._update_chart
        ).pack(side="left", padx=10)

        ctk.CTkRadioButton(
            selector_frame, text="Rendimiento %",
            variable=self.chart_type, value="gain_percent",
            command=self._update_chart
        ).pack(side="left", padx=10)

        # Frame para el gráfico
        self.chart_frame = ctk.CTkFrame(self)
        self.chart_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Crear figura de matplotlib
        self.figure = Figure(figsize=(8, 4), dpi=100, facecolor=self.colors['bg'])
        self.ax = self.figure.add_subplot(111)
        self._style_axis(self.ax)

        self.canvas = FigureCanvasTkAgg(self.figure, self.chart_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # Datos del historial
        self.history_data: list[dict] = []

    def _style_axis(self, ax) -> None:
        """Aplica estilo al eje."""
        ax.set_facecolor(self.colors['bg'])
        ax.tick_params(colors=self.colors['fg'])
        ax.spines['bottom'].set_color(self.colors['grid'])
        ax.spines['top'].set_color(self.colors['grid'])
        ax.spines['left'].set_color(self.colors['grid'])
        ax.spines['right'].set_color(self.colors['grid'])
        ax.grid(True, alpha=0.3, color=self.colors['grid'])

    def update_data(self, history_data: list[dict]) -> None:
        """
        Actualiza los datos del gráfico.

        Args:
            history_data: Lista de diccionarios con historial del portfolio.
        """
        self.history_data = history_data
        self._update_chart()

    def _update_chart(self) -> None:
        """Actualiza el gráfico según el tipo seleccionado."""
        self.ax.clear()
        self._style_axis(self.ax)

        if not self.history_data:
            self.ax.text(
                0.5, 0.5, "Sin datos históricos\nLos gráficos se generarán\ncon el uso de la aplicación",
                ha='center', va='center',
                fontsize=12, color=self.colors['fg'],
                transform=self.ax.transAxes
            )
            self.canvas.draw()
            return

        dates = [datetime.strptime(d['date'], '%Y-%m-%d') for d in self.history_data]
        chart_type = self.chart_type.get()

        if chart_type == "value":
            values = [d['total_value'] for d in self.history_data]
            self._plot_line(dates, values, "Valor Total del Portfolio", "$", self.colors['neutral'])

        elif chart_type == "gain_usd":
            values = [d['gain_loss_usd'] for d in self.history_data]
            self._plot_gain_loss(dates, values, "Ganancia/Pérdida (USD)", "$")

        elif chart_type == "gain_percent":
            values = [d['gain_loss_percent'] for d in self.history_data]
            self._plot_gain_loss(dates, values, "Rendimiento (%)", "%")

        # Formato de fechas
        self.ax.xaxis.set_major_formatter(mdates.DateFormatter('%d/%m'))
        self.ax.xaxis.set_major_locator(mdates.AutoDateLocator())
        self.figure.autofmt_xdate()

        self.canvas.draw()

    def _plot_line(self, dates: list, values: list, title: str,
                   suffix: str, color: str) -> None:
        """Dibuja un gráfico de línea simple."""
        self.ax.plot(dates, values, color=color, linewidth=2, marker='o', markersize=4)
        self.ax.fill_between(dates, values, alpha=0.3, color=color)
        self.ax.set_title(title, color=self.colors['fg'], fontsize=12, fontweight='bold')
        self.ax.set_ylabel(f"Valor ({suffix})", color=self.colors['fg'])

    def _plot_gain_loss(self, dates: list, values: list, title: str, suffix: str) -> None:
        """Dibuja un gráfico de ganancia/pérdida con colores."""
        colors = [self.colors['positive'] if v >= 0 else self.colors['negative'] for v in values]

        # Línea
        self.ax.plot(dates, values, color=self.colors['neutral'], linewidth=2)

        # Puntos coloreados
        for i, (d, v, c) in enumerate(zip(dates, values, colors)):
            self.ax.scatter([d], [v], color=c, s=50, zorder=5)

        # Línea de referencia en 0
        self.ax.axhline(y=0, color=self.colors['fg'], linestyle='--', alpha=0.5)

        # Rellenar áreas
        self.ax.fill_between(
            dates, values, 0,
            where=[v >= 0 for v in values],
            color=self.colors['positive'], alpha=0.3
        )
        self.ax.fill_between(
            dates, values, 0,
            where=[v < 0 for v in values],
            color=self.colors['negative'], alpha=0.3
        )

        self.ax.set_title(title, color=self.colors['fg'], fontsize=12, fontweight='bold')
        self.ax.set_ylabel(f"Valor ({suffix})", color=self.colors['fg'])


class DistributionChart(ctk.CTkFrame):
    """Widget de gráfico de distribución del portfolio."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)

        self.colors = {
            'bg': '#2b2b2b',
            'fg': '#ffffff',
        }

        # Paleta de colores para el pie chart
        self.pie_colors = [
            '#4a9eff', '#00d26a', '#ff6b6b', '#ffd93d',
            '#6c5ce7', '#a29bfe', '#fd79a8', '#00cec9',
            '#fab1a0', '#74b9ff'
        ]

        self._create_widgets()

    def _create_widgets(self) -> None:
        """Crea los widgets del gráfico."""
        ctk.CTkLabel(
            self,
            text="Distribución por Activo",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=(5, 0))

        # Crear figura
        self.figure = Figure(figsize=(4, 3), dpi=100, facecolor=self.colors['bg'])
        self.ax = self.figure.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(self.figure, self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=5, pady=5)

    def update_data(self, investments: list) -> None:
        """
        Actualiza el gráfico con los datos de inversiones.

        Args:
            investments: Lista de objetos Investment con current_value calculado.
        """
        self.ax.clear()

        if not investments:
            self.ax.text(
                0.5, 0.5, "Sin inversiones",
                ha='center', va='center',
                fontsize=10, color=self.colors['fg']
            )
            self.ax.set_facecolor(self.colors['bg'])
            self.canvas.draw()
            return

        # Agrupar por ticker
        ticker_values: dict[str, float] = {}
        for inv in investments:
            value = inv.current_value or inv.amount_invested
            ticker_values[inv.ticker] = ticker_values.get(inv.ticker, 0) + value

        labels = list(ticker_values.keys())
        sizes = list(ticker_values.values())

        # Pie chart
        self.ax.set_facecolor(self.colors['bg'])
        wedges, texts, autotexts = self.ax.pie(
            sizes, labels=labels, autopct='%1.1f%%',
            colors=self.pie_colors[:len(labels)],
            textprops={'color': self.colors['fg'], 'fontsize': 9}
        )

        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontsize(8)

        self.canvas.draw()
