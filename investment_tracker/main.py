#!/usr/bin/env python3
"""
Investment Tracker - Aplicación de seguimiento de inversiones en bolsa.

Esta aplicación permite:
- Registrar inversiones individuales (compras de acciones)
- Consultar precios en tiempo real via Yahoo Finance
- Visualizar el portfolio con gráficos de evolución
- Exportar datos a CSV

Autor: Investment Tracker Team
Versión: 1.0.0
"""

import sys
from pathlib import Path

# Agregar el directorio del proyecto al path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def check_dependencies() -> bool:
    """
    Verifica que todas las dependencias estén instaladas.

    Returns:
        True si todas las dependencias están disponibles.
    """
    missing = []

    try:
        import customtkinter
    except ImportError:
        missing.append("customtkinter")

    try:
        import yfinance
    except ImportError:
        missing.append("yfinance")

    try:
        import matplotlib
    except ImportError:
        missing.append("matplotlib")

    try:
        import pandas
    except ImportError:
        missing.append("pandas")

    if missing:
        print("Error: Faltan las siguientes dependencias:")
        for dep in missing:
            print(f"  - {dep}")
        print("\nInstálalas con:")
        print(f"  pip install {' '.join(missing)}")
        print("\nO instala todas las dependencias con:")
        print("  pip install -r requirements.txt")
        return False

    return True


def main():
    """Punto de entrada principal de la aplicación."""
    # Verificar dependencias
    if not check_dependencies():
        sys.exit(1)

    # Importar después de verificar dependencias
    from gui.main_window import MainWindow

    # Crear y ejecutar la aplicación
    app = MainWindow()

    # Manejar cierre limpio
    def on_closing():
        app.destroy()

    app.protocol("WM_DELETE_WINDOW", on_closing)

    # Iniciar loop principal
    app.mainloop()


if __name__ == "__main__":
    main()
