import customtkinter as ctk
import sqlite3
import datetime
import os
import csv
from tkinter import messagebox, filedialog

# --- CONFIGURACION INICIAL ---
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

# --- CONEXION A BASE DE DATOS ---
conn = sqlite3.connect("socios.db")
cursor = conn.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS socios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT,
        telefono TEXT,
        domicilio TEXT,
        categoria TEXT,
        licencia TEXT
    )
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS cuotas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        socio_id INTEGER,
        tipo_pago TEXT,
        cuota_numero INTEGER,
        monto REAL,
        fecha_pago TEXT,
        FOREIGN KEY (socio_id) REFERENCES socios(id)
    )
""")

conn.commit()

# --- FUNCIONES ---
def importar_socios():
    archivo = filedialog.askopenfilename(filetypes=[("Archivos CSV", "*.csv")])
    if not archivo:
        return

    with open(archivo, newline='', encoding='utf-8') as f:
        lector = csv.DictReader(f)
        for fila in lector:
            cursor.execute("INSERT INTO socios (nombre, telefono, domicilio, categoria, licencia) VALUES (?, ?, ?, ?, ?)",
                           (fila['nombre'], fila['telefono'], fila['domicilio'], fila['categoria'], fila['licencia']))
        conn.commit()
        messagebox.showinfo("Importación completa", "Socios importados correctamente")

def agregar_socio():
    def guardar():
        cursor.execute("INSERT INTO socios (nombre, telefono, domicilio, categoria, licencia) VALUES (?, ?, ?, ?, ?)",
                       (entry_nombre.get(), entry_telefono.get(), entry_domicilio.get(), entry_categoria.get(), entry_licencia.get()))
        conn.commit()
        messagebox.showinfo("Éxito", "Socio agregado correctamente")
        ventana_agregar.destroy()

    ventana_agregar = ctk.CTkToplevel()
    ventana_agregar.title("Agregar Socio")

    ctk.CTkLabel(ventana_agregar, text="Nombre:").grid(row=0, column=0)
    entry_nombre = ctk.CTkEntry(ventana_agregar)
    entry_nombre.grid(row=0, column=1)

    ctk.CTkLabel(ventana_agregar, text="Teléfono:").grid(row=1, column=0)
    entry_telefono = ctk.CTkEntry(ventana_agregar)
    entry_telefono.grid(row=1, column=1)

    ctk.CTkLabel(ventana_agregar, text="Domicilio:").grid(row=2, column=0)
    entry_domicilio = ctk.CTkEntry(ventana_agregar)
    entry_domicilio.grid(row=2, column=1)

    ctk.CTkLabel(ventana_agregar, text="Categoría:").grid(row=3, column=0)
    entry_categoria = ctk.CTkEntry(ventana_agregar)
    entry_categoria.grid(row=3, column=1)

    ctk.CTkLabel(ventana_agregar, text="Licencia:").grid(row=4, column=0)
    entry_licencia = ctk.CTkEntry(ventana_agregar)
    entry_licencia.grid(row=4, column=1)

    boton_guardar = ctk.CTkButton(ventana_agregar, text="Guardar", command=guardar)
    boton_guardar.grid(row=5, column=0, columnspan=2, pady=10)

    boton_importar = ctk.CTkButton(ventana_agregar, text="Importar desde excel", command=importar_socios)
    boton_importar.grid(row=6, column=0, columnspan=2, pady=5)

def registrar_pago():
    def guardar_pago():
        nombre = entry_nombre.get()
        cursor.execute("SELECT id FROM socios WHERE nombre = ?", (nombre,))
        socio = cursor.fetchone()
        if not socio:
            messagebox.showerror("Error", "Socio no encontrado")
            return

        socio_id = socio[0]
        fecha_actual = datetime.date.today().isoformat()

        if pago_anual.get():
            cursor.execute("INSERT INTO cuotas (socio_id, tipo_pago, cuota_numero, monto, fecha_pago) VALUES (?, ?, ?, ?, ?)",
                           (socio_id, "anual", 0, 55000, fecha_actual))
        else:
            cuotas = [(1, 15000), (2, 15000), (3, 17500), (4, 17500)]
            for numero, monto in cuotas:
                if cuotas_vars[numero-1].get():
                    cursor.execute("INSERT INTO cuotas (socio_id, tipo_pago, cuota_numero, monto, fecha_pago) VALUES (?, ?, ?, ?, ?)",
                                   (socio_id, "cuotas", numero, monto, fecha_actual))

        conn.commit()
        messagebox.showinfo("Éxito", "Pago registrado")
        ventana_pago.destroy()

    ventana_pago = ctk.CTkToplevel()
    ventana_pago.title("Registrar Pago")

    ctk.CTkLabel(ventana_pago, text="Nombre del Socio:").pack()
    entry_nombre = ctk.CTkEntry(ventana_pago)
    entry_nombre.pack()

    pago_anual = ctk.BooleanVar()
    ctk.CTkCheckBox(ventana_pago, text="Pago Total ($55.000)", variable=pago_anual).pack(pady=5)

    cuotas_vars = [ctk.BooleanVar() for _ in range(4)]
    textos_cuotas = ["1° Cuota ($15.000)", "2° Cuota ($15.000)", "3° Cuota ($17.500)", "4° Cuota ($17.500)"]
    for i in range(4):
        ctk.CTkCheckBox(ventana_pago, text=textos_cuotas[i], variable=cuotas_vars[i]).pack()

    ctk.CTkButton(ventana_pago, text="Guardar Pago", command=guardar_pago).pack(pady=10)

def consultar_estado():
    def buscar():
        nombre = entry_nombre.get()
        cursor.execute("SELECT id FROM socios WHERE nombre = ?", (nombre,))
        socio = cursor.fetchone()
        if not socio:
            messagebox.showerror("Error", "Socio no encontrado")
            return

        socio_id = socio[0]
        cursor.execute("SELECT tipo_pago, cuota_numero FROM cuotas WHERE socio_id = ?", (socio_id,))
        pagos = cursor.fetchall()

        if not pagos:
            resultado.configure(text="No hay pagos registrados.")
            return

        if any(p[0] == "anual" for p in pagos):
            resultado.configure(text="Socio al día: Pago anual completo")
        else:
            cuotas_pagadas = sorted(p[1] for p in pagos if p[0] == "cuotas")
            faltantes = [i for i in range(1,5) if i not in cuotas_pagadas]
            if not faltantes:
                resultado.configure(text="Socio al día: Todas las cuotas pagadas")
            else:
                resultado.configure(text=f"Faltan cuotas: {', '.join(map(str, faltantes))}")

    ventana_estado = ctk.CTkToplevel()
    ventana_estado.title("Consultar Estado de Socio")

    ctk.CTkLabel(ventana_estado, text="Nombre del Socio:").pack()
    entry_nombre = ctk.CTkEntry(ventana_estado)
    entry_nombre.pack()

    ctk.CTkButton(ventana_estado, text="Buscar", command=buscar).pack(pady=5)
    resultado = ctk.CTkLabel(ventana_estado, text="")
    resultado.pack()

# --- VENTANA PRINCIPAL ---
ventana = ctk.CTk()
ventana.geometry("500x400")
ventana.title("Sistema de Socios - Radioclub Alta Gracia")

ctk.CTkLabel(ventana, text="Sistema de Socios Radioclub Alta Gracia", font=("Arial", 20, "bold")).pack(pady=10)
ctk.CTkLabel(ventana, text="Menú Principal", font=("Arial", 16)).pack(pady=5)

ctk.CTkButton(ventana, text="Agregar Socio", command=agregar_socio).pack(pady=5)
ctk.CTkButton(ventana, text="Registrar Pago", command=registrar_pago).pack(pady=5)
ctk.CTkButton(ventana, text="Consultar Estado", command=consultar_estado).pack(pady=5)

ventana.mainloop()
