import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# -------------------- Fonts --------------------
TITLE_FONT = ("Segoe UI", 24, "bold")
LABEL_FONT = ("Segoe UI", 14)
ENTRY_FONT = ("Segoe UI", 14)
RESULT_FONT = ("Segoe UI", 18)

# -------------------- Gradient --------------------
def draw_gradient(canvas, color1, color2):
    canvas.delete("gradient")
    width = root.winfo_width()
    height = root.winfo_height()

    r1, g1, b1 = root.winfo_rgb(color1)
    r2, g2, b2 = root.winfo_rgb(color2)

    r_ratio = (r2 - r1) / height
    g_ratio = (g2 - g1) / height
    b_ratio = (b2 - b1) / height

    for i in range(height):
        nr = int(r1 + r_ratio * i)
        ng = int(g1 + g_ratio * i)
        nb = int(b1 + b_ratio * i)
        color = f'#{nr//256:02x}{ng//256:02x}{nb//256:02x}'
        canvas.create_line(0, i, width, i, tags=("gradient",), fill=color)

    canvas.lower("gradient")

def apply_gradient():
    if dark_mode:
        draw_gradient(bg_canvas, "#0f2027", "#203a43")
    else:
        draw_gradient(bg_canvas, "#dbeafe", "#f8fafc")

# -------------------- Conversion Functions --------------------
def length_convert(v, f, t):
    u = {"Meter":1,"Kilometer":1000,"Centimeter":0.01,"Millimeter":0.001,"Mile":1609.34,"Foot":0.3048,"Inch":0.0254}
    return v * u[f] / u[t]

def weight_convert(v, f, t):
    u = {"Kilogram":1,"Gram":0.001,"Milligram":0.000001,"Pound":0.453592,"Ounce":0.0283495}
    return v * u[f] / u[t]

def temperature_convert(v, f, t):
    if f == t: return v
    m = {
        ("Celsius","Fahrenheit"):lambda x:(x*9/5)+32,
        ("Fahrenheit","Celsius"):lambda x:(x-32)*5/9,
        ("Celsius","Kelvin"):lambda x:x+273.15,
        ("Kelvin","Celsius"):lambda x:x-273.15,
        ("Fahrenheit","Kelvin"):lambda x:(x-32)*5/9+273.15,
        ("Kelvin","Fahrenheit"):lambda x:(x-273.15)*9/5+32
    }
    return m[(f,t)](v)

def time_convert(v, f, t):
    u = {"Second":1,"Minute":60,"Hour":3600,"Day":86400}
    return v * u[f] / u[t]

def speed_convert(v, f, t):
    u = {"m/s":1,"km/h":0.277778,"mph":0.44704}
    return v * u[f] / u[t]

# -------------------- Logic --------------------
def convert():
    try:
        v = float(entry_value.get())
        f = from_unit.get()
        t = to_unit.get()
        c = category_var.get()

        if c == "Length": r = length_convert(v,f,t)
        elif c == "Weight": r = weight_convert(v,f,t)
        elif c == "Temperature": r = temperature_convert(v,f,t)
        elif c == "Time": r = time_convert(v,f,t)
        else: r = speed_convert(v,f,t)

        result_var.set(f"{r:.4f}")
        history.append((v,r))
        history_list.insert(tk.END, f"{v} {f} → {r:.4f} {t}")

    except:
        messagebox.showerror("Error", "Invalid input")

def plot_graph():
    if not history:
        messagebox.showinfo("Info","No data to plot")
        return

    x = [i[0] for i in history]
    y = [i[1] for i in history]

    fig = plt.Figure(figsize=(6,4))
    ax = fig.add_subplot(111)
    ax.plot(x,y,marker="o")
    ax.set_title("Conversion Graph")
    ax.set_xlabel("Input")
    ax.set_ylabel("Output")

    win = tk.Toplevel(root)
    win.title("Graph")
    canvas = FigureCanvasTkAgg(fig, win)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)

def swap_units():
    f,t = from_unit.get(), to_unit.get()
    from_unit.set(t)
    to_unit.set(f)

def toggle_theme():
    global dark_mode
    dark_mode = not dark_mode
    title_label.config(fg="white" if dark_mode else "black")
    apply_gradient()

def update_units(e=None):
    data = {
        "Length":["Meter","Kilometer","Centimeter","Millimeter","Mile","Foot","Inch"],
        "Weight":["Kilogram","Gram","Milligram","Pound","Ounce"],
        "Temperature":["Celsius","Fahrenheit","Kelvin"],
        "Time":["Second","Minute","Hour","Day"],
        "Speed":["m/s","km/h","mph"]
    }
    from_unit["values"] = data[category_var.get()]
    to_unit["values"] = data[category_var.get()]
    from_unit.current(0)
    to_unit.current(1)

# -------------------- GUI --------------------
root = tk.Tk()
root.title("Smart Unit Converter")
root.geometry("700x900")
root.resizable(False, False)

dark_mode = False
history = []

bg_canvas = tk.Canvas(root, highlightthickness=0)
bg_canvas.pack(fill="both", expand=True)

main = tk.Frame(bg_canvas, padx=30, pady=30)
bg_canvas.create_window((0,0), window=main, anchor="nw")

category_var = tk.StringVar(value="Length")
result_var = tk.StringVar(value="—")

title_label = tk.Label(main, text="Smart Unit Converter", font=TITLE_FONT)
title_label.pack(pady=10)

ttk.Button(main, text="🌙 Dark Mode", command=toggle_theme).pack(pady=10)

tk.Label(main, text="Category", font=LABEL_FONT).pack(anchor="w")
category_box = ttk.Combobox(main, textvariable=category_var,
    values=["Length","Weight","Temperature","Time","Speed"], state="readonly", font=ENTRY_FONT)
category_box.pack(fill="x")
category_box.bind("<<ComboboxSelected>>", update_units)

tk.Label(main, text="Enter Value", font=LABEL_FONT).pack(anchor="w", pady=10)
entry_value = ttk.Entry(main, font=ENTRY_FONT)
entry_value.pack(fill="x")

frame = tk.Frame(main)
frame.pack(pady=15)

from_unit = ttk.Combobox(frame, width=20, state="readonly", font=ENTRY_FONT)
from_unit.pack(side="left", padx=5)

ttk.Button(frame, text="⇄", width=4, command=swap_units).pack(side="left")

to_unit = ttk.Combobox(frame, width=20, state="readonly", font=ENTRY_FONT)
to_unit.pack(side="left", padx=5)

ttk.Button(main, text="Convert", command=convert).pack(pady=10)
ttk.Button(main, text="Show Graph", command=plot_graph).pack(pady=10)

tk.Label(main, text="Result", font=LABEL_FONT).pack(anchor="w")
tk.Label(main, textvariable=result_var, font=RESULT_FONT,
         relief="solid", height=2).pack(fill="x", pady=10)

tk.Label(main, text="History", font=LABEL_FONT).pack(anchor="w")
history_list = tk.Listbox(main, height=10, font=("Segoe UI",12))
history_list.pack(fill="both", pady=10)

update_units()
apply_gradient()
root.bind("<Configure>", lambda e: apply_gradient())
root.mainloop()
