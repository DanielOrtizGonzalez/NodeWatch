#tkinter es un modul que permet crear interfaços grafiques
import tkinter as tk
from tkinter import messagebox, ttk
import sql
import user
import sensors

finestra = tk.Tk()
finestra.title("NodeWatch")
finestra.geometry("500x350")

# Funcio per netejar la finestra i carregar la següent.
def netejar_finestra():
    for widget in finestra.winfo_children():
        widget.destroy()

# Funcio per declarar error.
def etiqueta_error():
    etiqueta = tk.Label(
        finestra,
        text="",
        fg="red"
    )
    etiqueta.pack(pady=5)
    return etiqueta

# Funcio per a la pantalla princiopal.
def pantalla_incial():
    netejar_finestra()
    
    tk.Label(
        finestra,
        text="NodeWatch",
        font=("Arial", 20, "bold")
    ).pack(pady=30)

    tk.Button(
        finestra,
        text="Iniciar Sessió",
        width=20,
        height=2,
        command=iniciar_sessio
    ).pack(pady=10)

    tk.Button(
        finestra,
        text="Inscriure's",
        width=20,
        height=2,
        command=inscripcio
    ).pack(pady=10)

# Funcio per a la pantalla principal un cop s'hagi iniciat sessió.
def mostrar_panell_principal(usuari):
    netejar_finestra()
    tk.Label(
        finestra,
        text = f"Benvingut/da, {usuari['nom']}!",
        font = ("Arial", 14, "bold")
    ).pack(pady=20)
    tk.Label(
        finestra,
        text="Accedint al panell de control de NodeWatch..."
    ).pack(pady=20)

# Funció per a la pantalla d'inici de sessió.
def iniciar_sessio():
    netejar_finestra()

    tk.Label(
        finestra,
        text="Inciar Sessió",
        font=("Arial", 14, "bold"),   
    ).pack(pady=15)

    tk.Label(
        finestra,
        text="Introdueix el teu email:"
    ).pack()
    entry_email = tk.Entry(finestra, width=30)
    entry_email.pack(pady=5)

    tk.Label(
        finestra,
        text="Introdueix la teva contrasenya:"
    ).pack()
    entry_pass = tk.Entry(finestra, width=30, show="*")
    entry_pass.pack(pady=5)

    error = etiqueta_error()

    def comprovar_login():
        correu = entry_email.get().strip()
        clau = entry_pass.get().strip()
        usuari = user.verificar_login(correu, clau)
        if usuari:
            mostrar_panell_principal(usuari)
        else:
            error.config(text="Email inexistent o contrasenya equivocada!")
    tk.Button(
        finestra, 
        text="Accedir", 
        width=15, 
        command=comprovar_login
    ).pack(pady=10)
    tk.Button(
        finestra,
        text="Tornar",
        width=15,
        command=pantalla_incial
    ).pack()

# Funció per poder inscriure's
def inscripcio():
    netejar_finestra()

    tk.Label(
        finestra,
        text="Crear un compte",
        font=("Arial", 14, "bold")
    ).pack(pady=15)

    tk.Label(
        finestra,
        text="Introdueix el teu nom:"
    ).pack()
    nom = tk.Entry(finestra, width=30)
    nom.pack(pady=5)

    tk.Label(
        finestra, 
        text="Introdueix el teu email;"
    ).pack()
    mail = tk.Entry(finestra, width=30)
    mail.pack(pady=5)

    tk.Label(
        finestra,
        text="Introdueix la teva contrasenya"
    ).pack()
    cont = tk.Entry(finestra, width=30)
    cont.pack(pady=5)

    error = etiqueta_error()

    def registrar():
        nom2 = nom.get().strip()
        mail2 = mail.get().strip()
        cont2 = cont.get().strip()

        if not nom2 or not mail2 or not cont2:
            error.config(text="Si us plau, omple tots els camps.")
            return

        if user.registrar_usuari(nom2, mail2, cont2):
           netejar_finestra()

           tk.Label(
               finestra,
               text="Compte creat correctament!",
               font=("Arial", 14, "bold"),
               fg="green"
           ).pack(pady=40)
           
           tk.Label(
                finestra,
                text="Les teves dades s'han guardat.\nJa pots iniciar sessió amb el teu compte",
                font=("Arial", 14, "bold")
           ).pack(pady=10)

           tk.Button(
               finestra,
               text="Tornar a l'inici",
               width=20,
               height=2,
               command=pantalla_incial
           ).pack(pady=20)

        else:
            error.config(text="Aquest email ja existeix!")

    tk.Button(
        finestra,
        text="Incriure's",
        width=15,
        command=registrar
    ).pack(pady=10)
    tk.Button(
        finestra,
        text="Tornar",
        width=15,
        command=pantalla_incial
    ).pack()

pantalla_incial()
finestra.mainloop()