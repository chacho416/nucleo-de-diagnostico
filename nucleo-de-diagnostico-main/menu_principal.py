import tkinter as tk
from tkinter import messagebox
from conexion import cerrar_conexion
import sesion
import empleados
import doctores
import paciente
import cita
import medicamentos
import consultas


def crear_imagen_diagnostico(ventana):
    ancho, alto = 240, 150
    img = tk.PhotoImage(master=ventana, width=ancho, height=alto)
    img.put("#e8f1f8", to=(0, 0, ancho, alto))
    img.put("#1f4e78", to=(0, 0, ancho, 4))
    img.put("#1f4e78", to=(0, alto - 4, ancho, alto))
    img.put("#1f4e78", to=(0, 0, 4, alto))
    img.put("#1f4e78", to=(ancho - 4, 0, ancho, alto))
    img.put("#1f4e78", to=(105, 32, 135, 118))
    img.put("#1f4e78", to=(77, 60, 163, 90))
    return img


def abrir_ventana_principal(raiz, usuario_logeado, rol, callback_login):
    ventana = tk.Toplevel(raiz)
    ventana.title("Ventana Principal - Núcleo de Diagnóstico")
    ventana.geometry("760x460")
    ventana.state("zoomed")
    ventana.focus_force()

    def cerrar_sesion():
        confirmar = messagebox.askyesno(
            "Cerrar Sesión",
            "¿Estás seguro de que deseas cerrar sesión?",
            parent=ventana
        )
        if confirmar:
            cerrar_conexion()
            sesion.cerrar()
            ventana.destroy()
            callback_login()

    ventana.protocol("WM_DELETE_WINDOW", cerrar_sesion)

    # Barra superior azul con menús integrados, saludo y botón CERRAR SESIÓN
    barra_superior = tk.Frame(ventana, bg="#1f4e78", height=42)
    barra_superior.pack(fill="x")

    def agregar_menu(titulo, opciones):
        mb = tk.Menubutton(
            barra_superior,
            text=f"{titulo} ▾",
            bg="#1f4e78",
            fg="white",
            activebackground="#163a5a",
            activeforeground="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            bd=0,
            highlightthickness=0,
            padx=12,
            pady=5,
            cursor="hand2"
        )
        menu = tk.Menu(mb, tearoff=0)
        for etiqueta, comando in opciones:
            menu.add_command(label=etiqueta, command=comando)
        mb.config(menu=menu)
        mb.pack(side="left", padx=4, pady=4)

    # Opciones de menú dentro de la barra azul según el rol
    if rol == "empleado":
        agregar_menu("PACIENTES", [
            ("Insertar (dar de alta)", lambda: paciente.insertar_paciente(ventana)),
            ("Consultas Generales", lambda: paciente.consultas_generales(ventana)),
        ])
        agregar_menu("CITAS", [
            ("Registrar cita", lambda: cita.registrar_cita(ventana)),
            ("Consultas generales", lambda: cita.consultas_generales(ventana)),
        ])

    elif rol == "doctor":
        agregar_menu("CITAS", [
            ("Ver citas", lambda: cita.ver_citas_doctor(ventana)),
        ])
        agregar_menu("PACIENTES", [
            ("Ver paciente", lambda: cita.ver_paciente_proxima_cita(ventana)),
        ])
        agregar_menu("CONSULTAS", [
            ("Registrar consulta (diagnóstico)", lambda: consultas.registrar_consulta(ventana)),
            ("Ver historial de consultas", lambda: consultas.consultas_generales(ventana)),
        ])

    elif rol == "admin":
        agregar_menu("DOCTORES", [
            ("Insertar doctor", lambda: doctores.insertar_doctor(ventana)),
            ("Consultas generales", lambda: doctores.consultas_generales(ventana)),
        ])
        agregar_menu("EMPLEADOS", [
            ("Insertar (agregar)", lambda: empleados.insertar_empleado(ventana)),
            ("Consultas Generales", lambda: empleados.consultas_generales(ventana)),
        ])
        agregar_menu("PACIENTES", [
            ("Insertar (dar de alta)", lambda: paciente.insertar_paciente(ventana)),
            ("Consultas Generales", lambda: paciente.consultas_generales(ventana)),
        ])
        agregar_menu("MEDICAMENTOS", [
            ("Insertar (dar de alta)", lambda: medicamentos.insertar_medicamento(ventana)),
            ("Consultas generales", lambda: medicamentos.consultas_generales(ventana)),
        ])
        agregar_menu("CONSULTAS", [
            ("Registrar consulta", lambda: consultas.registrar_consulta(ventana)),
            ("Consultas generales", lambda: consultas.consultas_generales(ventana)),
        ])
        agregar_menu("CITAS", [
            ("Registrar cita", lambda: cita.registrar_cita(ventana)),
            ("Modificar cita", lambda: cita.modificar_cita(ventana)),
            ("Consultas generales", lambda: cita.consultas_generales(ventana)),
        ])

    # Lado derecho de la barra azul: botón Cerrar Sesión y nombre del usuario
    tk.Button(
        barra_superior,
        text="CERRAR SESIÓN",
        bg="#c0392b",
        fg="white",
        font=("Arial", 9, "bold"),
        padx=10,
        pady=3,
        cursor="hand2",
        command=cerrar_sesion
    ).pack(side="right", padx=(8, 12), pady=6)

    tk.Label(
        barra_superior,
        text=f"Hola, {usuario_logeado}",
        bg="#1f4e78",
        fg="white",
        font=("Arial", 11, "bold"),
        padx=10
    ).pack(side="right", pady=6)

    # Contenido central con imagen empotrada
    contenedor = tk.Frame(ventana)
    contenedor.pack(expand=True)

    tk.Label(
        contenedor,
        text="SISTEMA DE GESTIÓN\nNÚCLEO DE DIAGNÓSTICO",
        font=("Arial", 15, "bold"),
        fg="#1f4e78"
    ).pack(pady=15)

    ventana.imagen_diagnostico = crear_imagen_diagnostico(ventana)
    tk.Label(contenedor, image=ventana.imagen_diagnostico).pack(pady=10)