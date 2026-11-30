"""Módulo de MEDICAMENTOS: insertar (dar de alta) y consultas generales."""
import tkinter as tk
from tkinter import ttk, messagebox
from conexion import obtener_conexion
from tabla import mostrar_tabla
from esquema import columna_pk
from calendario import SelectorFecha
import sesion

PRESENTACIONES = [
    "Tabletas", "Cápsulas", "Jarabe", "Suspensión", "Solución inyectable",
    "Crema", "Pomada", "Gotas", "Supositorios", "Aerosol", "Otro"
]

VIAS_ADMINISTRACION = [
    "Oral", "Intravenosa", "Intramuscular", "Subcutánea", "Tópica",
    "Oftálmica", "Ótica", "Nasal", "Rectal", "Inhalatoria", "Sublingual"
]


def consultas_generales(padre):
    mostrar_tabla(padre, "Consultas generales - Medicamentos", "medicamento", orden="1")


def insertar_medicamento(padre):
    win = tk.Toplevel(padre)
    win.title(f"Insertar medicamento - Usuario: {sesion.obtener()}")
    win.geometry("720x550")
    win.state("zoomed")
    win.focus_force()
    sesion.poner_saludo(win)

    contenedor = tk.Frame(win)
    contenedor.pack(expand=True)

    tk.Label(
        contenedor,
        text="REGISTRAR NUEVO MEDICAMENTO",
        font=("Arial", 14, "bold"),
        fg="#1f4e78",
    ).pack(pady=(0, 18))

    frame_campos = tk.Frame(contenedor)
    frame_campos.pack()

    # Fila 0-1: ID y Nombre
    tk.Label(frame_campos, text="ID medicamento (vacío = automático):", font=("Arial", 11)).grid(
        row=0, column=0, sticky="w", padx=16, pady=(8, 2)
    )
    entry_id = tk.Entry(frame_campos, width=34, font=("Arial", 10))
    entry_id.grid(row=1, column=0, padx=16, pady=(0, 8))

    tk.Label(frame_campos, text="Nombre:", font=("Arial", 11)).grid(
        row=0, column=1, sticky="w", padx=16, pady=(8, 2)
    )
    entry_nombre = tk.Entry(frame_campos, width=34, font=("Arial", 10))
    entry_nombre.grid(row=1, column=1, padx=16, pady=(0, 8))

    # Fila 2-3: Presentación y Vía de administración
    tk.Label(frame_campos, text="Presentación:", font=("Arial", 11)).grid(
        row=2, column=0, sticky="w", padx=16, pady=(8, 2)
    )
    cb_presentacion = ttk.Combobox(frame_campos, values=PRESENTACIONES, width=31, font=("Arial", 10))
    cb_presentacion.grid(row=3, column=0, padx=16, pady=(0, 8))

    tk.Label(frame_campos, text="Vía de administración:", font=("Arial", 11)).grid(
        row=2, column=1, sticky="w", padx=16, pady=(8, 2)
    )
    cb_via = ttk.Combobox(frame_campos, values=VIAS_ADMINISTRACION, width=31, font=("Arial", 10))
    cb_via.grid(row=3, column=1, padx=16, pady=(0, 8))

    # Fila 4-5: Caducidad centrada
    tk.Label(contenedor, text="Caducidad:", font=("Arial", 11)).pack(pady=(10, 4))
    sel_caducidad = SelectorFecha(contenedor)
    sel_caducidad.pack()

    entry_id.focus()

    def guardar():
        conexion = obtener_conexion()
        pk = columna_pk("medicamento") or "id_medicamento"

        id_med = entry_id.get().strip()
        nombre = entry_nombre.get().strip()
        presentacion = cb_presentacion.get().strip()
        via = cb_via.get().strip()
        caducidad = sel_caducidad.get()

        if not nombre or not presentacion or not via or not caducidad:
            messagebox.showwarning(
                "Faltan datos",
                "Nombre, presentación, vía de administración y caducidad son obligatorios.",
                parent=win,
            )
            return
        if id_med and not id_med.isdigit():
            messagebox.showwarning(
                "ID inválido",
                "El ID del medicamento debe ser un número.",
                parent=win,
            )
            return

        try:
            with conexion.cursor() as cur:
                if id_med:
                    cur.execute(
                        f"""INSERT INTO medicamento
                           ({pk}, nombre, presentacion, via_administracion, caducidad)
                           VALUES (%s, %s, %s, %s, %s)""",
                        (int(id_med), nombre, presentacion, via, caducidad),
                    )
                    cur.execute(
                        f"""SELECT setval(pg_get_serial_sequence('medicamento', '{pk}'),
                                         (SELECT MAX({pk}) FROM medicamento))"""
                    )
                else:
                    cur.execute(
                        """INSERT INTO medicamento
                           (nombre, presentacion, via_administracion, caducidad)
                           VALUES (%s, %s, %s, %s)""",
                        (nombre, presentacion, via, caducidad),
                    )
            conexion.commit()
            messagebox.showinfo(
                "Listo",
                f"Medicamento '{nombre}' insertado correctamente.",
                parent=win,
            )
            entry_id.delete(0, tk.END)
            entry_nombre.delete(0, tk.END)
            cb_presentacion.set("")
            cb_via.set("")
            sel_caducidad.clear()
            entry_id.focus()
        except Exception as error:
            conexion.rollback()
            messagebox.showerror("Error al insertar", str(error), parent=win)

    tk.Button(
        contenedor,
        text="Guardar medicamento",
        width=26,
        font=("Arial", 10, "bold"),
        bg="#1f4e78",
        fg="white",
        pady=4,
        cursor="hand2",
        command=guardar,
    ).pack(pady=22)