"""
Ventana principal de la aplicación de seguimiento de inversiones.
"""

import csv
import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
from datetime import date
from typing import Optional

from database.db_manager import DatabaseManager
from database.models import Investment, PortfolioSummary
from api.market_data import MarketDataAPI
from .investment_form import InvestmentForm
from .charts import PortfolioCharts, DistributionChart


class MainWindow(ctk.CTk):
    """Ventana principal de la aplicación."""

    def __init__(self):
        super().__init__()

        # Configuración inicial
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self._setup_window()

        # Inicializar componentes
        self.db = DatabaseManager()
        self.market_api = MarketDataAPI()
        self.investments: list[Investment] = []

        # Crear interfaz
        self._create_menu()
        self._create_widgets()

        # Cargar datos
        self.after(100, self._load_data)

    def _setup_window(self) -> None:
        """Configura la ventana principal."""
        self.title("Investment Tracker - Seguimiento de Inversiones")
        self.geometry("1200x800")
        self.minsize(1000, 700)

        # Centrar ventana
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 1200) // 2
        y = (self.winfo_screenheight() - 800) // 2
        self.geometry(f"+{x}+{y}")

    def _create_menu(self) -> None:
        """Crea la barra de menú."""
        # Frame para botones de acción (simula menú)
        menu_frame = ctk.CTkFrame(self, height=50)
        menu_frame.pack(fill="x", padx=10, pady=10)
        menu_frame.pack_propagate(False)

        # Logo/Título
        ctk.CTkLabel(
            menu_frame,
            text="Investment Tracker",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(side="left", padx=20)

        # Botones de acción
        btn_frame = ctk.CTkFrame(menu_frame, fg_color="transparent")
        btn_frame.pack(side="right", padx=20)

        ctk.CTkButton(
            btn_frame, text="+ Nueva Inversión", width=140,
            command=self._show_add_form
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            btn_frame, text="Actualizar Precios", width=140,
            fg_color="#28a745", hover_color="#218838",
            command=self._refresh_prices
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            btn_frame, text="Exportar CSV", width=120,
            fg_color="#6c757d", hover_color="#5a6268",
            command=self._export_csv
        ).pack(side="left", padx=5)

    def _create_widgets(self) -> None:
        """Crea los widgets principales."""
        # Frame principal con dos columnas
        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Columna izquierda (tabla y resumen)
        left_frame = ctk.CTkFrame(main_frame)
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 5))

        self._create_summary_panel(left_frame)
        self._create_table(left_frame)
        self._create_action_buttons(left_frame)

        # Columna derecha (gráficos)
        right_frame = ctk.CTkFrame(main_frame, width=400)
        right_frame.pack(side="right", fill="both", padx=(5, 0))
        right_frame.pack_propagate(False)

        self._create_charts(right_frame)

    def _create_summary_panel(self, parent) -> None:
        """Crea el panel de resumen del portfolio."""
        summary_frame = ctk.CTkFrame(parent)
        summary_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(
            summary_frame,
            text="Resumen del Portfolio",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=(10, 15))

        # Grid de métricas
        metrics_frame = ctk.CTkFrame(summary_frame, fg_color="transparent")
        metrics_frame.pack(fill="x", padx=20, pady=(0, 10))

        # Inversión total
        self._create_metric_card(metrics_frame, "Total Invertido", "$0.00", "total_invested", 0)
        # Valor actual
        self._create_metric_card(metrics_frame, "Valor Actual", "$0.00", "current_value", 1)
        # Ganancia/Pérdida USD
        self._create_metric_card(metrics_frame, "Ganancia/Pérdida", "$0.00", "gain_loss_usd", 2)
        # Ganancia/Pérdida %
        self._create_metric_card(metrics_frame, "Rendimiento", "0.00%", "gain_loss_percent", 3)
        # Número de inversiones
        self._create_metric_card(metrics_frame, "Inversiones", "0", "num_investments", 4)

    def _create_metric_card(self, parent, label: str, value: str,
                            attr_name: str, column: int) -> None:
        """Crea una tarjeta de métrica."""
        card = ctk.CTkFrame(parent)
        card.grid(row=0, column=column, padx=5, pady=5, sticky="nsew")
        parent.grid_columnconfigure(column, weight=1)

        ctk.CTkLabel(
            card, text=label,
            font=ctk.CTkFont(size=11),
            text_color="gray"
        ).pack(pady=(10, 2))

        value_label = ctk.CTkLabel(
            card, text=value,
            font=ctk.CTkFont(size=18, weight="bold")
        )
        value_label.pack(pady=(0, 10))

        # Guardar referencia para actualizar
        setattr(self, f"metric_{attr_name}", value_label)

    def _create_table(self, parent) -> None:
        """Crea la tabla de inversiones."""
        table_frame = ctk.CTkFrame(parent)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        ctk.CTkLabel(
            table_frame,
            text="Inversiones",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=10, pady=(10, 5))

        # Frame para la tabla con scroll
        tree_frame = ctk.CTkFrame(table_frame, fg_color="transparent")
        tree_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Configurar estilo de la tabla
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background="#2b2b2b",
            foreground="white",
            fieldbackground="#2b2b2b",
            rowheight=30
        )
        style.configure(
            "Treeview.Heading",
            background="#1f538d",
            foreground="white",
            font=('Helvetica', 10, 'bold')
        )
        style.map("Treeview", background=[("selected", "#1f538d")])

        # Columnas
        columns = ("ticker", "date", "invested", "price", "current", "gain_usd", "gain_pct")

        self.table = ttk.Treeview(
            tree_frame, columns=columns, show="headings",
            selectmode="browse"
        )

        # Configurar columnas
        headers = {
            "ticker": ("Ticker", 80),
            "date": ("Fecha", 100),
            "invested": ("Invertido", 100),
            "price": ("Precio Compra", 100),
            "current": ("Precio Actual", 100),
            "gain_usd": ("G/P (USD)", 100),
            "gain_pct": ("G/P (%)", 80)
        }

        for col, (header, width) in headers.items():
            self.table.heading(col, text=header)
            self.table.column(col, width=width, anchor="center")

        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)

        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Evento de doble clic para editar
        self.table.bind("<Double-1>", self._on_table_double_click)

    def _create_action_buttons(self, parent) -> None:
        """Crea los botones de acción para la tabla."""
        btn_frame = ctk.CTkFrame(parent, fg_color="transparent")
        btn_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkButton(
            btn_frame, text="Eliminar Seleccionada", width=160,
            fg_color="#dc3545", hover_color="#c82333",
            command=self._delete_selected
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            btn_frame, text="Editar Seleccionada", width=160,
            fg_color="#ffc107", hover_color="#e0a800",
            text_color="black",
            command=self._edit_selected
        ).pack(side="left", padx=5)

        # Indicador de última actualización
        self.last_update_label = ctk.CTkLabel(
            btn_frame,
            text="Última actualización: -",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        self.last_update_label.pack(side="right", padx=10)

    def _create_charts(self, parent) -> None:
        """Crea los gráficos."""
        # Gráfico de evolución
        self.portfolio_chart = PortfolioCharts(parent)
        self.portfolio_chart.pack(fill="both", expand=True, padx=5, pady=5)

        # Gráfico de distribución
        self.distribution_chart = DistributionChart(parent, height=200)
        self.distribution_chart.pack(fill="x", padx=5, pady=5)

    def _load_data(self) -> None:
        """Carga los datos iniciales."""
        self._show_loading("Cargando inversiones...")
        self.investments = self.db.get_all_investments()
        self._refresh_prices()

    def _show_loading(self, message: str) -> None:
        """Muestra mensaje de carga en el título."""
        self.title(f"Investment Tracker - {message}")

    def _refresh_prices(self) -> None:
        """Actualiza los precios de todas las inversiones."""
        self._show_loading("Actualizando precios...")
        self.update()

        # Limpiar caché para obtener precios frescos
        self.market_api.clear_cache()

        # Obtener tickers únicos
        tickers = list(set(inv.ticker for inv in self.investments))

        if tickers:
            prices = self.market_api.get_multiple_prices(tickers)

            # Actualizar cada inversión
            for inv in self.investments:
                price = prices.get(inv.ticker)
                if price:
                    inv.calculate_metrics(price)

        # Actualizar interfaz
        self._update_table()
        self._update_summary()
        self._update_charts()
        self._save_portfolio_snapshot()

        # Actualizar título y timestamp
        self.title("Investment Tracker - Seguimiento de Inversiones")
        from datetime import datetime
        self.last_update_label.configure(
            text=f"Última actualización: {datetime.now().strftime('%H:%M:%S')}"
        )

    def _update_table(self) -> None:
        """Actualiza la tabla con los datos actuales."""
        # Limpiar tabla
        for item in self.table.get_children():
            self.table.delete(item)

        # Insertar datos
        for inv in self.investments:
            gain_usd = inv.gain_loss_usd or 0
            gain_pct = inv.gain_loss_percent or 0
            current_price = inv.current_price or inv.purchase_price

            # Determinar color según ganancia/pérdida
            tag = "positive" if gain_usd >= 0 else "negative"

            values = (
                inv.ticker,
                inv.purchase_date.strftime("%Y-%m-%d"),
                f"${inv.amount_invested:,.2f}",
                f"${inv.purchase_price:.2f}",
                f"${current_price:.2f}",
                f"${gain_usd:+,.2f}",
                f"{gain_pct:+.2f}%"
            )

            self.table.insert("", "end", values=values, tags=(tag, str(inv.id)))

        # Configurar colores de tags
        self.table.tag_configure("positive", foreground="#00d26a")
        self.table.tag_configure("negative", foreground="#ff6b6b")

    def _update_summary(self) -> None:
        """Actualiza el panel de resumen."""
        summary = PortfolioSummary.from_investments(self.investments)

        self.metric_total_invested.configure(text=f"${summary.total_invested:,.2f}")
        self.metric_current_value.configure(text=f"${summary.current_value:,.2f}")

        # Color según ganancia/pérdida
        gain_color = "#00d26a" if summary.total_gain_loss_usd >= 0 else "#ff6b6b"

        self.metric_gain_loss_usd.configure(
            text=f"${summary.total_gain_loss_usd:+,.2f}",
            text_color=gain_color
        )
        self.metric_gain_loss_percent.configure(
            text=f"{summary.total_gain_loss_percent:+.2f}%",
            text_color=gain_color
        )
        self.metric_num_investments.configure(text=str(summary.num_investments))

    def _update_charts(self) -> None:
        """Actualiza los gráficos."""
        # Historial del portfolio
        history = self.db.get_portfolio_history(days=30)
        self.portfolio_chart.update_data(history)

        # Distribución
        self.distribution_chart.update_data(self.investments)

    def _save_portfolio_snapshot(self) -> None:
        """Guarda un snapshot del portfolio actual."""
        if not self.investments:
            return

        summary = PortfolioSummary.from_investments(self.investments)
        self.db.save_portfolio_snapshot(
            total_value=summary.current_value,
            total_invested=summary.total_invested,
            gain_loss_usd=summary.total_gain_loss_usd,
            gain_loss_percent=summary.total_gain_loss_percent
        )

    def _show_add_form(self) -> None:
        """Muestra el formulario para agregar inversión."""
        InvestmentForm(self, self.market_api, self._on_investment_saved)

    def _on_investment_saved(self, investment: Investment) -> None:
        """Callback cuando se guarda una inversión."""
        if investment.id:
            # Actualización
            self.db.update_investment(investment)
            messagebox.showinfo("Éxito", "Inversión actualizada correctamente")
        else:
            # Nueva inversión
            investment.id = self.db.add_investment(investment)

        # Recargar datos
        self.investments = self.db.get_all_investments()
        self._refresh_prices()

    def _get_selected_investment(self) -> Optional[Investment]:
        """Obtiene la inversión seleccionada en la tabla."""
        selection = self.table.selection()
        if not selection:
            return None

        item = self.table.item(selection[0])
        tags = item.get('tags', [])

        # Buscar el ID en los tags
        for tag in tags:
            if tag.isdigit():
                inv_id = int(tag)
                return next((inv for inv in self.investments if inv.id == inv_id), None)

        return None

    def _delete_selected(self) -> None:
        """Elimina la inversión seleccionada."""
        investment = self._get_selected_investment()
        if not investment:
            messagebox.showwarning("Advertencia", "Selecciona una inversión para eliminar")
            return

        confirm = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Estás seguro de eliminar la inversión en {investment.ticker}?\n"
            f"Fecha: {investment.purchase_date}\n"
            f"Monto: ${investment.amount_invested:,.2f}"
        )

        if confirm:
            self.db.delete_investment(investment.id)
            self.investments = self.db.get_all_investments()
            self._refresh_prices()
            messagebox.showinfo("Éxito", "Inversión eliminada correctamente")

    def _edit_selected(self) -> None:
        """Edita la inversión seleccionada."""
        investment = self._get_selected_investment()
        if not investment:
            messagebox.showwarning("Advertencia", "Selecciona una inversión para editar")
            return

        InvestmentForm(self, self.market_api, self._on_investment_saved, investment)

    def _on_table_double_click(self, event) -> None:
        """Maneja el doble clic en la tabla para editar."""
        self._edit_selected()

    def _export_csv(self) -> None:
        """Exporta las inversiones a un archivo CSV."""
        if not self.investments:
            messagebox.showwarning("Advertencia", "No hay inversiones para exportar")
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfilename=f"inversiones_{date.today().isoformat()}.csv"
        )

        if not filename:
            return

        try:
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)

                # Encabezados
                writer.writerow([
                    'Ticker', 'Fecha Compra', 'Monto Invertido', 'Precio Compra',
                    'Acciones', 'Precio Actual', 'Valor Actual',
                    'Ganancia/Pérdida USD', 'Ganancia/Pérdida %'
                ])

                # Datos
                for inv in self.investments:
                    writer.writerow([
                        inv.ticker,
                        inv.purchase_date.isoformat(),
                        f"{inv.amount_invested:.2f}",
                        f"{inv.purchase_price:.2f}",
                        f"{inv.shares:.6f}",
                        f"{inv.current_price:.2f}" if inv.current_price else "",
                        f"{inv.current_value:.2f}" if inv.current_value else "",
                        f"{inv.gain_loss_usd:.2f}" if inv.gain_loss_usd else "",
                        f"{inv.gain_loss_percent:.2f}" if inv.gain_loss_percent else ""
                    ])

                # Resumen al final
                summary = PortfolioSummary.from_investments(self.investments)
                writer.writerow([])
                writer.writerow(['RESUMEN'])
                writer.writerow(['Total Invertido', f"${summary.total_invested:.2f}"])
                writer.writerow(['Valor Actual', f"${summary.current_value:.2f}"])
                writer.writerow(['Ganancia/Pérdida', f"${summary.total_gain_loss_usd:.2f}"])
                writer.writerow(['Rendimiento', f"{summary.total_gain_loss_percent:.2f}%"])

            messagebox.showinfo("Éxito", f"Datos exportados a:\n{filename}")

        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar: {str(e)}")
