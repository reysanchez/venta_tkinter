from tkinter import *
import tkinter as tk
import sqlite3
from tkinter import ttk, messagebox, simpledialog
import datetime
import threading
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from PIL import Image, ImageTk
from tkcalendar import Calendar
import webbrowser
import sys
import os

class Reporte(tk.Frame):
    db_name = "database.db"
    
    def __init__(self, padre):
        super().__init__(padre)
        self.widgets()
        self.ver_articulos()

    def rutas(self, ruta):
        try:
            rutabase = sys.__MEIPASS
        except Exception:
            rutabase = os.path.abspath(".")
            return os.path.join(rutabase,ruta)
        
    def ver_articulos(self):
        try:
            conn = sqlite3.connect(self.db_name)
            c = conn.cursor()
            c.execute("SELECT * FROM articulos")
            articulos = c.fetchall()
            
            for articulo in articulos:
                self.tree.insert("", "end", values=articulo)
            conn.close()
        except sqlite3 as e:
            messagebox.showerror("reysanchez", "error al obtener los articulos", e)
    
    def filtrar_articulos(self):
        
        
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        nombre_filtro = self.entry_nombre.get().strip()
        categoria_filtro = self.entry_categoria.get().strip()
        orden_alfabetico = self.Checkbutton.var.get()
        
        query = "SELECT * FROM articulos WHERE 1=1"
        params = []
        
        if nombre_filtro:
            query += " AND articulo LIKE ?"
            params.append(f"%{nombre_filtro}%")
            
        if categoria_filtro:
            query += " AND categoria LIKE ?"
            params.append(f"%{categoria_filtro}%")
        
        if orden_alfabetico:
            query += " ORDER BY articulo ASC"
            
        try:
            conn = sqlite3.connect(self.db_name)
            c = conn.cursor()
            c.execute(query, params)
            articulos = c.fetchall()
            
            for articulo in articulos:
                self.tree.insert("", "end", values=articulo)
            conn.close()
        except sqlite3.Error as e:
            messagebox.showerror("reysanchez", "Error al filtrar los articulos", e)
            
    def capital_total(self):
        try:
            conn = sqlite3.connect(self.db_name)
            c = conn.cursor()
            c.execute("SELECT SUM(costo * stock) FROM articulos")
            total_capital = c.fetchone()[0]
            conn.close()
            
            if total_capital is None:
                total_capital = 0.0  
            self.label_total.config(text=f"Capital: S/. {total_capital:,.2f}")
            
        except sqlite3.Error as e:
            messagebox.showerror("reysanchez", "Error al calcular el capital total", e)
                
    def calendario(self):
        ventana_calendario = tk.Toplevel(self)
        ventana_calendario.geometry("400x400+200+100")
        ventana_calendario.title("reysanchez")
        ventana_calendario.config(bg="light gray")
        ventana_calendario.resizable(False, False)
        ventana_calendario.transient(self.master)
        ventana_calendario.grab_set()
        ventana_calendario.focus_set()
        ventana_calendario.lift()

        ruta = self.rutas(r"icono.ico")
        ventana_calendario.iconbitmap(ruta)

        hoy = datetime.date.today()
        calendario = Calendar(ventana_calendario,selectmode='day',year=hoy.year,month=hoy.month,day=hoy.day,locale='es_ES')
        calendario.pack(pady=20)
        
        boton_fecha = tk.Button(ventana_calendario)
        boton_fecha.config(text="VENTA DIARIO", command=lambda: total_venta_diario())
        boton_fecha.place(x=15, y=220, width=150, height=30)
        
        boton_fecha2 = tk.Button(ventana_calendario)
        boton_fecha2.config(text="VENTA MENSUAL", command=lambda: total_venta_mensual())
        boton_fecha2.place(x=15, y=260, width=150, height=30)
        
        boton_fecha3 = tk.Button(ventana_calendario)
        boton_fecha3.config(text="VENTA ANUAL", command=lambda: total_venta_anual())
        boton_fecha3.place(x=15, y=300, width=150, height=30)
        
        boton_ganancia = tk.Button(ventana_calendario)
        boton_ganancia.config(text="UTILIDAD DIARIO", command=lambda: total_utilidad_diaria())
        boton_ganancia.place(x=200, y=220, width=150, height=30)
        
        boton_ganancia2 = tk.Button(ventana_calendario)
        boton_ganancia2.config(text="UTILIDAD MENSUAL", command=lambda: total_utilidad_mensual())
        boton_ganancia2.place(x=200, y=260, width=150, height=30)
        
        boton_ganancia3 = tk.Button(ventana_calendario)
        boton_ganancia3.config(text="UTILIDAD ANUAL", command=lambda: total_utilidad_anual())
        boton_ganancia3.place(x=200, y=300, width=150, height=30)

        def total_venta_diario():
            fecha_seleccionada = calendario.get_date()
            fecha_objeto = datetime.datetime.strptime(fecha_seleccionada, "%d/%m/%y").date()
            try:
                conn = sqlite3.connect(self.db_name)
                c = conn.cursor()
                c.execute("SELECT SUM(total) FROM boletas WHERE fecha = ?", (fecha_objeto,))
                total_boletas = c.fetchone()[0]
                if total_boletas is None:
                    total_boletas = 0.0
                
                total_diario = total_boletas 
                
                messagebox.showinfo("reysanchez", f"El total de notas de ventas para {fecha_seleccionada} es: S/.{total_diario:,.2f}")
            except sqlite3.Error as e:
                messagebox.showerror("reysanchez", "Error al obtener el total de venta diario:", e)
                
        def total_venta_mensual():
            fecha_seleccionada = calendario.get_date()
            fecha_objeto = datetime.datetime.strptime(fecha_seleccionada, "%d/%m/%y").date()
            mes = fecha_objeto.month
            anio = fecha_objeto.year
            try:
                conn = sqlite3.connect(self.db_name)
                c = conn.cursor()
                c.execute("SELECT SUM(total) FROM boletas WHERE strftime('%m', fecha) = ? AND strftime('%Y', fecha) = ?", (f"{mes:02}", str(anio)))
                total_boletas = c.fetchone()[0]
                if total_boletas is None:
                    total_boletas = 0.0
                
                conn.close()
                total_mensual = total_boletas 
                
                messagebox.showinfo("reysanchez", f"El total de notas de ventas para {fecha_objeto.strftime('%B %Y')} es: S/. {total_mensual:,.2f}")
            except sqlite3.Error as e:
                messagebox.showerror("reysanchez", "Error al obtener el total de venta mensual:", e)
                
        def total_venta_anual():
            fecha_seleccionada = calendario.get_date()
            fecha_objeto = datetime.datetime.strptime(fecha_seleccionada, "%d/%m/%y").date()
            anio = fecha_objeto.year
            try:
                conn = sqlite3.connect(self.db_name)
                c = conn.cursor()
                c.execute("SELECT SUM(total) FROM boletas WHERE strftime('%Y', fecha) = ?", (str(anio),))
                total_boletas = c.fetchone()[0]
                if total_boletas is None:
                    total_boletas = 0.0
                
                conn.close()
                total_anual = total_boletas 
                
                messagebox.showinfo("reysanchez", f"El total de notas de ventas para el año {anio} es: S/. {total_anual:,.2f}")
            except sqlite3.Error as e:
                messagebox.showerror("reysanchez", "Error al obtener el total de venta anual:", e)

        def total_utilidad_diaria():
            fecha_seleccionada = calendario.get_date()
            fecha_objeto = datetime.datetime.strptime(fecha_seleccionada, "%d/%m/%y").date()
            try:
                conn = sqlite3.connect(self.db_name)
                c = conn.cursor()
                
                c.execute("SELECT SUM(utilidad) FROM boletas WHERE fecha = ?", (fecha_objeto,))
                utilidad_boletas = c.fetchone()[0]
                if utilidad_boletas is None:
                    utilidad_boletas = 0.0
                
                conn.close()
                utilidad_diario = utilidad_boletas 
                
                messagebox.showinfo("reysanchez", f"El total de utilidad para {fecha_seleccionada} es: S/. {utilidad_diario:,.2f}")
            except sqlite3.Error as e:
                messagebox.showerror("reysanchez", "Error al obtener la utilidad diaria:", e)
                
        def total_utilidad_mensual():
            fecha_seleccionada = calendario.get_date()
            fecha_objeto = datetime.datetime.strptime(fecha_seleccionada, "%d/%m/%y").date()
            mes = fecha_objeto.month
            anio = fecha_objeto.year
            try:
                conn = sqlite3.connect(self.db_name)
                c = conn.cursor()
                
                c.execute("SELECT SUM(utilidad) FROM boletas WHERE strftime('%m', fecha) = ? AND strftime('%Y', fecha) = ?", (f"{mes:02}", str(anio)))
                utilidad_boletas = c.fetchone()[0]
                if utilidad_boletas is None:
                    utilidad_boletas = 0.0
                
                
                conn.close()
                utilidad_mensual = utilidad_boletas 
                
                messagebox.showinfo("reysanchez", f"El total de utilidad para {fecha_objeto.strftime('%B %Y')} es: S/. {utilidad_mensual:,.2f}")
            except sqlite3.Error as e:
                messagebox.showerror("reysanchez", "Error al obtener la utilidad mensual:", e)
                
        def total_utilidad_anual():
            fecha_seleccionada = calendario.get_date()
            fecha_objeto = datetime.datetime.strptime(fecha_seleccionada, "%d/%m/%y").date()
            anio = fecha_objeto.year
            try:
                conn = sqlite3.connect(self.db_name)
                c = conn.cursor()
                
                c.execute("SELECT SUM(utilidad) FROM boletas WHERE strftime('%Y', fecha) = ?", (str(anio),))
                utilidad_boletas = c.fetchone()[0]
                if utilidad_boletas is None:
                    utilidad_boletas = 0.0
                
                conn.close()
                utilidad_anual = utilidad_boletas 
                
                messagebox.showinfo("reysanchez", f"El total de utilidad para el año {anio} es: S/. {utilidad_anual:,.2f}")
            except sqlite3.Error as e:
                messagebox.showerror("reysanchez", "Error al obtener la utilidad anual:", e)
            
    def widgets(self):
        label_reporte =tk.Label(self)
        label_reporte.config(text="REPORTE", font="sans 10 bold", bg="light gray", fg="green")
        label_reporte.place(x=470, y=5)
        
        label_articulos  = tk.Label(self)
        label_articulos.config(text="ARTICULOS", font="sans 20 bold", bg="light gray", fg="blue")  
        label_articulos.place(x=441, y=30)
            
        self.label_total = tk.Label(self)
        self.label_total.config(text="total")
        self.label_total.place(x=950, y=8)
        self.capital_total()
        
        self.boton_calendario  = tk.Button(self)
        self.boton_calendario.config(text="CALENDARIO", command=self.calendario)
        self.boton_calendario.place(x=25, y=10, width=100, height=30)
        self.filtro_frame = tk.Frame(self)
        self.filtro_frame.config(bg="light gray")
        self.filtro_frame.place(x=25, y=60, width=1060, height=60)
            
        label_nombre = tk.Label(self.filtro_frame)
        label_nombre.config(text="Nombre", bg="light gray", font="sans 14 bold")
        label_nombre.place(x=5, y=15)
            
        self.entry_nombre = ttk.Entry(self.filtro_frame)
        self.entry_nombre.config(font="sans 14 bold")
        self.entry_nombre.place(x=80, y=10, width=200, height=40)
        
        self.Checkbutton = tk.Checkbutton(self.filtro_frame)
        self.Checkbutton.var = tk.IntVar()
        self.Checkbutton.config(text="Oreden alfabetico", bg="Light gray", font="sans 14 bold", variable=self.Checkbutton.var)
        self.Checkbutton.place(x=360, y=15)
        
        label_categoria = tk.Label(self.filtro_frame)
        label_categoria.config(text="Categoria", bg="light gray", font="sans 14 bold")
        label_categoria.place(x=671, y=15)
            
        self.entry_categoria = ttk.Entry(self.filtro_frame)
        self.entry_categoria.config(font="sans 14 bold")
        self.entry_categoria.place(x=768, y=10, width=200, height=40)
            
        btn_filtrar = tk.Button(self.filtro_frame)
        btn_filtrar.config(text="FILTRAR", font="sans 10 bold", fg="green", command=self.filtrar_articulos)
        btn_filtrar.place(x=1000, y=16)
            
        self.tree_frame = tk.Frame(self, bg="white")
        self.tree_frame.place(x=20, y=130, width=1060, height=500)
            
        scrol_y = ttk.Scrollbar(self.tree_frame)
        scrol_y.pack(side=RIGHT,fill=Y)
            
        scrol_x = ttk.Scrollbar(self.tree_frame, orient=HORIZONTAL)            
        scrol_x.pack(side=BOTTOM,fill=X)
            
        self.tree = ttk.Treeview(self.tree_frame, columns=("Id", "Articulo", "Precio", "Costo", "Stock"), show="headings")
        self.tree.pack(expand=True, fill=BOTH)
            
        scrol_y.config(command=self.tree.yview)
        scrol_x.config(command=self.tree.xview)
            
        self.tree.heading("Id", text="Id")
        self.tree.heading("Articulo", text="Articulo")
        self.tree.heading("Precio", text="Precio")
        self.tree.heading("Costo", text="Costo")
        self.tree.heading("Stock", text="Stock")
            
        self.tree.column("Id", width=60, anchor="center")
        self.tree.column("Articulo", width=120, anchor="center")
        self.tree.column("Precio", width=120, anchor="center")
        self.tree.column("Costo", width=80, anchor="center")
        self.tree.column("Stock", width=80, anchor="center")
