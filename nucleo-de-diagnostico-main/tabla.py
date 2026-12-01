"""Funciones reutilizables para mostrar tablas y consultas de la BD en una ventana."""
import datetime
import tkinter as tk
from tkinter import ttk, messagebox
from conexion import obtener_conexion
import sesion


def _formatear(valor):
    if valor is None:
        return ""
    if isinstance(valor, datetime.time):
        return valor.strftime("%H:%M")
    return valor


def mostrar_consulta(padre, titulo, consulta, params=()):
    """Ejecuta un SELECT y muestra el resultado en una tabla."""
    conexion = obtener_conexion()
    try:
        with conexion.cursor() as cur:
            cur.execute(consulta, params)
            columnas = [c.name for c in cur.description]
            filas = cur.fetchall()
    except Exception as error:
        conexion.rollback()
        messagebox.showerror("Error", str(error), parent=padre)
        return

    win = tk.Toplevel(padre)
    win.title(f"{titulo} - Usuario: {sesion.obtener()}")
    win.geometry("1024x600")
    win.state("zoomed")
    win.focus_force()
    sesion.poner_saludo(win)

    style = ttk.Style(win)
    style.configure("Treeview", rowheight=26, font=("Arial", 10))
    style.configure("Treeview.Heading", font=("Arial", 10, "bold"))

    contenedor = tk.Frame(win)
    contenedor.pack(fill=tk.BOTH, expand=True, padx=28, pady=14)

    tk.Label(
        contenedor,
        text=titulo.upper(),
        font=("Arial", 14, "bold"),
        fg="#1f4e78",
    ).pack(pady=(0, 12))

    frame_tabla = tk.Frame(contenedor)
    frame_tabla.pack(fill=tk.BOTH, expand=True)
    frame_tabla.rowconfigure(0, weight=1)
    frame_tabla.columnconfigure(0, weight=1)

    tabla = ttk.Treeview(frame_tabla, columns=columnas, show="headings")
    tabla.tag_configure("par", background="#f4f6f8")
    tabla.tag_configure("impar", background="#ffffff")

    filas_formateadas = [[_formatear(v) for v in fila] for fila in filas]

    for idx, col in enumerate(columnas):
        tabla.heading(col, text=col.upper())
        max_dato = max((len(str(f[idx])) for f in filas_formateadas), default=0)
        ancho = min(max(len(col) * 12, max_dato * 10, 130), 320)
        tabla.column(col, width=ancho, minwidth=100, anchor="center", stretch=True)

    for i, valores in enumerate(filas_formateadas):
        etiqueta = "par" if i % 2 == 0 else "impar"
        tabla.insert("", tk.END, values=valores, tags=(etiqueta,))

    scroll_y = ttk.Scrollbar(frame_tabla, orient="vertical", command=tabla.yview)
    scroll_x = ttk.Scrollbar(frame_tabla, orient="horizontal", command=tabla.xview)
    tabla.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

    tabla.grid(row=0, column=0, sticky="nsew")
    scroll_y.grid(row=0, column=1, sticky="ns")
    scroll_x.grid(row=1, column=0, sticky="ew")

    pie = tk.Frame(contenedor)
    pie.pack(fill=tk.X, pady=(12, 0))

    tk.Label(
        pie,
        text=f"Total de registros: {len(filas)}",
        font=("Arial", 10, "bold"),
        fg="#1f4e78",
    ).pack(side=tk.LEFT)

    tk.Button(
        pie,
        text="Cerrar",
        width=16,
        font=("Arial", 10, "bold"),
        bg="#1f4e78",
        fg="white",
        pady=3,
        cursor="hand2",
        command=win.destroy,
    ).pack(side=tk.RIGHT)


def mostrar_tabla(padre, titulo, tabla_bd, orden=None):
    consulta = f"SELECT * FROM {tabla_bd}"
    if orden:
        consulta += f" ORDER BY {orden}"
    mostrar_consulta(padre, titulo, consulta)