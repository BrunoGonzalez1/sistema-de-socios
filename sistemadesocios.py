import sqlite3
import customtkinter as ctk
from tkinter import messagebox, simpledialog
from datetime import datetime
import openpyxl

# Configuración de tema
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

# Conexión a base de datos
conn = sqlite3.connect('socios.db')
cursor = conn.cursor()

# Crear tablas si no existen
cursor.execute('''
    CREATE TABLE IF NOT EXISTS socios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        dni TEXT NOT NULL
    )
''')
cursor.execute('''
    CREATE TABLE IF NOT EXISTS cuotas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        socio_id INTEGER NOT NULL,
        mes INTEGER NOT NULL,
        anio INTEGER NOT NULL,
        pagado INTEGER NOT NULL DEFAULT 0,
        FOREIGN KEY(socio_id) REFERENCES socios(id)
    )
''')
conn.commit()

# Funciones
def agregar_socio():
    nombre = simpledialog.askstring("Agregar socio", "Nombre:")
    dni = simpledialog.askstring("Agregar socio", "DNI:")
    if nombre and dni:
        cursor.execute('INSERT INTO socios (nombre, dni) VALUES (?, ?)', (nombre, dni))
        conn.commit()
        messagebox.showinfo("Éxito", f"Socio {nombre} agregado.")
    else:
        messagebox.showerror("Error", "Faltan datos.")

def registrar_cuota():
    nombre = simpledialog.askstring("Registrar cuota", "Nombre del socio:")
    mes = simpledialog.askinteger("Mes", "Mes (1-12):")
    anio = simpledialog.askinteger("Año", "Año (ej. 2025):")
    if not (nombre and mes and anio):
        return

    cursor.execute('SELECT id FROM socios WHERE nombre = ?', (nombre,))
    socio = cursor.fetchone()
    if socio:
        socio_id = socio[0]
        cursor.execute('''
            INSERT INTO cuotas (socio_id, mes, anio, pagado)
            VALUES (?, ?, ?, 1)
        ''', (socio_id, mes, anio))
        conn.commit()
        messagebox.showinfo("Éxito", "Cuota registrada.")
    else:
        messagebox.showerror("Error", "Socio no encontrado.")

def verificar_estado(socio_id):
    ahora = datetime.now()
    cursor.execute('''
        SELECT * FROM cuotas
        WHERE socio_id = ? AND mes = ? AND anio = ? AND pagado = 1
    ''', (socio_id, ahora.month, ahora.year))
    return "✅ Al día" if cursor.fetchone() else "❌ Cuota pendiente"

def buscar_socio():
    nombre = simpledialog.askstring("Buscar socio", "Nombre:")
    if not nombre:
        return
    cursor.execute('SELECT * FROM socios WHERE nombre LIKE ?', ('%' + nombre + '%',))
    socios = cursor.fetchall()
    if not socios:
        messagebox.showinfo("Resultado", "No se encontró ningún socio.")
        return

    resultado = ""
    for socio in socios:
        estado = verificar_estado(socio[0])
        resultado += f"ID: {socio[0]}, Nombre: {socio[1]}, DNI: {socio[2]}\nEstado: {estado}\n\n"
    messagebox.showinfo("Resultados", resultado)

def mostrar_historial():
    nombre = simpledialog.askstring("Historial", "Nombre del socio:")
    if not nombre:
        return
    cursor.execute('SELECT id FROM socios WHERE nombre = ?', (nombre,))
    socio = cursor.fetchone()
    if not socio:
        messagebox.showerror("Error", "Socio no encontrado.")
        return

    socio_id = socio[0]
    cursor.execute('SELECT mes, anio, pagado FROM cuotas WHERE socio_id = ? ORDER BY anio, mes', (socio_id,))
    cuotas = cursor.fetchall()
    if not cuotas:
        messagebox.showinfo("Historial", "El socio no tiene cuotas registradas.")
        return

    resultado = f"Historial de cuotas para {nombre}:\n"
    for cuota in cuotas:
        estado = "Pagada" if cuota[2] else "Pendiente"
        resultado += f"- {cuota[1]}/{cuota[0]}: {estado}\n"
    messagebox.showinfo("Historial", resultado)

def ver_todos_los_socios():
    cursor.execute('SELECT * FROM socios')
    socios = cursor.fetchall()
    if not socios:
        messagebox.showinfo("Socios", "No hay socios registrados.")
        return

    resultado = ""
    for socio in socios:
        estado = verificar_estado(socio[0])
        resultado += f"ID: {socio[0]}, Nombre: {socio[1]}, DNI: {socio[2]} - {estado}\n"
    messagebox.showinfo("Lista de socios", resultado)

def exportar_excel():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Socios"
    ws.append(["ID", "Nombre", "DNI", "Estado"])

    cursor.execute('SELECT * FROM socios')
    for socio in cursor.fetchall():
        estado = verificar_estado(socio[0])
        ws.append([socio[0], socio[1], socio[2], estado])

    try:
        wb.save("socios.xlsx")
        messagebox.showinfo("Éxito", "Exportado a 'socios.xlsx'")
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo exportar: {e}")

# Interfaz principal
ventana = ctk.CTk()
ventana.title("Sistema de Socios Radioclub Alta Gracia")
ventana.geometry("420x520")

# Título principal
titulo = ctk.CTkLabel(
    ventana, 
    text="📡 Sistema de Socios\nRadioclub Alta Gracia", 
    font=ctk.CTkFont(size=20, weight="bold"), 
    justify="center"
)
titulo.pack(pady=(20, 10))

# Subtítulo
subtitulo = ctk.CTkLabel(
    ventana, 
    text="Menú principal", 
    font=ctk.CTkFont(size=16)
)
subtitulo.pack(pady=(0, 20))

# Botones
ctk.CTkButton(ventana, text="➕ Agregar socio", width=240, command=agregar_socio).pack(pady=5)
ctk.CTkButton(ventana, text="💰 Registrar cuota", width=240, command=registrar_cuota).pack(pady=5)
ctk.CTkButton(ventana, text="🔍 Buscar socio", width=240, command=buscar_socio).pack(pady=5)
ctk.CTkButton(ventana, text="📜 Ver historial", width=240, command=mostrar_historial).pack(pady=5)
ctk.CTkButton(ventana, text="📋 Ver todos los socios", width=240, command=ver_todos_los_socios).pack(pady=5)
ctk.CTkButton(ventana, text="📤 Exportar a Excel", width=240, command=exportar_excel).pack(pady=5)
ctk.CTkButton(ventana, text="🚪 Salir", width=240, fg_color="gray", command=ventana.quit).pack(pady=(30, 10))

ventana.mainloop()
conn.close()
