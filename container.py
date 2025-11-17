from tkinter import *
import tkinter as tk
from boletas import Boletas
from inventario import Inventario
from clientes import Clientes
from proveedor import Proveedor
from reporte import Reporte
import sys
import os

class Container(tk.Frame):
    def __init__(self, padre, controlador):
        super().__init__(padre)
        self.controlador = controlador
        self.pack()
        self.place(x=0, y=0,width=1100, height=650)
        self.widgets()
        self.frames = {}
        self.buttons = []
        for i in (Boletas, Inventario, Clientes, Proveedor, Reporte):
            frame = i(self)
            self.frames[i] = frame
            frame.pack()
            frame.config(bg="light gray", highlightbackground="gray", highlightthickness=1)
            frame.place(x=0, y=40, width=1100, height=610)
        self.show_frames(Boletas)
        
    def show_frames(self, container):
        frame = self.frames[container]
        frame.tkraise()
        
    def boletas(self):
        self.show_frames(Boletas)
        
    def inventario(self):
        self.show_frames(Inventario)
        
    def clientes(self):
        self.show_frames(Clientes)
            
    def proveedor(self):
        self.show_frames(Proveedor)
        
    def reporte(self):
        self.show_frames(Reporte)
        
    def widgets(self):
        frame2 = tk.Frame(self)
        frame2.place(x=0, y=0, width=1100, height=40)
        
        self.btn_boletas = Button(frame2)
        self.btn_boletas.config(fg="black", text="NOTA DE VENTA", font="sans 11 bold", command=self.boletas)
        self.btn_boletas.grid(row=0, column=1, padx=55)
        
        self.btn_inventario = Button(frame2)
        self.btn_inventario.config(fg="black", text="PRODUCTOS", font="sans 11 bold", command=self.inventario)
        self.btn_inventario.grid(row=0, column=5, padx=55)
        
        self.btn_clientes = Button(frame2)
        self.btn_clientes.config(fg="black", text="CLIENTES", font="sans 11 bold", command=self.clientes)
        self.btn_clientes.grid(row=0, column=6, padx=55)

        self.btn_proveedor = Button(frame2)
        self.btn_proveedor.config(fg="black", text="PROVEEDOR", font="sans 11 bold", command=self.proveedor)
        self.btn_proveedor.grid(row=0, column=7, padx=55)
        
        self.btn_reporte = Button(frame2)
        self.btn_reporte.config(fg="black", text="REPORTE", font="sans 11 bold", command=self.reporte)
        self.btn_reporte.grid(row=0, column=9, padx=55)

        self.buttons = [self.btn_boletas, self.btn_inventario, self.btn_clientes, self.btn_proveedor, self.btn_reporte ]
            
    
            
    
    