import sqlite3
from tkinter import *
import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

class Clientes(tk.Frame):
    db_name = "database.db"
    
    def __init__(self, padre):
        super().__init__(padre)
        self.widgets()
        self.cargar_registros()

    def rutas(self, ruta):
        try:
            rutabase = sys.__MEIPASS
        except Exception:
            rutabase = os.path.abspath(".")
            return os.path.join(rutabase,ruta)
            
    def widgets(self):
        label_cliente = tk.Label(self)
        label_cliente.config(text="CLIENTES", font="sans 16 bold", bg="light gray", fg="green")                        
        label_cliente.place(x=455, y=5)
        
        self.labelframe = tk.LabelFrame(self, text="Clientes", font="sans 20 bold", bg="light gray")
        self.labelframe.place(x=20, y=20, width=250, height=560)
        
        lblnombre = tk.Label(self.labelframe, text="Nombre y/o Razon Social: ", font="sans 14 bold", bg="light gray")
        lblnombre.place(x=10, y=0)
        self.nombre = ttk.Entry(self.labelframe, font="sans 14 bold")
        self.nombre.place(x=10, y=25, width=220, height=40)
        
        lbldni_ruc = tk.Label(self.labelframe, text="Dni y/o Ruc: ", font="sans 14 bold", bg="light gray")
        lbldni_ruc.place(x=10, y=70)
        self.dni_ruc = ttk.Entry(self.labelframe, font="sans 14 bold")
        self.dni_ruc.place(x=10, y=95, width=220, height=40)
        
        lbldireccion = tk.Label(self.labelframe, text="Direccion: ", font="sans 14 bold", bg="light gray")
        lbldireccion.place(x=10, y=140)
        self.direccion = ttk.Entry(self.labelframe, font="sans 14 bold")
        self.direccion.place(x=10, y=165, width=220, height=40)
        
        lblemail = tk.Label(self.labelframe, text="Correo Electronico: ", font="sans 14 bold", bg="light gray")
        lblemail.place(x=10, y=210)
        self.email = ttk.Entry(self.labelframe, font="sans 14 bold")
        self.email.place(x=10, y=235, width=220, height=40)
        
        lbldeuda = tk.Label(self.labelframe, text="Deuda: ", font="sans 14 bold", bg="light gray")
        lbldeuda.place(x=10, y=280)
        self.deuda = ttk.Entry(self.labelframe, font="sans 14 bold")
        self.deuda.place(x=10, y=305, width=220, height=40)
        
        btn1 = Button(self.labelframe, fg="Black", text="REGISTRAR", font="sans 20 bold", command=self.registrar)
        btn1.place(x=10, y=385, width=220, height=40)
        
        btn2 = Button(self.labelframe, fg="Black", text="EDITAR", font="sans 20 bold", command=self.modificar)
        btn2.place(x=10, y=430, width=220, height=40)
        
        btn3 = Button(self.labelframe, fg="red", text="ELIMINAR", font="sans 20 bold")
        btn3.place(x=10, y=475, width=220, height=40)
        #++++
        treFrame = Frame(self, bg="white")
        treFrame.place(x=280, y=30, width=800, height=560)
        
        scrol_y = ttk.Scrollbar(treFrame)
        scrol_y.pack(side=RIGHT, fill=Y)
        
        scrol_x = ttk.Scrollbar(treFrame, orient=HORIZONTAL)
        scrol_x.pack(side=BOTTOM, fill=X)
        
        self.tre = ttk.Treeview(treFrame, yscrollcommand=scrol_y.set, xscrollcommand=scrol_x.set, height=40,
                                columns=("ID", "Nombre", "Dni_ruc", "Direccion", "Email" ,"Deuda"), show="headings")
        self.tre.pack(expand=True, fill=BOTH)
        
        scrol_y.config(command=self.tre.yview)
        scrol_x.config(command=self.tre.xview)
        
        self.tre.heading("ID", text="ID")
        self.tre.heading("Nombre", text="Nombre")
        self.tre.heading("Dni_ruc", text="Dni_ruc")
        self.tre.heading("Direccion", text="Direccion")
        self.tre.heading("Email", text="Email")
        self.tre.heading("Deuda", text="Deuda")
        
        self.tre.column("ID", width=50, anchor="center")
        self.tre.column("Nombre", width=150, anchor="center")
        self.tre.column("Dni_ruc", width=120, anchor="center")
        self.tre.column("Direccion", width=120, anchor="center")
        self.tre.column("Email", width=200, anchor="center")
        self.tre.column("Deuda", width=200, anchor="center")
        #++++
    def validar_campos(self):
        if not self.nombre.get() or not self.dni_ruc.get() or not self.direccion.get() or not self.email.get() or not self.deuda.get():
            messagebox.showerror("Error", "Todos los campos son requeridos.")
            return False
        return True

    def registrar(self):
        if not self.validar_campos():
            return
        
        nombre = self.nombre.get()
        dni_ruc = self.dni_ruc.get()
        direccion = self.direccion.get()
        email = self.email.get()
        deuda = self.deuda.get()
        
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            cursor.execute("INSERT INTO clientes (nombre, dni_ruc, direccion, email, deuda) VALUES (?, ?, ?, ?, ?)",
                            (nombre, dni_ruc, direccion, email, deuda))
            conn.commit()
            conn.close()
            messagebox.showinfo("Exito", "Cliente registrado correctamente.")
            self.limpiar_treeview()
            self.limpiar_campos()
            self.cargar_registros()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo registrar el cliente: {e}")
            
    def cargar_registros(self):
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM clientes")
            rows = cursor.fetchall()
            for row in rows:
                self.tre.insert("", "end", values=row)
            conn.close()
        except sqlite3.Error as e:
            messagebox.showerror("reysanchez", f"No se pudo cargar los registros: {e}")
            
    def limpiar_treeview(self):
        for item in self.tre.get_children():
            self.tre.delete(item)
            
    def limpiar_campos(self):
        self.nombre.delete(0, END)
        self.dni_ruc.delete(0, END)
        self.direccion.delete(0, END)
        self.email.delete(0, END)
        self.deuda.delete(0, END)
        
    def modificar(self):
        if not self.tre.selection():
            messagebox.showerror("Error","Por favor seleccione un cliente para modificar.")
            return
        
        item = self.tre.selection()[0]
        id_cliente = self.tre.item(item, "values")[0]
        
        nombre_actual = self.tre.item(item, "values")[1]
        dni_ruc_actual = self.tre.item(item, "values")[2]
        direccion_actual = self.tre.item(item, "values")[3]
        email_actual = self.tre.item(item, "values")[4]
        deuda_actual = self.tre.item(item, "values")[5]
        
        top_modificar = Toplevel(self)
        top_modificar.geometry("400x400+400+50")
        top_modificar.config(bg="light gray")
        top_modificar.resizable(False, False)
        top_modificar.transient(self.master)
        top_modificar.grab_set()
        top_modificar.focus_set()
        top_modificar.lift()

        ruta = self.rutas(r"icono.ico")
        top_modificar.iconbitmap(ruta)
        
        tk.Label(top_modificar, text="Nombre", font="sans 14 bold", bg="light gray").grid(row=0, column=0, padx=10, pady=5)
        nombre_nuevo = tk.Entry(top_modificar, font="sans 14 bold")
        nombre_nuevo.insert(0, nombre_actual)
        nombre_nuevo.grid(row=0, column=1, padx=10, pady=5)
        
        tk.Label(top_modificar, text="Dni_ruc", font="sans 14 bold", bg="light gray").grid(row=1, column=0, padx=10, pady=5)
        dni_ruc_nuevo = tk.Entry(top_modificar, font="sans 14 bold")
        dni_ruc_nuevo.insert(0, dni_ruc_actual)
        dni_ruc_nuevo.grid(row=1, column=1, padx=10, pady=5)
        
        tk.Label(top_modificar, text="Direccion", font="sans 14 bold", bg="light gray").grid(row=2, column=0, padx=10, pady=5)
        direccion_nuevo = tk.Entry(top_modificar, font="sans 14 bold")
        direccion_nuevo.insert(0, direccion_actual)
        direccion_nuevo.grid(row=2, column=1, padx=10, pady=5)
        
        tk.Label(top_modificar, text="Email", font="sans 14 bold", bg="light gray").grid(row=3, column=0, padx=10, pady=5)
        email_nuevo = tk.Entry(top_modificar, font="sans 14 bold")
        email_nuevo.insert(0, email_actual)
        email_nuevo.grid(row=3, column=1, padx=10, pady=5)
        
        tk.Label(top_modificar, text="Deuda", font="sans 14 bold", bg="light gray").grid(row=4, column=0, padx=10, pady=5)
        deuda_nuevo = tk.Entry(top_modificar, font="sans 14 bold")
        deuda_nuevo.insert(0, deuda_actual)
        deuda_nuevo.grid(row=4, column=1, padx=10, pady=5)
                
        def guardar_modificaciones():
            nuevo_nombre = nombre_nuevo.get()
            nuevo_dni_ruc = dni_ruc_nuevo.get()
            nuevo_direccion = direccion_nuevo.get()
            nuevo_email = email_nuevo.get()
            nuevo_deuda = deuda_nuevo.get()
            
            try:
                conn = sqlite3.connect(self.db_name)
                cursor = conn.cursor()
                cursor.execute("""UPDATE clientes SET nombre = ?, dni_ruc = ?, direccion = ?, email = ?, deuda = ? WHERE id = ?""",
                            (nuevo_nombre, nuevo_dni_ruc, nuevo_direccion, nuevo_email, nuevo_deuda, id_cliente))
                conn.commit()
                conn.close()
                messagebox.showinfo("Exito", "Cliente modificado correctamente.")
                self.limpiar_treeview()
                self.cargar_registros()
                top_modificar.destroy()
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"No se pudo modificar el cliente: {e}")
                
        btn_guardar = tk.Button(top_modificar, text="Guardar cambios", command=guardar_modificaciones, font="sans 14 bold")
        btn_guardar.grid(row=5, column=0, columnspan=2, pady=20)
        
                
                
        
        
            
            
            
            
        

        
        
        
        
        
        
        
        
        
        