import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
import pyttsx3
import threading
import os
import datetime
from tkinter import messagebox

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# ================= ACCESIBILIDAD =================
tamaño_base = 14

def cambiar_tema_visual(modo):
    if modo == "Blanco":
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

    elif modo == "Oscuro":
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

    elif modo == "Alto Contraste":
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("green")


def cambiar_tamaño(valor):
    escala = int(valor)
    nuevo_tamaño = int(tamaño_base * (escala / 100))

    titulo.configure(font=("Arial", nuevo_tamaño + 10))
    texto_teoria.configure(font=("Arial", nuevo_tamaño))

    for widget in lista_textos:
        widget.configure(font=("Arial", nuevo_tamaño))

# ================= VOZ =================
def hablar_texto(texto: str):
    def run():
        engine = pyttsx3.init()
        engine.setProperty('rate', 150)
        engine.setProperty('volume', 1.0)
        engine.say(texto)
        engine.runAndWait()
        engine.stop()
    threading.Thread(target=run, daemon=True).start()

# ================= RUTAS =================
ruta_actual = os.path.dirname(os.path.abspath(__file__))
ruta_csv = os.path.join(ruta_actual, "datos.csv")
carpeta_guardado = os.path.join(ruta_actual, "graficos_guardados")
os.makedirs(carpeta_guardado, exist_ok=True)

# ================= CSV SEGURO =================
def asegurar_csv():
    if not os.path.exists(ruta_csv):
        df = pd.DataFrame(columns=["Nombre", "Edad", "Altura"])
        try:
            df.to_csv(ruta_csv, index=False)
        except PermissionError:
            messagebox.showerror("Error", "Cierre datos.csv (Excel) y vuelva a intentar.")
        return

    try:
        df = pd.read_csv(ruta_csv)
    except Exception:
        df = pd.DataFrame(columns=["Nombre", "Edad", "Altura"])
        try:
            df.to_csv(ruta_csv, index=False)
        except PermissionError:
            messagebox.showerror("Error", "Cierre datos.csv (Excel) y vuelva a intentar.")
        return

    cols = list(df.columns)
    if not all(c in cols for c in ["Nombre", "Edad", "Altura"]):
        if "Edad" in cols and "Altura" in cols and "Nombre" not in cols:
            df["Nombre"] = "SinNombre"
            df = df[["Nombre", "Edad", "Altura"]]
        else:
            df = pd.DataFrame(columns=["Nombre", "Edad", "Altura"])
        try:
            df.to_csv(ruta_csv, index=False)
        except PermissionError:
            messagebox.showerror("Error", "Cierre datos.csv (Excel) y vuelva a intentar.")

def leer_csv() -> pd.DataFrame:
    asegurar_csv()
    return pd.read_csv(ruta_csv)

asegurar_csv()

# ================= TEXTOS =================
teoria = {
    "Histogramas": (
        "Un histograma representa la distribución de frecuencias de una "
        "variable cuantitativa continua. Permite identificar la moda, "
        "la dispersión y la forma de los datos."
    ),
    "Barras": (
        "Los gráficos de barras permiten comparar categorías discretas. "
        "La altura de cada barra representa la frecuencia o el valor asociado."
    ),
    "Pastel": (
        "Los diagramas de pastel muestran la proporción que representa "
        "cada categoría respecto a un total."
    ),
    "Dispersion": (
        "Los gráficos de dispersión muestran la relación entre dos variables "
        "cuantitativas y permiten identificar correlación positiva, negativa o nula."
    )
}

terminos_texto = (
    "Eje X: variable independiente\n"
    "Eje Y: variable dependiente\n"
    "Frecuencia: número de veces que se repite un valor\n"
    "Moda: valor más frecuente\n"
    "Correlación: relación entre variables"
)

# ================= ESTADO =================
tema_actual = None
canvas = None
fig_actual = None

modo_edicion = False
nombre_en_edicion = None

# ================= HELPERS =================
def parse_lista_numeros(texto: str):
    texto = texto.strip()
    if not texto:
        return []
    partes = [p.strip() for p in texto.split(",")]
    nums = []
    for p in partes:
        if p == "":
            continue
        nums.append(float(p))
    return nums

def limpiar_grafico():
    global canvas
    if canvas:
        canvas.get_tk_widget().destroy()
        canvas = None

def nombre_existe(nombre: str) -> bool:
    df = leer_csv()
    return nombre in df["Nombre"].dropna().unique().tolist()

def obtener_datos_por_nombre(nombre: str) -> pd.DataFrame:
    df = leer_csv()
    return df[df["Nombre"] == nombre]

def actualizar_lista_nombres():
    df = leer_csv()
    nombres = sorted([n for n in df["Nombre"].dropna().unique().tolist()])

    cuadro_nombres.configure(state="normal")
    cuadro_nombres.delete("1.0", "end")
    for n in nombres:
        cuadro_nombres.insert("end", f"{n}\n")
    cuadro_nombres.configure(state="disabled")

def mostrar_datos_en_cuadro(nombre: str):
    dfp = obtener_datos_por_nombre(nombre)

    cuadro_editar.configure(state="normal")
    cuadro_editar.delete("1.0", "end")

    if dfp.empty:
        cuadro_editar.insert("end", "No hay datos para ese nombre.\n")
    else:
        cuadro_editar.insert("end", f"Datos de: {nombre}\n")
        cuadro_editar.insert("end", "-" * 30 + "\n")
        for _, row in dfp.iterrows():
            cuadro_editar.insert("end", f"X (Edad): {row['Edad']}   |   Y (Altura): {row['Altura']}\n")

    cuadro_editar.configure(state="disabled")

# ================= LIMPIAR (con placeholders) =================
def limpiar_campos():
    global modo_edicion, nombre_en_edicion

    # dejar VACÍO para que el placeholder gris reaparezca
    entry_x.delete(0, "end")
    entry_y.delete(0, "end")
    entry_nombre_guardar.delete(0, "end")
    entry_nombre_editar.delete(0, "end")
    entry_nombre_grafica.delete(0, "end")

    # reset edición
    modo_edicion = False
    nombre_en_edicion = None
    label_estado_edicion.configure(text="")

    # limpiar textbox
    cuadro_editar.configure(state="normal")
    cuadro_editar.delete("1.0", "end")
    cuadro_editar.configure(state="disabled")

    # limpiar gráfico
    limpiar_grafico()

# ================= EDITAR =================
def cargar_para_editar():
    global modo_edicion, nombre_en_edicion

    nombre = entry_nombre_editar.get().strip()
    if nombre == "":
        messagebox.showerror("Error", "Escriba un nombre existente para editar.")
        return

    if not nombre_existe(nombre):
        messagebox.showerror("Error", "Ese nombre no existe en datos.csv.")
        return

    dfp = obtener_datos_por_nombre(nombre)
    if dfp.empty:
        messagebox.showerror("Error", "Ese nombre existe pero no tiene datos.")
        return

    xs = dfp["Edad"].tolist()
    ys = dfp["Altura"].tolist()

    entry_x.delete(0, "end")
    entry_y.delete(0, "end")

    entry_x.insert(0, ",".join(str(x).rstrip("0").rstrip(".") if isinstance(x, float) else str(x) for x in xs))
    entry_y.insert(0, ",".join(str(y).rstrip("0").rstrip(".") if isinstance(y, float) else str(y) for y in ys))

    entry_nombre_guardar.delete(0, "end")
    entry_nombre_guardar.insert(0, nombre)

    modo_edicion = True
    nombre_en_edicion = nombre
    label_estado_edicion.configure(text=f"Editando: {nombre}")

    mostrar_datos_en_cuadro(nombre)

# ================= GUARDAR DATOS =================
def guardar_datos():
    global modo_edicion, nombre_en_edicion

    nombre = entry_nombre_guardar.get().strip()
    if nombre == "":
        messagebox.showerror("Error", "Primero ponga su nombre.")
        return

    x_txt = entry_x.get().strip()
    y_txt = entry_y.get().strip()

    if x_txt == "" or y_txt == "":
        messagebox.showerror("Error", "Complete Datos X y Datos Y.")
        return

    try:
        xs = parse_lista_numeros(x_txt)
        ys = parse_lista_numeros(y_txt)
    except ValueError:
        messagebox.showerror("Error", "Formato incorrecto. Ejemplo: 1,4,5,8")
        return

    if len(xs) == 0 or len(ys) == 0:
        messagebox.showerror("Error", "Datos X y Datos Y no pueden estar vacíos.")
        return

    if len(xs) != len(ys):
        messagebox.showerror("Error", "La cantidad de datos X e Y debe ser igual.")
        return

    df = leer_csv()
    existe = nombre_existe(nombre)

    # si existe, solo actualiza si estás en modo edición
    if existe:
        if not modo_edicion or nombre_en_edicion != nombre:
            messagebox.showerror("Error", "Ese nombre ya existe. Presione 'Editar' para modificarlo.")
            return

        df = df[df["Nombre"] != nombre].copy()
        for x, y in zip(xs, ys):
            df.loc[len(df)] = [nombre, x, y]

        try:
            df.to_csv(ruta_csv, index=False)
        except PermissionError:
            messagebox.showerror("Error", "Cierre datos.csv (Excel) y vuelva a intentar.")
            return

        messagebox.showinfo("Actualizado", "Los datos se actualizaron correctamente.")
        actualizar_lista_nombres()
        mostrar_datos_en_cuadro(nombre)
        return

    # crear nuevo
    for x, y in zip(xs, ys):
        df.loc[len(df)] = [nombre, x, y]

    try:
        df.to_csv(ruta_csv, index=False)
    except PermissionError:
        messagebox.showerror("Error", "Cierre datos.csv (Excel) y vuelva a intentar.")
        return

    messagebox.showinfo("Guardado", "Datos guardados correctamente.")
    actualizar_lista_nombres()
    mostrar_datos_en_cuadro(nombre)

# ================= TEMA =================
def cambiar_tema(tema):
    global tema_actual
    tema_actual = tema
    texto_teoria.configure(text=teoria[tema])
    boton_hacer.configure(state="normal")
    limpiar_grafico()

def mostrar_terminos():
    global tema_actual
    tema_actual = None
    texto_teoria.configure(text=terminos_texto)
    boton_hacer.configure(state="disabled")
    limpiar_grafico()

# ================= GENERAR / GUARDAR IMAGEN =================
def generar_grafico():
    global fig_actual, canvas

    if tema_actual is None:
        messagebox.showerror("Error", "Seleccione un tipo de gráfico.")
        return

    nombre_grafica = entry_nombre_grafica.get().strip()
    if nombre_grafica == "":
        messagebox.showerror("Error", "Debe escribir un nombre para generar la gráfica.")
        return

    if not nombre_existe(nombre_grafica):
        messagebox.showerror("Error", "Debe poner un nombre que exista en datos.csv.")
        return

    datos_persona = obtener_datos_por_nombre(nombre_grafica)
    if datos_persona.empty:
        messagebox.showerror("Error", "Ese nombre no tiene datos guardados.")
        return

    limpiar_grafico()

    fig_actual = plt.Figure(dpi=100)
    ax = fig_actual.add_subplot(111)

    if tema_actual == "Histogramas":
        ax.hist(datos_persona["Edad"], bins=5)
        ax.set_ylabel("Frecuencia")

    elif tema_actual == "Barras":
        datos_persona["Edad"].value_counts().sort_index().plot(kind="bar", ax=ax)

    elif tema_actual == "Pastel":
        datos_persona["Edad"].value_counts().head(5).plot(kind="pie", ax=ax, autopct="%1.1f%%")

    elif tema_actual == "Dispersion":
        ax.scatter(datos_persona["Edad"], datos_persona["Altura"])
        ax.set_xlabel("Edad (X)")
        ax.set_ylabel("Altura (Y)")

    ax.set_title(f"Gráfico de {tema_actual} - {nombre_grafica}")

    canvas = FigureCanvasTkAgg(fig_actual, master=frame_canvas)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)

def guardar_imagen():
    global fig_actual

    if fig_actual is None or tema_actual is None:
        messagebox.showerror("Error", "Primero genere una imagen.")
        return

    nombre_grafica = entry_nombre_grafica.get().strip()
    if nombre_grafica == "":
        messagebox.showerror("Error", "Debe escribir el nombre para guardar la imagen.")
        return

    fecha = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre_archivo = f"{nombre_grafica}_{tema_actual}_{fecha}.png"
    ruta_completa = os.path.join(carpeta_guardado, nombre_archivo)

    fig_actual.savefig(ruta_completa)
    messagebox.showinfo("Guardado", "La imagen se guardó correctamente.")


# ================= INTERFAZ =================
app = ctk.CTk()
app.title("Sistema de Interpretación de Gráficos")

ANCHO = 1500
ALTO = 800
pantalla_ancho = app.winfo_screenwidth()
pantalla_alto = app.winfo_screenheight()
x0 = int((pantalla_ancho / 2) - (ANCHO / 2))
y0 = int((pantalla_alto / 2) - (ALTO / 2))
app.geometry(f"{ANCHO}x{ALTO}+{x0}+{y0}")
app.resizable(False, False)

titulo = ctk.CTkLabel(app, text="Sistema de Interpretación de Gráficos", font=("Arial", 28))
titulo.pack(pady=5)

# ================= BARRA SUPERIOR ACCESIBILIDAD =================
barra_accesibilidad = ctk.CTkFrame(app, fg_color="transparent")
barra_accesibilidad.pack(fill="x", pady=(0,5), padx=20)

ctk.CTkButton(barra_accesibilidad, text="Claro",
              width=100,
              command=lambda: cambiar_tema_visual("Blanco")
              ).pack(side="left", padx=5)

ctk.CTkButton(barra_accesibilidad, text="Negro",
              width=100,
              command=lambda: cambiar_tema_visual("Oscuro")
              ).pack(side="left", padx=5)

ctk.CTkButton(barra_accesibilidad, text="Alto contraste",
              width=140,
              command=lambda: cambiar_tema_visual("Alto Contraste")
              ).pack(side="left", padx=5)

# Slider a la derecha
slider_tamaño = ctk.CTkSlider(barra_accesibilidad,
                               from_=100,
                               to=180,
                               width=250,
                               command=cambiar_tamaño)
slider_tamaño.set(100)
slider_tamaño.pack(side="right", padx=10)

contenedor = ctk.CTkFrame(app)
contenedor.pack(fill="both", expand=True, padx=30, pady=10)

contenedor.grid_columnconfigure(0, weight=0)
contenedor.grid_columnconfigure(1, weight=1)
contenedor.grid_columnconfigure(2, weight=1)
contenedor.grid_rowconfigure(0, weight=1)
contenedor.grid_rowconfigure(1, weight=0)

# -------- IZQUIERDA --------
panel_izq = ctk.CTkFrame(contenedor, width=240)
panel_izq.grid(row=0, column=0, sticky="nsw", padx=(10, 20), pady=10)
panel_izq.grid_propagate(False)

ctk.CTkLabel(panel_izq, text="Botones", font=("Arial", 18)).pack(pady=(10, 15))
ctk.CTkButton(panel_izq, text="Histogramas", command=lambda: cambiar_tema("Histogramas")).pack(pady=10)
ctk.CTkButton(panel_izq, text="Barras", command=lambda: cambiar_tema("Barras")).pack(pady=10)
ctk.CTkButton(panel_izq, text="Pastel", command=lambda: cambiar_tema("Pastel")).pack(pady=10)
ctk.CTkButton(panel_izq, text="Dispersion", command=lambda: cambiar_tema("Dispersion")).pack(pady=10)
ctk.CTkButton(panel_izq, text="Términos", command=mostrar_terminos).pack(pady=(20, 10))
ctk.CTkButton(panel_izq, text="🔊 Reproducir", command=lambda: hablar_texto(texto_teoria.cget("text"))).pack(pady=(10, 20))

frame_nombres = ctk.CTkFrame(panel_izq)
frame_nombres.pack(fill="x", padx=10, pady=(5, 10))
ctk.CTkLabel(frame_nombres, text="Nombres creados:", font=("Arial", 14)).grid(row=0, column=0, sticky="w", padx=5, pady=5)
ctk.CTkButton(frame_nombres, text="Ver", width=60, command=actualizar_lista_nombres).grid(row=0, column=1, sticky="e", padx=5, pady=5)

cuadro_nombres = ctk.CTkTextbox(frame_nombres, width=200, height=120)
cuadro_nombres.grid(row=1, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
cuadro_nombres.configure(state="disabled")

# -------- CENTRO --------
panel_centro = ctk.CTkFrame(contenedor)
panel_centro.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
panel_centro.grid_rowconfigure(0, weight=1)
panel_centro.grid_rowconfigure(1, weight=1)
panel_centro.grid_columnconfigure(0, weight=1)

frame_teoria = ctk.CTkFrame(panel_centro)
frame_teoria.grid(row=0, column=0, sticky="nsew", padx=10, pady=(10, 10))
texto_teoria = ctk.CTkLabel(frame_teoria, text="Seleccione un tema", font=("Arial", 18),
                            justify="center", anchor="center", wraplength=520)
texto_teoria.pack(expand=True, fill="both", padx=20, pady=20)

frame_inputs = ctk.CTkFrame(panel_centro)
frame_inputs.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
frame_inputs.grid_columnconfigure(0, weight=0)
frame_inputs.grid_columnconfigure(1, weight=1)
frame_inputs.grid_columnconfigure(2, weight=0)

ctk.CTkLabel(frame_inputs, text="Datos X", font=("Arial", 16)).grid(row=0, column=0, sticky="w", padx=10, pady=(15, 5))
ctk.CTkLabel(frame_inputs, text="Poner datos de esta\nmanera 1,4,5,8,9", font=("Arial", 12)).grid(row=0, column=1, sticky="w", padx=10, pady=(15, 5))
entry_x = ctk.CTkEntry(frame_inputs, placeholder_text="Ej: 1,4,5,8,9")
entry_x.grid(row=1, column=0, columnspan=3, sticky="ew", padx=10, pady=(0, 15))

ctk.CTkLabel(frame_inputs, text="Datos Y", font=("Arial", 16)).grid(row=2, column=0, sticky="w", padx=10, pady=(5, 5))
ctk.CTkLabel(frame_inputs, text="Poner datos de esta\nmanera 1,4,5,8,9", font=("Arial", 12)).grid(row=2, column=1, sticky="w", padx=10, pady=(5, 5))
entry_y = ctk.CTkEntry(frame_inputs, placeholder_text="Ej: 2,3,6,7,1")
entry_y.grid(row=3, column=0, columnspan=3, sticky="ew", padx=10, pady=(0, 15))

# ✅ BOTONES JUNTOS Y SIN CORTE
fila_botones = ctk.CTkFrame(frame_inputs, fg_color="transparent")
fila_botones.grid(row=4, column=0, columnspan=3, sticky="ew", padx=10, pady=(5, 10))
fila_botones.grid_columnconfigure(0, weight=0)
fila_botones.grid_columnconfigure(1, weight=0)
fila_botones.grid_columnconfigure(2, weight=0)
fila_botones.grid_columnconfigure(3, weight=1)
fila_botones.grid_columnconfigure(4, weight=0)
fila_botones.grid_columnconfigure(5, weight=0)

boton_guardar_datos = ctk.CTkButton(fila_botones, text="Guardar", width=110, command=guardar_datos)
boton_guardar_datos.grid(row=0, column=0, padx=(0, 8))

boton_editar = ctk.CTkButton(fila_botones, text="Editar", width=110, command=cargar_para_editar)
boton_editar.grid(row=0, column=1, padx=(0, 8))

boton_limpiar = ctk.CTkButton(fila_botones, text="Limpiar", width=110, command=limpiar_campos)
boton_limpiar.grid(row=0, column=2, padx=(0, 18))

ctk.CTkLabel(fila_botones, text="Nombre:", font=("Arial", 14)).grid(row=0, column=4, padx=(0, 8), sticky="e")
entry_nombre_guardar = ctk.CTkEntry(fila_botones, placeholder_text="Nombre nuevo", width=250)
entry_nombre_guardar.grid(row=0, column=5, sticky="e")

label_estado_edicion = ctk.CTkLabel(frame_inputs, text="", font=("Arial", 12))
label_estado_edicion.grid(row=5, column=0, columnspan=3, sticky="w", padx=10, pady=(0, 10))

ctk.CTkLabel(frame_inputs, text="Editar (nombre existente):", font=("Arial", 13)).grid(
    row=6, column=0, sticky="w", padx=10, pady=(5, 5)
)
entry_nombre_editar = ctk.CTkEntry(frame_inputs, placeholder_text="Ej: antony")
entry_nombre_editar.grid(row=7, column=0, columnspan=3, sticky="ew", padx=10, pady=(0, 10))

cuadro_editar = ctk.CTkTextbox(frame_inputs, height=110)
cuadro_editar.grid(row=8, column=0, columnspan=3, sticky="nsew", padx=10, pady=(0, 10))
cuadro_editar.configure(state="disabled")

# -------- DERECHA --------
panel_der = ctk.CTkFrame(contenedor)
panel_der.grid(row=0, column=2, sticky="nsew", padx=10, pady=10)
panel_der.grid_rowconfigure(1, weight=1)
panel_der.grid_columnconfigure(0, weight=1)

ctk.CTkLabel(panel_der, text="En este aparece el grafico", font=("Arial", 16)).grid(row=0, column=0, sticky="w", padx=12, pady=(12, 5))
frame_canvas = ctk.CTkFrame(panel_der)
frame_canvas.grid(row=1, column=0, sticky="nsew", padx=12, pady=12)

# -------- INFERIOR --------
frame_inferior = ctk.CTkFrame(contenedor)
frame_inferior.grid(row=1, column=1, columnspan=2, sticky="ew", padx=10, pady=(0, 10))
frame_inferior.grid_columnconfigure(0, weight=0)
frame_inferior.grid_columnconfigure(1, weight=1)
frame_inferior.grid_columnconfigure(2, weight=0)

boton_hacer = ctk.CTkButton(frame_inferior, text="Hacer imagen", command=generar_grafico, width=220)
boton_hacer.grid(row=0, column=0, padx=(30, 10), pady=15)

entry_nombre_grafica = ctk.CTkEntry(frame_inferior, placeholder_text="Nombre para gráfica (existente)")
entry_nombre_grafica.grid(row=0, column=1, padx=10, pady=15, sticky="ew")

ctk.CTkButton(frame_inferior, text="Guardar imagen", command=guardar_imagen, width=220).grid(
    row=0, column=2, padx=(10, 30), pady=15
)
# ================= WIDGETS QUE CAMBIAN TAMAÑO =================
lista_textos = [
    boton_guardar_datos,
    boton_editar,
    boton_limpiar,
    boton_hacer
]
actualizar_lista_nombres()
app.mainloop()