import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from math import isclose
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Constante de Coulomb
K = 9e9  # N·m²/C²

# --- UTILIDADES DE CONVERSIÓN ---
def convertir_carga_a_coulomb(q_valor, unidad_q):
    """Convierte q desde unidad seleccionada a Coulombios."""
    unidad_q = unidad_q.strip()
    if unidad_q == "C":
        return q_valor
    elif unidad_q == "mC":
        return q_valor * 1e-3
    elif unidad_q == "µC" or unidad_q == "uC":
        return q_valor * 1e-6
    elif unidad_q == "nC":
        return q_valor * 1e-9
    else:
        raise ValueError("Unidad de carga no soportada")

def convertir_distancia_a_metros(valor, unidad_dist):
    """Convierte distancia desde unidad seleccionada a metros."""
    unidad_dist = unidad_dist.strip()
    if unidad_dist == "m":
        return valor
    elif unidad_dist == "cm":
        return valor / 100.0
    elif unidad_dist == "mm":
        return valor / 1000.0
    else:
        raise ValueError("Unidad de distancia no soportada")

def formato_cientifico(x):
    return f"{x:.6g}"

# --- FUNCIONES PRINCIPALES ---
def calcular_potencial():
    pasos_txt.configure(state="normal")
    pasos_txt.delete("1.0", tk.END)  # limpiar pasos
    fig.clf()  # limpiar figura para redibujar
    try:
        # Leer entradas
        q_valor = float(entry_q.get())
        unidad_q = combo_unidades_q.get()
        R_val = float(entry_R.get())
        unidad_R = combo_unidades_R.get()
        r_val = float(entry_r.get())
        unidad_r = combo_unidades_r.get()

        # Mostrar entradas en pasos
        pasos_txt.insert(tk.END, "Entradas:\n")
        pasos_txt.insert(tk.END, f"  q = {q_valor} {unidad_q}\n")
        pasos_txt.insert(tk.END, f"  R = {R_val} {unidad_R}\n")
        pasos_txt.insert(tk.END, f"  r = {r_val} {unidad_r}\n\n")

        # Conversión de unidades
        q = convertir_carga_a_coulomb(q_valor, unidad_q)
        R = convertir_distancia_a_metros(R_val, unidad_R)
        r = convertir_distancia_a_metros(r_val, unidad_r)

        pasos_txt.insert(tk.END, "Conversión a unidades SI:\n")
        pasos_txt.insert(tk.END, f"  q = {formato_cientifico(q)} C\n")
        pasos_txt.insert(tk.END, f"  R = {formato_cientifico(R)} m\n")
        pasos_txt.insert(tk.END, f"  r = {formato_cientifico(r)} m\n\n")

        # Validaciones sencillas
        if R <= 0:
            raise ValueError("El radio R debe ser mayor que 0.")
        if r < 0:
            raise ValueError("La distancia r no puede ser negativa.")

        # Cálculo del potencial y selección de fórmula
        if r <= R or isclose(r, R):
            V = K * q / R
            region = "dentro de la esfera (r ≤ R)"
            formula = "V = k * q / R"
            pasos_txt.insert(tk.END, "Se aplica la fórmula para punto dentro de la esfera:\n")
        else:
            V = K * q / r
            region = "fuera de la esfera (r > R)"
            formula = "V = k * q / r"
            pasos_txt.insert(tk.END, "Se aplica la fórmula para punto fuera de la esfera:\n")

        pasos_txt.insert(tk.END, f"  Fórmula usada: {formula}\n")
        pasos_txt.insert(tk.END, f"  Sustituyendo: k = {K:.3e}, q = {formato_cientifico(q)}, R = {formato_cientifico(R)}, r = {formato_cientifico(r)}\n")
        pasos_txt.insert(tk.END, f"\nResultado:\n  Punto: {region}\n  Potencial V = {V:.6g} V\n")

        # Mostrar resultado resumido en la etiqueta
        resultado_var.set(f"{V:.6g} V    —  {region}")

        # --- GRAFICA ---
        # Crear un rango de distancias para graficar: desde pequeño >0 hasta un rango razonable
        # Elegimos max_range como el mayor entre 2*R y r*1.5 (con un mínimo)
        max_range = max(2 * R, r * 1.5, R + 0.1)
        r_plot = np.linspace(max(1e-6, R * 0.001), max_range, 600)

        V_plot = np.where(r_plot <= R, K * q / R, K * q / r_plot)

        ax = fig.add_subplot(111)
        ax.plot(r_plot, V_plot, linewidth=2)
        ax.set_xlabel("Distancia desde el centro (m)")
        ax.set_ylabel("Potencial V (V)")
        ax.set_title("Potencial eléctrico vs distancia")
        ax.grid(True)

        # Marcar R con línea vertical y el punto r seleccionado
        ax.axvline(R, color="gray", linestyle="--", linewidth=1)
        ax.text(R, ax.get_ylim()[1]*0.85, f" R = {formato_cientifico(R)} m", rotation=90, va="top", ha="right")

        # Marcar punto (r, V(r))
        V_point = K * q / R if r <= R or isclose(r,R) else K * q / r
        ax.plot([r], [V_point], marker="o", markersize=6)
        ax.annotate(f"r = {formato_cientifico(r)} m\nV = {formato_cientifico(V_point)} V",
                    xy=(r, V_point), xytext=(10, -40), textcoords="offset points",
                    arrowprops=dict(arrowstyle="->", lw=0.8), bbox=dict(boxstyle="round,pad=0.3", fc="w"))

        canvas.draw()

    except ValueError as e:
        messagebox.showerror("Error", f"Entrada inválida: {e}")
        resultado_var.set("Error en las entradas")
    finally:
        pasos_txt.configure(state="disabled")


# --- INTERFAZ GRAFICA (Tkinter) ---
root = tk.Tk()
root.title("Potencial Eléctrico de una Esfera (con GUI)")
root.geometry("900x650")
root.config(bg="#f3f6fa")

# Marco superior de entradas
frame_top = tk.Frame(root, bg="#f3f6fa")
frame_top.pack(side="top", fill="x", padx=10, pady=8)

# Carga
frame_q = tk.LabelFrame(frame_top, text="Carga (q)", bg="#f3f6fa", padx=8, pady=6)
frame_q.pack(side="left", padx=6)
tk.Label(frame_q, text="Valor:", bg="#f3f6fa").grid(row=0, column=0, sticky="w")
entry_q = tk.Entry(frame_q, width=12)
entry_q.grid(row=0, column=1, padx=4)
combo_unidades_q = ttk.Combobox(frame_q, values=["C", "mC", "µC", "nC"], width=6, state="readonly")
combo_unidades_q.grid(row=0, column=2, padx=4)
combo_unidades_q.set("nC")

# Radio
frame_R = tk.LabelFrame(frame_top, text="Radio (R)", bg="#f3f6fa", padx=8, pady=6)
frame_R.pack(side="left", padx=6)
tk.Label(frame_R, text="Valor:", bg="#f3f6fa").grid(row=0, column=0, sticky="w")
entry_R = tk.Entry(frame_R, width=10)
entry_R.grid(row=0, column=1, padx=4)
combo_unidades_R = ttk.Combobox(frame_R, values=["m", "cm", "mm"], width=6, state="readonly")
combo_unidades_R.grid(row=0, column=2, padx=4)
combo_unidades_R.set("cm")

# Distancia
frame_r = tk.LabelFrame(frame_top, text="Distancia (r)", bg="#f3f6fa", padx=8, pady=6)
frame_r.pack(side="left", padx=6)
tk.Label(frame_r, text="Valor:", bg="#f3f6fa").grid(row=0, column=0, sticky="w")
entry_r = tk.Entry(frame_r, width=10)
entry_r.grid(row=0, column=1, padx=4)
combo_unidades_r = ttk.Combobox(frame_r, values=["m", "cm", "mm"], width=6, state="readonly")
combo_unidades_r.grid(row=0, column=2, padx=4)
combo_unidades_r.set("cm")

# Botones
frame_buttons = tk.Frame(frame_top, bg="#f3f6fa")
frame_buttons.pack(side="left", padx=8)
btn_calc = tk.Button(frame_buttons, text="Calcular", command=calcular_potencial, bg="#4a90e2", fg="white", width=12)
btn_calc.pack(pady=4)
def limpiar_todo():
    entry_q.delete(0, tk.END)
    entry_R.delete(0, tk.END)
    entry_r.delete(0, tk.END)
    resultado_var.set("")
    pasos_txt.configure(state="normal")
    pasos_txt.delete("1.0", tk.END)
    pasos_txt.configure(state="disabled")
    fig.clf()
    canvas.draw()
btn_clear = tk.Button(frame_buttons, text="Limpiar", command=limpiar_todo, width=12)
btn_clear.pack(pady=4)

# Resultado resumido
resultado_var = tk.StringVar()
resultado_label = tk.Label(root, textvariable=resultado_var, bg="#f3f6fa", font=("Arial", 12, "bold"))
resultado_label.pack(pady=6)

# Marco central: grafica a la izquierda, pasos a la derecha
frame_center = tk.Frame(root, bg="#f3f6fa")
frame_center.pack(fill="both", expand=True, padx=10, pady=6)

# Figura matplotlib
fig = Figure(figsize=(6,4), dpi=100)
canvas = FigureCanvasTkAgg(fig, master=frame_center)
canvas_widget = canvas.get_tk_widget()
canvas_widget.pack(side="left", fill="both", expand=True, padx=6, pady=6)

# Panel de pasos (scrollable)
frame_steps = tk.LabelFrame(frame_center, text="Paso a paso", bg="#f3f6fa", padx=6, pady=6)
frame_steps.pack(side="right", fill="y")
pasos_txt = scrolledtext.ScrolledText(frame_steps, width=38, height=24, wrap="word", state="disabled", font=("Consolas", 10))
pasos_txt.pack()

# Pie / créditos
tk.Label(root, text="Desarrollado en Python • Tkinter • matplotlib", bg="#f3f6fa", fg="gray").pack(side="bottom", pady=6)

root.mainloop()
