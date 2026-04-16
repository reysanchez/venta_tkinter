import sqlite3
from tkinter import *
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import datetime
import threading
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
#from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
#from reportlab.pdfbase import pdfmetrics
#from reportlab.pdfbase.ttfonts import TTFont
import sys
import os
from reportlab.lib.utils import ImageReader
from PIL import Image

class Boletas(tk.Frame):
    db_name = "database.db"
    
    def __init__(self, padre):
        super().__init__(padre)
        self.numero_tiket = self.obtener_numero_tiket_actual()
        self.productos_seleccionados = []
        self.widgets()
        self.cargar_productos()
        self.cargar_clientes()
        self.timer_producto = None
        self.timer_cliente = None

    def rutas(self, ruta):
        try:
            rutabase = sys.__MEIPASS
        except Exception:
            rutabase = os.path.abspath(".")
            return os.path.join(rutabase,ruta)
        
    def obtener_numero_tiket_actual(self):
        try:
            conn = sqlite3.connect(self.db_name)
            c = conn.cursor()
            c.execute("SELECT MAX(tiket) FROM boletas")
            last_invoice_number = c.fetchone()[0]
            conn.close()
            return last_invoice_number + 1 if last_invoice_number is not None else 1
        except sqlite3.Error as e:
            print("Error obteniendo el numero de tiket actual:", e)
            return 1
        
    def cargar_clientes(self):
        try:
            conn = sqlite3.connect(self.db_name)
            c = conn.cursor()
            c.execute("SELECT nombre FROM clientes")
            clientes = c.fetchall()
            self.clientes = [cliente[0] for cliente in clientes]
            self.entry_cliente["values"] = self.clientes
            conn.close()
        except sqlite3.Error as e:
            print("Error cargando clientes:", e)
            
    def filtrar_clientes(self, event):
        if self.timer_cliente:
            self.timer_cliente.cancel()
        self.timer_cliente = threading.Timer(0.5, self._filter_clientes)
        self.timer_cliente.start()
        
    def _filter_clientes(self):
        typed = self.entry_cliente.get()
        
        if typed == '':
            data = self.clientes
        else:
            data = [item for item in self.clientes if typed.lower() in item.lower()]
            
        if data:
            self.entry_cliente['values'] = data
            self.entry_cliente.event_generate('<Down>')
        else:
            self.entry_cliente['values'] = ['No se encontraron resultados']
            self.entry_cliente.event_generate('<Down>')
            self.entry_cliente.delete(0, tk.END)
            
    def cargar_productos(self):
        try:
            conn = sqlite3.connect(self.db_name)
            c = conn.cursor()
            c.execute("SELECT articulo FROM articulos")
            self.products = [product[0] for product in c.fetchall()]
            self.entry_producto["values"] = self.products
            conn.close()
        except sqlite3.Error as e:
            print("Error cargando productos:", e)
            
    def filtrar_productos(self, event):
        if self.timer_producto:
            self.timer_producto.cancel()
        self.timer_producto = threading.Timer(1, self._filter_products)
        self.timer_producto.start()
        
    def _filter_products(self):
        typed = self.entry_producto.get()
        
        if typed == '':
            data = self.products
        else:
            data = [item for item in self.products if typed.lower() in item.lower()]
            
        if data:
            self.entry_producto['values'] = data
            self.entry_producto.event_generate('<Down>')
            
        else:
            self.entry_producto['values'] = ['No se encontraron resultados']
            self.entry_producto.event_generate('<Down>')           
            self.entry_producto.delete(0, tk.END)
            
    def agregar_articulo(self):
        cliente = self.entry_cliente.get()
        producto = self.entry_producto.get()
        cantidad = self.entry_cantidad.get()
        descuento = self.entry_descuento.get()
        
        if not cliente:
            messagebox.showerror("reysanchez", "Seleccione un cliente.")
            return
        if not producto:
            messagebox.showerror("reysanchez", "Seleccione un producto.")
            return 
        if not cantidad:
            messagebox.showerror("reysanchez", "Ingrese una cantidad valida.")
            return
        if not descuento:
            messagebox.showerror("reysanchez", "Este campo no debe estar vacio.")
            return
            
        cantidad = float(cantidad)
        descuento = float(descuento)
        
        try:
            conn = sqlite3.connect(self.db_name)
            c = conn.cursor()
            c.execute("SELECT precio, costo, stock FROM articulos WHERE articulo=?", (producto,)) 
            resultado = c.fetchone()
            
            if resultado is None:
                messagebox.showerror("reysanchez", "Producto no encontrado.")
                return
            
            precio, costo, stock = resultado
            
            if cantidad > stock:
                messagebox.showerror("reysanchez", f"Stock insuficiente. Solo hay {stock} unidades disponibles.")
                return

            total = (precio - descuento) * cantidad
            total_cop = "{:,.2f}".format(total)
            utilidad = total - (costo * cantidad)
            self.tre.insert("", "end", values=(self.numero_tiket, cliente, producto, "{:,.2f}".format(precio), cantidad, "{:,.2f}".format(descuento), total_cop, utilidad))
            self.productos_seleccionados.append((self.numero_tiket, cliente, producto, precio, cantidad, descuento, total_cop, costo, utilidad))
            
            conn.close()
            
            self.entry_producto.set('')
            self.entry_cantidad.delete(0, 'end')
            self.entry_descuento.delete(0, 'end')
            
        except sqlite3.Error as e:
            print("Error al abregar articulo", e)
            
        self.calcular_precio_total()
        
    def calcular_precio_total(self):
        total_pagar = sum(float(str(self.tre.item(item)["values"][6]).replace(" ","")) for item in self.tre.get_children())
        total_pagar_cop = "{:,.2f}".format(total_pagar)
        self.label_precio_total.config(text=f"Precio a Pagar: S/. {total_pagar_cop}")
        
    def actualizar_stock(self, event=None):
        producto_seleccionado = self.entry_producto.get()
        
        try:
            conn = sqlite3.connect(self.db_name)
            c = conn.cursor()
            c.execute("SELECT stock FROM articulos WHERE articulo=?", (producto_seleccionado,))
            stock = c.fetchone()[0]
            stock = round(float(stock), 6)
            conn.close()
            
            self.label_stock.config(text=f"Stock: {stock}")
        except sqlite3.Error as e:
            print("Error al obtener el stock del producto: ", e)
            
    def realizar_pago(self):
        if not self.tre.get_children():
            messagebox.showerror("reysanchez", "No hay productos seleccionados para realizar el pago.")
            
        total_boleta = sum(float(item[6].replace(" ", "").replace(",", "")) for item in self.productos_seleccionados) 
        
        total_formateado = "{:,.2f}".format(total_boleta) 
        
        ventana_pago = tk.Toplevel(self)
        ventana_pago.geometry("400x400+450+80")
        ventana_pago.config(bg="light gray")
        ventana_pago.resizable(False, False)
        ventana_pago.transient(self.master)
        ventana_pago.grab_set()
        ventana_pago.focus_set()
        ventana_pago.lift()

        ruta = self.rutas(r"icono.ico")
        ventana_pago.iconbitmap(ruta)
        
        label_titulo = tk.Label(ventana_pago, text="Realizar Pago", font="sans 30 bold", bg="light gray")
        label_titulo.place(x=70, y=10)
        
        label_total = tk.Label(ventana_pago, text=f"Total a pagar: {total_formateado}", font="sans 14 bold", bg="light gray")
        label_total.place(x=80, y=100)
        
        label_monto = tk.Label(ventana_pago, text="ingrese el monto pagado:", font="sans 14 bold", bg="light gray")
        label_monto.place(x=80, y=160)
        
        entry_monto = ttk.Entry(ventana_pago, font="sans 14 bold")
        entry_monto.place(x=80, y=210, width=240, height=40)
        
        button_confirmar_pago = tk.Button(ventana_pago, text="CONFIRMAR PAGO", font="sans 14 bold", command=lambda: self.procesar_pago(entry_monto.get(), ventana_pago, total_boleta))
        button_confirmar_pago.place(x=80, y=270, width=240, height=40)
        
    def procesar_pago(self, cantidad_pagada, ventana_pago, total_boleta):
        cantidad_pagada = float(cantidad_pagada)
        cliente = self.entry_cliente.get()
        
        if cantidad_pagada < total_boleta:
            messagebox.showerror("reysanchez","La cantidad pagada es insuficiente.")
            return
        
        cambio = cantidad_pagada - total_boleta
        
        total_formateado = "{:,.2f}".format(total_boleta)
        
        mensaje = f"Total: {total_formateado} \nCantidad pagada: {cantidad_pagada:,.2f} \nCambio: {cambio:,.2f} "
        messagebox.showinfo("reysanchez", mensaje)
        
        try:
            conn = sqlite3.connect(self.db_name)
            c = conn.cursor()
            
            fecha_actual = datetime.datetime.now().strftime("%Y-%m-%d")
            
            for item in self.productos_seleccionados:
                tiket, cliente, producto, precio, cantidad, descuento, total, costo, utilidad = item
                c.execute("INSERT INTO boletas (tiket, cliente, articulo, precio, cantidad, descuento, total, costo, fecha, utilidad) VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (tiket, cliente, producto, precio, cantidad, descuento, total.replace(" ", "").replace(",", ""), costo * cantidad, fecha_actual, utilidad))
                        
                c.execute("UPDATE articulos SET stock = stock - ? WHERE articulo = ?", (cantidad, producto))
                
            conn.commit()
            
            self.generar_tiket_pdf(total_boleta, cliente)
            
        except sqlite3.Error as e:
            messagebox.showerror("reysanchez", f"Error al registrar la boleta: {e}")
            
        self.numero_tiket += 1
        self.label_numero_tiket.config(text=str(self.numero_tiket))
            
        self.productos_seleccionados = []
        self.limpiar_campos()
            
        ventana_pago.destroy()
        
    def limpiar_campos(self):
        for item in self.tre.get_children():
            self.tre.delete(item)
        self.label_precio_total.config(text="Precio a pagar: S/. 0 ")
        
        self.entry_producto.set('')
        self.entry_cantidad.delete(0, 'end')
        
    def limpiar_lista(self):
        self.tre.delete(*self.tre.get_children())
        self.productos_seleccionados.clear()
        self.calcular_precio_total()
        
    def eliminar_articulo(self):
        item_seleccionado = self.tre.selection()
        if not item_seleccionado:
            messagebox.showerror("reysanchez", "No hay ningun articulo seleccionado")
            return
        
        item_id = item_seleccionado[0]
        valores_item = self.tre.item(item_id)["values"]
        tiket, cliente, articulo, precio, cantidad, descuento, total, utilidad = valores_item
        
        self.tre.delete(item_id)
        
        self.productos_seleccionados = [producto for producto in self.productos_seleccionados if producto[2] != articulo]
        
        self.calcular_precio_total()
        
    def editar_articulo(self):
        selected_item = self.tre.selection()
        if not selected_item:
            messagebox.showerror("reysanchez", "Seleccione un articulo para editar")
            return
        
        item_values = self.tre.item(selected_item[0], 'values')
        if not item_values:
            return
        
        current_producto = item_values[2]
        current_cantidad = item_values[4]
        
        new_cantidad = simpledialog.askfloat("reysanchez", "ingrese la nueva cantidad:", initialvalue=current_cantidad)
        
        if new_cantidad is not None:
            try:
                conn = sqlite3.connect(self.db_name)
                c = conn.cursor()
                c.execute("SELECT precio, costo, stock FROM articulos WHERE articulo=?", (current_producto,))
                resultado = c.fetchone()
                
                if resultado is None:
                    messagebox.showerror("reysanchez", "Producto no encontrado")
                    
                precio, costo, stock = resultado
                descuento = float(item_values[5])
                
                if new_cantidad > stock:
                    messagebox.showerror("reysanchez", f"Stock insuficiente. Solo hay {stock} unidades disponibles")
                    return
                
                total = (precio -descuento) * new_cantidad
                total_cop = "{:,.2f}".format(total)
                new_utilidad = total - (costo * new_cantidad)
                
                self.tre.item(selected_item[0], values=(self.numero_tiket, self.entry_cliente.get(), current_producto, "{:,.2f} ".format(precio), "{:,.2f} ".format(new_cantidad), "{:,.2f} ".format(descuento), total_cop, "{:,.2f} ".format(new_utilidad)))
                
                for idx, producto in enumerate(self.productos_seleccionados):
                    if producto[2] == current_producto:
                        self.productos_seleccionados[idx] = (self.numero_tiket, self.entry_cliente.get(), current_producto, precio, new_cantidad,descuento, total_cop, costo, new_utilidad)    
                        break
                    
                conn.close()
                
                self.calcular_precio_total()
            except sqlite3.Error as e:
                print("Error al editar el articulo: ", e)
                
    def ver_boletas_realizadas(self):
        try:
            conn = sqlite3.connect(self.db_name)
            c = conn.cursor()
            c.execute("SELECT * FROM boletas")
            boletas = c.fetchall()
            conn.close()
            
            ventana_boletas = tk.Toplevel(self)
            ventana_boletas.geometry("1100x650+120+20")
            ventana_boletas.config(bg="light gray")
            ventana_boletas.resizable(False, False)
            ventana_boletas.transient(self.master)
            ventana_boletas.grab_set()
            ventana_boletas.focus_set()
            ventana_boletas.lift()

            ruta = self.rutas(r"icono.ico")
            ventana_boletas.iconbitmap(ruta)

            def filtrar_boletas():
                tiket_a_buscar = entry_tiket.get()
                cliente_a_buscar = entry_cliente.get()
                for item in tree.get_children():
                    tree.delete(item)
                    
                boletas_filtradas = [
                    boleta for boleta in boletas
                    if (str(boleta[0])== tiket_a_buscar or not tiket_a_buscar) and
                    (boleta[1].lower() == cliente_a_buscar.lower() or not cliente_a_buscar)                    
                ]
                
                for boleta in boletas_filtradas:
                    boleta = list(boleta)
                    boleta[3] = "{:,.2f}".format(boleta[3])
                    boleta[4] = "{:,.2f}".format(boleta[4])
                    boleta[5] = "{:,.2f}".format(boleta[5])
                    boleta[6] = "{:,.2f}".format(boleta[6])
                    boleta[7] = datetime.datetime.strptime(boleta[7], "%Y-%m-%d").strftime("%d-%m-%Y")
                    tree.insert("", "end", values=boleta)
                    
            label_boletas_realizadas = tk.Label(ventana_boletas, text="Notas Realizadas", font="sans 26 bold", bg="light gray")
            label_boletas_realizadas.place(x=350, y=20)
            
            filtro_frame = tk.Frame(ventana_boletas, bg="light gray")
            filtro_frame.place(x=20, y=60, width=1060, height=60)
            
            label_tiket = tk.Label(filtro_frame, text="Numero de tiket", bg="light gray", font="sans 14 bold")
            label_tiket.place(x=10, y=15)
            
            entry_tiket = ttk.Entry(filtro_frame, font="sans 14 bold")
            entry_tiket.place(x=200, y=10, width=200, height=40)
            
            label_cliente = tk.Label(filtro_frame, text="Cliente", bg="light gray", font="sans 14 bold")
            label_cliente.place(x=540, y=15)
            
            entry_cliente = ttk.Entry(filtro_frame, font="sans 14 bold")
            entry_cliente.place(x=620, y=10, width=200, height=40)
            
            btn_filtrar = tk.Button(filtro_frame, text="FILTRAR", font="sans 14 bold", command=filtrar_boletas)
            btn_filtrar.place(x=840, y=10)
            
            tree_frame = tk.Frame(ventana_boletas, bg="white")
            tree_frame.place(x=20, y=130, width=1060, height=500)
            
            scrol_y = ttk.Scrollbar(tree_frame)
            scrol_y.pack(side=RIGHT,fill=Y)
            
            scrol_x = ttk.Scrollbar(tree_frame, orient=HORIZONTAL)            
            scrol_x.pack(side=BOTTOM,fill=X)
            
            tree = ttk.Treeview(tree_frame, columns=("Tiket", "Cliente", "Producto", "Precio", "Cantidad", "Descuento", "Total", "Fecha"), show="headings")
            tree.pack(expand=True, fill=BOTH)
            
            scrol_y.config(command=tree.yview)
            scrol_x.config(command=tree.xview)
            
            tree.heading("Tiket", text="Tiket")
            tree.heading("Cliente", text="Cliente")
            tree.heading("Producto", text="Producto")
            tree.heading("Precio", text="Precio")
            tree.heading("Cantidad", text="Cantidad")
            tree.heading("Descuento", text="Descuento")
            tree.heading("Total", text="Total")
            tree.heading("Fecha", text="Fecha")
            
            tree.column("Tiket", width=60, anchor="center")
            tree.column("Cliente", width=120, anchor="center")
            tree.column("Producto", width=120, anchor="center")
            tree.column("Precio", width=80, anchor="center")
            tree.column("Cantidad", width=80, anchor="center")
            tree.column("Descuento", width=40, anchor="center")
            tree.column("Total", width=80, anchor="center")
            tree.column("Fecha", width=80, anchor="center")
            
            for boleta in boletas:
                boleta = list(boleta)
                boleta[3] = "{:,.2f}".format(boleta[3])
                boleta[4] = "{:,.2f}".format(boleta[4])
                boleta[5] = "{:,.2f}".format(boleta[5])
                boleta[6] = "{:,.2f}".format(boleta[6])
                boleta[7] = datetime.datetime.strptime(boleta[7], "%Y-%m-%d").strftime("%d-%m-%Y")
                tree.insert("", "end", values=boleta)
                
        except sqlite3.Error as e:
            messagebox.showerror("reysanchez", "Error al obtener las boletas:", e)

    def generar_tiket_pdf(self, total_boleta, cliente):
        ruta_icono = self.rutas("icono.ico")
        logo_reader = None
        try:
            if ruta_icono and os.path.exists(ruta_icono):
                pil_img = Image.open(ruta_icono).convert("RGBA")  
                logo_reader = ImageReader(pil_img)
        except Exception:
            logo_reader = None

        if logo_reader:
            original_canvas_class = canvas.Canvas
            def Canvas_with_logo(*args, **kwargs):
                cobj = original_canvas_class(*args, **kwargs)
                try:
                    cobj.drawImage(logo_reader, 50, 730, width=50, height=50, mask='auto')
                except Exception:
                    pass
                return cobj
            canvas.Canvas = Canvas_with_logo
            
        try:
            if not os.path.exists("facturas"):
                os.makedirs("facturas")
                
            tiket_path = f"facturas/Tiket_{self.numero_tiket}.pdf"
            c = canvas.Canvas(tiket_path, pagesize=letter)
            
            empresa_nombre = "Venta de Articulos Ferreteros"
            empresa_direccion = "Prolongacion San Martin # 327 Chancay-Huaral-Peru"
            empresa_telefono = "935428120"
            empresa_email = "empresareysanchez@gmail.com"
                        
            c.setFont("Helvetica-Bold", 18)
            c.setFillColor(colors.darkblue)
            c.drawCentredString(250, 750, "FERRETERIA REYSANCHEZ")
            
            c.setFont("Helvetica-Bold", 14)
            c.setFillColor(colors.black)            
            c.drawCentredString(500, 750, "NOTA DE VENTA")
            
            c.setFont("Helvetica-Bold", 12)
            c.setFillColor(colors.black)
            c.drawCentredString(500, 730, "RUC:10200804371")
            
            c.setFont("Helvetica", 12)
            c.drawString(500, 710, f"N°: {self.numero_tiket}")
            
            c.setFillColor(colors.black)
            c.setFont("Helvetica", 12)
            c.drawString(50, 710, f"{empresa_nombre}")
            c.drawString(50, 690, f"Direccion: {empresa_direccion}")
            c.drawString(50, 670, f"Telefono, Whatsapp, Yape: {empresa_telefono}")
            c.drawString(50, 650, f"Email: {empresa_email}")
            c.drawString(400, 650, f"Fecha de Emision: {datetime.datetime.now().strftime("%d-%m-%y")}")
                        
            c.setLineWidth(0.5)
            c.setStrokeColor(colors.gray)
            c.line(50, 620, 550, 620)
            
            c.drawString(50, 600, "Formato de Pago: Contado")            
            c.drawString(50, 580, f"Cliente: {cliente}")
            c.drawString(50, 560, "Lugar de entrega: Prolongacion San Martin # 327")
            
            y_offset = 500
            c.setFont("Helvetica-Bold", 12)
            c.drawString(50, y_offset, "Num.")
            c.drawString(100, y_offset, "Producto")
            c.drawString(350, y_offset, "Precio")
            c.drawString(400, y_offset, "Cantidad")
            c.drawString(460, y_offset, "Descuento")
            c.drawString(530, y_offset, "Total")
            
            c.line(50, y_offset - 10, 550, y_offset - 10)
            y_offset -= 30
            c.setFont("Helvetica", 12)
            for item in self.productos_seleccionados:
                tiket, cliente, producto, precio, cantidad, descuento, total, costo, utilidad = item
                try:
                    contador += 1
                except NameError:
                    contador = 1
                c.drawString(50, y_offset, str(contador))
                c.drawString(80, y_offset, producto)
                c.drawString(350, y_offset, "S/. {:,.2f}".format(precio))
                c.drawString(410, y_offset, str("{:,.2f}".format(cantidad)))
                c.drawString(460, y_offset, "S/. {:,.2f}".format(descuento))
                c.drawString(530, y_offset, total)
                y_offset -= 20
                
            c.line(50, y_offset, 550, y_offset)
            y_offset -= 20
            
            c.setFont("Helvetica-Bold", 14)
            c.setFillColor(colors.black)
            c.drawString(400, y_offset, f"Total a pagar: S/. {total_boleta:,.2f}")
            c.setFillColor(colors.black)
            c.setFont("Helvetica", 12)
            
            y_offset -= 20
            c.line(50, y_offset, 550, y_offset)
            
            c.setFont("Helvetica-Bold", 16)
            c.drawString(150, y_offset -60, "Gracias por su compra, vuelve pronto!")
            
            y_offset -= 100
            c.setFont("Helvetica", 10)            
            c.drawString(50, y_offset - 20, "1. Los productos comprados no tienen devolucion.")
            c.drawString(50, y_offset - 40, "2. Conserve este comprobante")
            
            c.save()
            
            messagebox.showinfo("reysanchez", f"Se ha generado el tiket en: {tiket_path}")
            
            os.startfile(os.path.abspath(tiket_path))
            
        except Exception as e:
            messagebox.showerror("reysanchez", f"No se pudo generar el tiket: (e)")

    def widgets(self):
        label_boleta = tk.Label(self)
        label_boleta.config(text="NOTA DE VENTA", font="sans 12 bold", bg="light gray", fg="green")                        
        label_boleta.place(x=455, y=5)
        
        labelframe = tk.LabelFrame(self, font="sans 12 bold", bg="light gray")
        labelframe.place(x=25, y=30, width=1045, height=180)
        
        label_cliente = tk.Label(labelframe, text="Cliente: ", font="sans 14 bold", bg="light gray")
        label_cliente.place(x=10, y=11)
        self.entry_cliente = ttk.Combobox(labelframe, font="sans 14 bold")
        self.entry_cliente.place(x=120, y=8, width=260, height=40)
        self.entry_cliente.bind('<KeyRelease>', self.filtrar_clientes)
        
        label_producto = tk.Label(labelframe, text="Producto: ", font="sans 14 bold", bg="light gray")
        label_producto.place(x=10, y=70)
        self.entry_producto = ttk.Combobox(labelframe, font="sans 14 bold")
        self.entry_producto.place(x=120, y=66, width=260, height=40)
        self.entry_producto.bind('<KeyRelease>', self.filtrar_productos)
        
        label_cantidad = tk.Label(labelframe, text="Cantidad: ", font="sans 14 bold", bg="light gray")
        label_cantidad.place(x=500, y=11)
        self.entry_cantidad = ttk.Entry(labelframe, font="sans 14 bold")
        self.entry_cantidad.place(x=610, y=8, width=100, height=40)
        
        label_descuento = tk.Label(labelframe)
        label_descuento.config(text="Descuento: ", font="sans 14 bold", bg="light gray")
        label_descuento.place(x=500, y=70)
        self.entry_descuento = ttk.Entry(labelframe, font="sans 14 bold")
        self.entry_descuento.config(font="sans 14 bold")
        self.entry_descuento.place(x=610, y=70, width=100, height=40)
        
        self.label_stock = tk.Label(labelframe, text="Stock: ", font="sans 14 bold", bg="light gray")
        self.label_stock.place(x=750, y=70)
        self.entry_producto.bind("<<ComboboxSelected>>", self.actualizar_stock)
        
        label_tiket = tk.Label(labelframe, text="Numero de Tiket:", font="sans 14 bold", bg="light gray")
        label_tiket.place(x=750, y=11)
        
        self.label_numero_tiket = tk.Label(labelframe, text=f"{self.numero_tiket}", font="sans 14 bold", bg="light gray")
        self.label_numero_tiket.place(x=950, y=11)
        
        boton_agregar = tk.Button(labelframe, text="AGREGAR ARTICULO", font="sans 14 bold", command=self.agregar_articulo)
        boton_agregar.place(x=90, y=120, width=200, height=40)
        
        boton_eliminar = tk.Button(labelframe, text="ELIMINAR ARTICULO", font="sans 14 bold", command=self.eliminar_articulo )
        boton_eliminar.place(x=310, y=120, width=200, height=40)
        
        boton_editar = tk.Button(labelframe, text="EDITAR ARTICULO", font="sans 14 bold", command=self.editar_articulo )
        boton_editar.place(x=530, y=120, width=200, height=40)
        
        boton_limpiar = tk.Button(labelframe, text="LIMPIAR LISTA", font="sans 14 bold", command=self.limpiar_lista)
        boton_limpiar.place(x=750, y=120, width=200, height=40)
        
        treFrame = tk.Frame(self, bg="white")
        treFrame.place(x=55, y=220, width=980, height=300)
        
        scrol_y = ttk.Scrollbar(treFrame)
        scrol_y.pack(side=RIGHT, fill=Y)
        
        scrol_X = ttk.Scrollbar(treFrame, orient=HORIZONTAL)
        scrol_X.pack(side=BOTTOM, fill=X)
        
        self.tre = ttk.Treeview(treFrame, yscrollcommand=scrol_y.set,xscrollcommand=scrol_X.set, height=40, columns=("Tiket", "Cliente", "Producto", "Precio", "Cantidad", "Descuento", "Total"), show="headings")
        self.tre.pack(expand=True, fill=BOTH)
        
        scrol_y.config(command=self.tre.yview)
        scrol_X.config(command=self.tre.xview)
        
        self.tre.heading("Tiket", text="Tiket")
        self.tre.heading("Cliente", text="Cliente")
        self.tre.heading("Producto", text="Producto")
        self.tre.heading("Precio", text="Precio")
        self.tre.heading("Cantidad", text="Cantidad")
        self.tre.heading("Descuento", text="Descuento")
        self.tre.heading("Total", text="Total")
        
        self.tre.column("Tiket", width=70, anchor="center")
        self.tre.column("Cliente", width=265, anchor="center")
        self.tre.column("Producto", width=265, anchor="center")
        self.tre.column("Precio", width=90, anchor="center")
        self.tre.column("Cantidad", width=90, anchor="center")
        self.tre.column("Descuento", width=90, anchor="center")
        self.tre.column("Total", width=90, anchor="center")
        
        self.label_precio_total = tk.Label(self, text="Precio a Pagar: S/. 0", font="sans 18 bold", bg="light gray")
        self.label_precio_total.place(x=680, y=550)
        
        boton_pagar = tk.Button(self)
        boton_pagar.config(text="PAGAR", font="sans 14 bold", command=self.realizar_pago)
        boton_pagar.place(x=70, y=550, width=180, height=40)
        
        boton_ver_boletas = tk.Button(self)
        boton_ver_boletas.config(text="VER NOTAS REALIZADAS", font="sans 14 bold",command=self.ver_boletas_realizadas)
        boton_ver_boletas.place(x=290, y=550, width=280, height=40)