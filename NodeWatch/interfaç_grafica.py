#tkinter es un modul que permet crear interfaços grafiques
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import os
import sql
import user
import sensors

# Colors
principal = "#0f172a" # Blau fosc
targeta = "#1e293b"   # Blau grisós
blanc = "#f8fafc"
gris = "#94a3b8"
blau = "#3b82f6"
blau2 = "#2563eb"
grisblau = "#334155"


finestra = tk.Tk()
finestra.title("NodeWatch")
finestra.geometry("500x460")
finestra.configure(bg=principal)
finestra.resizable(True, True)
finestra.minsize(500, 480)

# Referencia per tindra el logo a nivell global del codi.
logo_img = None
ruta_logo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "NodeWatch_logo.png")

if os.path.exists(ruta_logo):
    img = Image.open(ruta_logo).resize((110, 110))
    logo_img = ImageTk.PhotoImage(img)
    finestra.iconphoto(False, logo_img)

#  Funció per a la creació de botons.
def boto(pare, text, comandament, color=blau, blau2=blau2):
    boto = tk.Button(
        pare,
        text = text,
        font = ("Segoe UI", 11, "bold"),
        bg = color,
        fg = blanc,
        activebackground = blau2,
        activeforeground = blanc,
        relief = "flat",
        bd = 0,
        cursor = "hand2",
        width = 22,
        height = 2,
        command = comandament
    )

    boto.bind("<Enter>", lambda e: boto.config(bg=blau2))
    boto.bind("<Leave>", lambda e: boto.config(bg=color))
    return boto

# Funció per a la creació d'una etiqueta i un camp d'entrada.
def camp(pare, text_label, ocult=False):

    tk.Label(
        pare,
        text = text_label,
        font = ("Segoe UI", 9, "bold"),
        bg = targeta,
        fg = grisblau,
        anchor = "w"
    ).pack(fill = "x", pady = (8, 2))

    entry = tk.Entry(
        pare,
        font = ("Segoe UI", 11),
        bg = principal,
        fg = blanc,
        insertbackground = blanc,
        relief ="flat",
        bd = 6,
        show = "*" if ocult else "",
        width = 28
    )
    entry.pack(fill = "x", ipady=3)
    return entry

# Funcio per netejar la finestra i carregar la següent.
def netejar_finestra():
    for widget in finestra.winfo_children():
        widget.destroy()

# Funcio per declarar error.
def etiqueta_error(pare):
    etiqueta = tk.Label(
        pare,
        text = "",
        font = ("Segoe UI", 9),
        bg = targeta,
        fg = "#f87171"
    )
    etiqueta.pack(pady=5)
    return etiqueta

# Funció per crear targeta.
def crear_targeta(padx=40, pady=30):
    tar = tk.Frame(
        finestra,
        bg = targeta,
        padx = padx,
        pady = pady
    )
    tar.place(relx = 0.5, rely = 0.5, anchor = "center")
    return tar

# Funcio per a la pantalla princiopal.
def pantalla_incial():
    netejar_finestra()
    finestra.geometry("500x460")
    finestra.configure(bg=principal)

    targeta2 = crear_targeta(pady = 35)

    if logo_img:
        tk.Label(
            targeta2,
            image = logo_img,
            bg = targeta
        ).pack(pady = (0, 10))

    tk.Label(
        targeta2,
        text = "NodeWatch",
        font = ("Segoe UI", 22, "bold"),
        bg = targeta,
        fg = blanc
    ).pack()

    tk.Label(
        targeta2,
        text = "Monitorització i detecció d'anomalies",
        font = ("Segoe UI", 9),
        bg = targeta,
        fg = gris
    ).pack(pady = (2, 25))

    boto(
        targeta2,
        "Iniciar Sessio",
        iniciar_sessio,
        blau,
        blau2
    ).pack(pady = 8)
    boto(
        targeta2,
        "Inscriure's",
        inscripcio,
        grisblau,
        "#475569"
    ) .pack(pady = 8)

# Funció per a la creació de les taules de sensors.
def configurar_estil_taules():
    estil = ttk.Style()
    estil.theme_use("clam")

    estil.configure("TNotebook", backgroung = principal, borderwidth = 0)
    estil.configure(
        "TNotebokk",
        background = targeta,
        foreground = blanc,
        padding = [16, 8],
        font = ("Segoe UI", 10, "bold"),
        borderwidth = 0
    )
    estil.map(
        "TNotebook",
        background = [("selected", "#3b82f6")],
        foreground = [("selected", blanc)]
    )

    estil.configure(
        "Treeview",
        background=targeta,
        foreground=blanc,
        fieldbackground=targeta,
        rowheight=28,
        font=("Segoe UI", 9),
        borderwidth=0
    )
    estil.configure(
        "Treeview.Heading",
        background="#334155",
        foreground=blanc,
        font=("Segoe UI", 9, "bold"),
        borderwidth=0
    )
    estil.map("Treeview", background=[("selected", "#3b82f6")])

# Funcio per a la pantalla principal un cop s'hagi iniciat sessió.
def mostrar_panell_principal(usuari):
    netejar_finestra()
    finestra.geometry("1000x620")
    finestra.configure(bg = principal)
    configurar_estil_taules()

    capcalera = tk.Frame(
        finestra,
        bg = targeta,
        padx = 20,
        pady = 12
    )
    capcalera.pack(fill = "x")

    tk.Label(
        capcalera,
        text = "NodeWatch Dashboard",
        font = ("Segoe UI", 15, "bold"),
        bg = targeta,
        fg = blanc
    ).pack(side = "left")

    tk.Label(
        capcalera,
        text=f"Usuari: {usuari['nom']}",
        font=("Segoe UI", 10),
        bg=targeta,
        fg="#94a3b8"
    ).pack(side="left", padx=(15, 0))

    boto(capcalera, "Tancar sessió", pantalla_incial, grisblau, "#475569").pack(side="right", padx=(8, 0))

    # Funció per a que l'usuari pugui crear nous sensors i guardar-los.
    def obrir_formulari_sensor():
        popup = tk.Toplevel(finestra)
        popup.title("Afegir nou sensor")
        popup.geometry("380x490")
        popup.configure(bg=targeta)
        popup.grab_set()

        marc = tk.Frame(popup, bg=targeta, padx=25, pady=18)
        marc.pack(fill="both", expand=True)

        tk.Label(
            marc,
            text="Nou Sensor",
            font=("Segoe UI", 14, "bold"),
            bg=targeta,
            fg=blanc
        ).pack(pady=(0, 8))

        e_codi = camp(marc, "Codi (ex: TEMP_02)")
        e_nom = camp(marc, "Nom descriptiu")
        e_tipus = camp(marc, "Tipus (Temperatura, Humitat...)")
        e_ubic = camp(marc, "Ubicació")
        e_min = camp(marc, "Valor mínim")
        e_max = camp(marc, "Valor màxim")
        e_int = camp(marc, "Interval (segons)")

        err_popup = etiqueta_error(marc)

        # Funció per a que l'usuari pugui guardar sensors nous.
        def guardar_sensor():
            try:
                codi = e_codi.get().strip()
                nom = e_nom.get().strip()
                tipus = e_tipus.get().strip()
                ubic = e_ubic.get().strip()
                v_min = float(e_min.get().strip())
                v_max = float(e_max.get().strip())
                interval = int(e_int.get().strip())

                if not codi or not nom or not tipus:
                    err_popup.config(text="Omple codi, nom i tipus.")
                    return

                res = sensors.registrar_sensor(
                    codi, nom, tipus, ubic, v_min, v_max, interval, usuari["id"]
                )
                if res["ok"]:
                    popup.destroy()
                    actualitzar_dades()
                else:
                    err_popup.config(text=res.get("error", "Error en guardar el sensor."))
            except ValueError:
                err_popup.config(text="Mínim, màxim i interval han de ser números.")

        boto(marc, "Guardar", guardar_sensor, "#3b82f6", "#2563eb").pack(pady=(8, 0))

    boto(capcalera, "+ Afegir Sensor", obrir_formulari_sensor, "#3b82f6", "#2563eb").pack(side="right")

    # Creacio de les pestanyes.
    contenidor = tk.Frame(finestra, bg=principal, padx=20, pady=15)
    contenidor.pack(fill="both", expand=True)

    notebook = ttk.Notebook(contenidor)
    notebook.pack(fill="both", expand=True)

    # Pestanya per a sensors
    tab_sensors = tk.Frame(notebook, bg=principal)
    notebook.add(tab_sensors, text="Sensors")

    cols_sensors = ("codi", "nom", "tipus", "ubicacio", "rang", "estat", "ultima")
    taula_sensors = ttk.Treeview(tab_sensors, columns=cols_sensors, show="headings")

    capcaleres_s = [
        ("codi", "Codi", 90),
        ("nom", "Nom", 160),
        ("tipus", "Tipus", 110),
        ("ubicacio", "Ubicació", 140),
        ("rang", "Rang (Mín - Màx)", 120),
        ("estat", "Estat", 110),
        ("ultima", "Última lectura", 150),
    ]
    for col, text, ample in capcaleres_s:
        taula_sensors.heading(col, text=text)
        taula_sensors.column(col, width=ample, anchor="center")

    taula_sensors.tag_configure("ACTIU", foreground="#4ade80")
    taula_sensors.tag_configure("DEFECTUOS", foreground="#f87171")
    taula_sensors.tag_configure("SENSE_DADES", foreground="#facc15")
    taula_sensors.pack(fill="both", expand=True, pady=(10, 0))

    # Pestanya per alertes
    tab_alertes = tk.Frame(notebook, bg=principal)
    notebook.add(tab_alertes, text="Alertes")

    cols_alertes = ("id", "sensor", "tipus", "descripcio", "valor", "data", "resolta")
    taula_alertes = ttk.Treeview(tab_alertes, columns=cols_alertes, show="headings")

    capcaleres_a = [
        ("id", "ID", 50),
        ("sensor", "Sensor", 100),
        ("tipus", "Tipus Error", 120),
        ("descripcio", "Descripció", 260),
        ("valor", "Valor", 80),
        ("data", "Data i Hora", 150),
        ("resolta", "Estat", 90),
    ]
    for col, text, ample in capcaleres_a:
        taula_alertes.heading(col, text=text)
        taula_alertes.column(col, width=ample, anchor="center")

    taula_alertes.pack(fill="both", expand=True, pady=(10, 10))

    def marcar_resolta():
        sel = taula_alertes.selection()
        if not sel:
            return
        alerta_id = taula_alertes.item(sel[0], "values")[0]
        sql.resoldre_alerta(alerta_id)
        actualitzar_dades()

    boto(tab_alertes, "Marcar alerta com a resolta", marcar_resolta, "#3b82f6", "#2563eb").pack(anchor="e")

    # Pestanya per a estadístiques
    tab_stats = tk.Frame(notebook, bg=principal, padx=15, pady=15)
    notebook.add(tab_stats, text="Estadístiques")

    barra_stats = tk.Frame(tab_stats, bg=principal)
    barra_stats.pack(fill="x", pady=(0, 10))

    tk.Label(
        barra_stats,
        text="Selecciona un sensor:",
        font=("Segoe UI", 10, "bold"),
        bg=principal,
        fg=blanc
    ).pack(side="left", padx=(0, 10))

    combo_sensors = ttk.Combobox(barra_stats, state="readonly", width=25)
    combo_sensors.pack(side="left")

    label_temps = tk.Label(
        barra_stats,
        text="Temps sense fallar: ---",
        font=("Segoe UI", 10, "bold"),
        bg=principal,
        fg="#4ade80"
    )
    label_temps.pack(side="right")

    marc_grafica = tk.Frame(tab_stats, bg=targeta)
    marc_grafica.pack(fill="both", expand=True)

    mapa_sensors = {}

    # Funció per dibuixar les grafiques.
    def dibuixar_grafica(event=None):
        seleccio = combo_sensors.get()
        if not seleccio or seleccio not in mapa_sensors:
            return

        sensor_id = mapa_sensors[seleccio]
        stats = sql.obtindre_estadistiques_sensor(sensor_id)
        temps_txt = sql.temps_sense_fallar(sensor_id)
        label_temps.config(text=f"Temps sense fallar: {temps_txt}")

        for w in marc_grafica.winfo_children():
            w.destroy()

        fig = Figure(figsize=(8, 4), dpi=100, facecolor=targeta)
        ax1 = fig.add_subplot(121, facecolor=principal)
        ax2 = fig.add_subplot(122, facecolor=principal)

        categories = ["Actiu", "Defectuós"]
        valors = [stats["actiu"], stats["defectuos"]]
        colors = ["#4ade80", "#f87171"]
        ax1.bar(categories, valors, color=colors)
        ax1.set_title("Lectures: Actiu vs Defectuós", color=blanc, fontsize=10)
        ax1.tick_params(colors="#94a3b8")
        for spine in ax1.spines.values():
            spine.set_color("#334155")

        lectures = sql.obtindre_ultimes_lectures(sensor_id, limit=20)
        if lectures:
            ys = [l["valor"] for l in lectures]
            xs = list(range(1, len(ys) + 1))
            ax2.plot(xs, ys, color="#3b82f6", marker="o", linewidth=2, markersize=4)
            ax2.set_title("Últimes 20 lectures", color=blanc, fontsize=10)
        else:
            ax2.text(0.5, 0.5, "Sense lectures", color="#94a3b8", ha="center", va="center")
        ax2.tick_params(colors="#94a3b8")
        for spine in ax2.spines.values():
            spine.set_color("#334155")

        fig.tight_layout(pad=2.0)

        canvas = FigureCanvasTkAgg(fig, master=marc_grafica)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    combo_sensors.bind("<<ComboboxSelected>>", dibuixar_grafica)
    boto(barra_stats, "Actualitzar gràfica", dibuixar_grafica, "#3b82f6", "#2563eb").pack(side="left", padx=10)

    # Funció per actualizar les dades.
    def actualitzar_dades():
        if not taula_sensors.winfo_exists():
            return

        llista_sensors = sql.obtindre_sensor_usuari(usuari["id"])

        # Sensors
        for item in taula_sensors.get_children():
            taula_sensors.delete(item)
        for s in llista_sensors:
            rang = f"{s['valor_min']} - {s['valor_max']}"
            estat = s["estat"] if "estat" in s.keys() and s["estat"] else "ACTIU"
            ultima = s["ultima_lectura"] if s["ultima_lectura"] else "---"
            taula_sensors.insert(
                "", "end",
                values=(s["codi_sensor"], s["nom"], s["tipus"], s["ubicacio"], rang, estat, ultima),
                tags=(estat,)
            )

        # Alertes
        for item in taula_alertes.get_children():
            taula_alertes.delete(item)
        for a in sql.obtindre_alertes():
            resolta_txt = "Resolta" if a["resolta"] else "Pendent"
            val_txt = a["valor_detectat"] if a["valor_detectat"] is not None else "---"
            taula_alertes.insert(
                "", "end",
                values=(a["id"], a["codi_sensor"], a["tipus_error"], a["descripcio"], val_txt, a["data_hora"], resolta_txt)
            )

        # Desplegable d'estadístiques
        opcions = []
        mapa_sensors.clear()
        for s in llista_sensors:
            etiqueta = f"{s['codi_sensor']} - {s['nom']}"
            opcions.append(etiqueta)
            mapa_sensors[etiqueta] = s["id"]
        combo_sensors["values"] = opcions
        if opcions and not combo_sensors.get():
            combo_sensors.current(0)
        dibuixar_grafica()

        finestra.after(3000, actualitzar_dades)

    actualitzar_dades()

# Funció per a la pantalla d'inici de sessió.
def iniciar_sessio():
    netejar_finestra()
    finestra.geometry("500x500")
    finestra.configure(bg = principal)

    targeta2 = crear_targeta()

    tk.Label(
        targeta2,
        text = "Iniciar Sessió",
        font = ("Segoe UI", 18, "bold"),
        bg = targeta,
        fg = blanc
    ).pack(pady = (0, 15))

    email = camp(targeta2, "Email")
    cont = camp(targeta2, "Contrasenya", ocult = True)

    error = etiqueta_error(targeta2)

    def comprovar_login():
        email2 = email.get().strip()
        cont2 = cont.get().strip()
        usuari = user.verificar_login(email2, cont2)

        if usuari:
            mostrar_panell_principal(usuari)
        else:
            error.config(text = "Email inexistent o contrasenya equivocada!")

    boto(
        targeta2,
        "Accedir",
        comprovar_login,
        blau,
        blau2
    ).pack(pady = (5, 8))
    boto(
        targeta2,
        "Tornar",
        pantalla_incial,
        grisblau,
        "#475569"
    ).pack()

# Funció per poder inscriure's
def inscripcio():
    netejar_finestra()
    finestra.geometry("500x540")
    finestra.configure(bg = principal)

    targeta2 = crear_targeta()

    tk.Label(
        targeta2,
        text = "Crear compte",
        font = ("Segoe UI", 18, "bold"),
        bg = targeta,
        fg = blanc
    ).pack(pady = (0, 10))

    nom = camp(targeta2, "Nom")
    mail = camp(targeta2, "Email")
    cont = camp(targeta2, "Contrasenya", ocult = True)

    error = etiqueta_error(targeta2)

    def registre():
        nom2 = nom.get().strip()
        mail2 = mail.get().strip()
        cont2 = cont.get().strip()

        if not nom2 or not mail2 or not cont2:
            error.config(text = "Si us plau, omple tots el camps.")
            return

        if user.registrar_usuari(nom2, mail2, cont2):
            netejar_finestra()
            finestra.geometry("500x400")
            tar = crear_targeta(pady = 35)

            tk.Label(
                tar,
                text = "Compte creat correctament!",
                font = ("Segoe UI", 15, "bold"),
                bg = targeta,
                fg = "#4ade80"
            ).pack(pady = (0, 10))

            tk.Label(
                tar,
                text = "Les teves dades s'han guardat.\nJa pot iniciar sessió amb el teu compte.",
                font = ("Segoe UI", 10),
                bg = targeta,
                fg = grisblau
            ).pack(pady = (0, 20))

            boto(
                tar,
                "Tornar a l'inici",
                pantalla_incial,
                blau,
                blau2
            ).pack()
        else:
            error.config(text = "Aquest email ja existeix")

    boto(
        targeta2,
        "Inscriure's",
        registre,
        blau,
        blau2
    ).pack(pady = (5, 8))

    boto(
        targeta2,
        "Tornar",
        pantalla_incial,
        grisblau,
        "#475569"
    ).pack()

if __name__ == "__main__":
    pantalla_incial()
    finestra.mainloop()