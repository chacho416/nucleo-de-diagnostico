"""Módulo de PACIENTES: insertar (dar de alta) con formulario generado desde la tabla."""
import tkinter as tk
from tkinter import messagebox
from psycopg import sql
from conexion import obtener_conexion
from tabla import mostrar_tabla
import sesion

TABLA_PACIENTE = "paciente"


def consultas_generales(padre):
    mostrar_tabla(padre, "Consultas generales - Pacientes", TABLA_PACIENTE, orden="1")


def _obtener_columnas(conexion):
    with conexion.cursor() as cur:
        cur.execute(
            """SELECT column_name, is_nullable, column_default, data_type
               FROM information_schema.columns
               WHERE table_schema = 'public' AND table_name = %s
               ORDER BY ordinal_position""",
            (TABLA_PACIENTE,),
        )
        return cur.fetchall()


def insertar_paciente(padre):
    conexion = obtener_conexion()
    try:
        columnas = _obtener_columnas(conexion)
    except Exception as error:
        conexion.rollback()
        messagebox.showerror("Error", str(error), parent=padre)
        return

    if not columnas:
        messagebox.showerror(
            "Error",
            f"No existe la tabla '{TABLA_PACIENTE}' en la base de datos.",
            parent=padre,
        )
        return

    win = tk.Toplevel(padre)
    win.title(f"Insertar paciente - Usuario: {sesion.obtener()}")
    win.geometry("720x550")
    win.state("zoomed")
    win.focus_force()
    sesion.poner_saludo(win)

    contenedor = tk.Frame(win)
    contenedor.pack(expand=True)

    tk.Label(
        contenedor,
        text="REGISTRAR NUEVO PACIENTE",
        font=("Arial", 14, "bold"),
        fg="#1f4e78",
    ).pack(pady=(0, 18))

    frame_campos = tk.Frame(contenedor)
    frame_campos.pack()

    entradas = {}
    num_cols = 2 if len(columnas) > 4 else 1

    for i, (nombre, nullable, default, tipo) in enumerate(columnas):
        fila = (i // num_cols) * 2
        col_grid = i % num_cols

        etiqueta = nombre.replace("_", " ").capitalize()
        if default is not None:
            etiqueta += " (vacío = automático)"
        elif tipo == "date":
            etiqueta += " (AAAA-MM-DD)"

        tk.Label(
            frame_campos,
            text=etiqueta + ":",
            font=("Arial", 11),
        ).grid(row=fila, column=col_grid, sticky="w", padx=16, pady=(8, 2))

        e = tk.Entry(
            frame_campos,
            width=34,
            font=("Arial", 10),
            show="*" if "contras" in nombre.lower() else "",
        )
        e.grid(row=fila + 1, column=col_grid, padx=16, pady=(0, 6))
        entradas[nombre] = e

    entradas[columnas[0][0]].focus()

    def guardar():
        cols, vals = [], []
        for nombre, nullable, default, tipo in columnas:
            valor = entradas[nombre].get().strip()
            if valor == "":
                if default is None and nullable == "NO":
                    messagebox.showwarning(
                        "Faltan datos",
                        f"El campo '{nombre}' es obligatorio.",
                        parent=win,
                    )
                    return
                continue  # vacío: se usa el valor automático o NULL
            if nombre.lower() == "sexo":
                valor = valor.upper()
            cols.append(nombre)
            vals.append(valor)

        if not cols:
            messagebox.showwarning("Faltan datos", "Llena el formulario del paciente.", parent=win)
            return

        consulta = sql.SQL("INSERT INTO {t} ({c}) VALUES ({v})").format(
            t=sql.Identifier(TABLA_PACIENTE),
            c=sql.SQL(", ").join(sql.Identifier(c) for c in cols),
            v=sql.SQL(", ").join(sql.Placeholder() * len(cols)),
        )
        try:
            with conexion.cursor() as cur:
                cur.execute(consulta, vals)
                # Si se escribió un ID a mano, sincroniza el contador automático
                for nombre, nullable, default, tipo in columnas:
                    if nombre in cols and default and "nextval" in default:
                        cur.execute(sql.SQL(
                            "SELECT setval(pg_get_serial_sequence({t}, {c}), "
                            "(SELECT MAX({i}) FROM {tt}))").format(
                            t=sql.Literal(TABLA_PACIENTE), c=sql.Literal(nombre),
                            i=sql.Identifier(nombre), tt=sql.Identifier(TABLA_PACIENTE)))
            conexion.commit()
            messagebox.showinfo("Listo", "Paciente registrado correctamente.", parent=win)
            for e in entradas.values():
                e.delete(0, tk.END)
            entradas[columnas[0][0]].focus()
        except Exception as error:
            conexion.rollback()
            messagebox.showerror("Error al insertar", str(error), parent=win)

    tk.Button(
        contenedor,
        text="Guardar paciente",
        width=26,
        font=("Arial", 10, "bold"),
        bg="#1f4e78",
        fg="white",
        pady=4,
        cursor="hand2",
        command=guardar,
    ).pack(pady=22)