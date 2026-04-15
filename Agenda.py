import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import os
from datetime import datetime

# --- LÓGICA DE DATOS ---
def actualizar_tabla():
    for item in tabla.get_children():
        tabla.delete(item)
    
    mes_sel, q_sel = combo_mes.get(), combo_q.get()
    total_gastos = 0
    ingreso = 0.0
    
    if os.path.exists("mi_historial.txt"):
        with open("mi_historial.txt", "r") as f:
            for linea in f:
                p = linea.strip().split(",")
                if len(p) == 4 and p[0] == mes_sel and p[1] == q_sel:
                    try:
                        monto = float(p[2])
                        if p[3] == "--- INGRESO ---":
                            ingreso = monto
                        else:
                            tabla.insert("", "end", values=(p[3], f"${monto:.2f}"))
                            total_gastos += monto
                    except: continue
    
    saldo = ingreso - total_gastos
    lbl_total.config(text=f"TOTAL GASTOS: ${total_gastos:.2f}")
    lbl_saldo.config(text=f"DISPONIBLE: ${saldo:.2f}", fg="#27ae60" if saldo >= 0 else "#e74c3c")

def registrar_ingreso():
    monto = simpledialog.askstring("Ingreso", "¿Cuánto ganaste esta quincena?")
    if monto:
        try:
            mes, quincena = combo_mes.get(), combo_q.get()
            lineas_restantes = []
            if os.path.exists("mi_historial.txt"):
                with open("mi_historial.txt", "r") as f:
                    for linea in f:
                        p = linea.strip().split(",")
                        if len(p) == 4 and p[0] == mes and p[1] == quincena and p[3] == "--- INGRESO ---":
                            continue
                        lineas_restantes.append(linea)
            
            lineas_restantes.append(f"{mes},{quincena},{float(monto)},--- INGRESO ---\n")
            with open("mi_historial.txt", "w") as f:
                f.writelines(lineas_restantes)
            actualizar_tabla()
        except ValueError: messagebox.showerror("Error", "Monto no válido.")

def registrar_gasto():
    concepto = simpledialog.askstring("Anotar", "Concepto:")
    monto = simpledialog.askstring("Anotar", "Costo:")
    if concepto and monto:
        try:
            mes, quincena = combo_mes.get(), combo_q.get()
            with open("mi_historial.txt", "a") as f:
                f.write(f"{mes},{quincena},{float(monto)},{concepto}\n")
            actualizar_tabla()
        except ValueError: messagebox.showerror("Error", "Costo no válido.")

def editar_gasto():
    seleccion = tabla.selection()
    if not seleccion:
        messagebox.showwarning("Atención", "Selecciona un gasto para editar.")
        return
    item = tabla.item(seleccion)
    ant_concepto = item['values'][0]
    ant_monto = str(item['values'][1]).replace('$', '')
    nuevo_c = simpledialog.askstring("Editar", "Nuevo concepto:", initialvalue=ant_concepto)
    nuevo_m = simpledialog.askstring("Editar", "Nuevo monto:", initialvalue=ant_monto)
    if nuevo_c and nuevo_m:
        try:
            lineas = []
            editado = False
            target = f"{combo_mes.get()},{combo_q.get()},{float(ant_monto)},{ant_concepto}"
            with open("mi_historial.txt", "r") as f:
                for linea in f:
                    if not editado and linea.strip() == target:
                        lineas.append(f"{combo_mes.get()},{combo_q.get()},{float(nuevo_m)},{nuevo_c}\n")
                        editado = True
                    else: lineas.append(linea)
            with open("mi_historial.txt", "w") as f:
                f.writelines(lineas)
            actualizar_tabla()
        except: messagebox.showerror("Error", "Dato no válido.")

def borrar_gasto():
    seleccion = tabla.selection()
    if not seleccion: return
    item = tabla.item(seleccion)
    if messagebox.askyesno("Confirmar", "¿Borrar este registro?"):
        lineas = []
        monto_s = str(item['values'][1]).replace('$', '')
        target = f"{combo_mes.get()},{combo_q.get()},{float(monto_s)},{item['values'][0]}"
        encontrado = False
        with open("mi_historial.txt", "r") as f:
            for linea in f:
                if not encontrado and linea.strip() == target:
                    encontrado = True
                    continue
                lineas.append(linea)
        with open("mi_historial.txt", "w") as f:
            f.writelines(lineas)
        actualizar_tabla()

# --- INTERFAZ ---
root = tk.Tk()
root.title("Mi Libreta Quincenal")
root.geometry("420x620")
root.resizable(False, False)
root.configure(bg="white")
FUENTE = ("Geomanist", 11)

frame_sel = tk.Frame(root, bg="#f1f2f6", pady=10)
frame_sel.pack(fill="x")
meses = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
combo_mes = ttk.Combobox(frame_sel, values=meses, font=FUENTE, width=12, state="readonly")
combo_mes.set(meses[datetime.now().month - 1])
combo_mes.grid(row=0, column=0, padx=15)
combo_q = ttk.Combobox(frame_sel, values=["1ra Quincena", "2da Quincena"], font=FUENTE, width=15, state="readonly")
combo_q.set("1ra Quincena")
combo_q.grid(row=0, column=1)
combo_mes.bind("<<ComboboxSelected>>", lambda e: actualizar_tabla())
combo_q.bind("<<ComboboxSelected>>", lambda e: actualizar_tabla())

lbl_total = tk.Label(root, text="TOTAL GASTOS: $0.00", font=("Geomanist", 14, "bold"), bg="white", fg="#2f3542")
lbl_total.pack(pady=(10,0))
lbl_saldo = tk.Label(root, text="DISPONIBLE: $0.00", font=("Geomanist", 12), bg="white")
lbl_saldo.pack(pady=(0,10))

style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview", font=("Geomanist", 10), rowheight=25)
tabla = ttk.Treeview(root, columns=("Concepto", "Costo"), show="headings", height=11)
tabla.heading("Concepto", text="DESCRIPCIÓN")
tabla.heading("Costo", text="MONTO")
tabla.column("Concepto", width=220)
tabla.column("Costo", width=100, anchor="center")
tabla.pack(padx=20, fill="x")

btn_frame = tk.Frame(root, bg="white")
btn_frame.pack(pady=15)
btn_s = {'font': ("Geomanist", 9, "bold"), 'width': 8, 'fg': 'white', 'relief': 'flat', 'cursor': 'hand2'}
tk.Button(btn_frame, text="Ingreso", command=registrar_ingreso, bg="#3498db", **btn_s).grid(row=0, column=0, padx=3)
tk.Button(btn_frame, text="Añadir", command=registrar_gasto, bg="#2ecc71", **btn_s).grid(row=0, column=1, padx=3)
tk.Button(btn_frame, text="Editar", command=editar_gasto, bg="#f1c40f", **btn_s).grid(row=0, column=2, padx=3)
tk.Button(btn_frame, text="Borrar", command=borrar_gasto, bg="#e74c3c", **btn_s).grid(row=0, column=3, padx=3)

actualizar_tabla()
root.mainloop()
