#tkinter es un modul que permet crear interfaços grafiques
import tkinter as tk

finestra = tk.Tk()
finestra.title("NodeWatch")
<<<<<<< Updated upstream
finestra.geo
=======
finestra.geometry("600x500")


def comprobació_dades(Hola, Adeu):
    return 1


def iniciar_sessio():
    num = None
    error = 0
    while num == None:
        if error != 0:
            tk.Label(finestra, text="Gmail inexistent o contrasenya equivocada!").grid(column=3, row=2, sticky="w")
        tk.Label(finestra, text="Introdueix el teu email: ").grid(column=0, row=0, sticky="w")
        email = tk.Entry(finestra).grid(column=0, row=1)
        tk.Label(finestra, text="Introdueix la teva contrasenya: ").grid(column=0, row=2, sticky="w")
        contrasenya = tk.Entry(finestra).grid(column=0, row=3)
        num = tk.Button(finestra, text="Accedir", command=lambda: confirmació(email, contrasenya)).grid(column=1, row=1, sticky="e")
        error += 1
    return 1

#Aquesta funció serveix per veure que s'ha introduit un codi o per confirmar que esta a la base de dades, s'ha d'acabar
def confirmació(email, contrasenya):
    valor = None
    gmail = email.get().strip()
    clau = contrasenya.get().strip()
    if comprobació_dades(gmail, clau) != 1:
        """
        tk.Label(finestra, text="Gmail inexistent o contrasenya equivocada!").grid(column=3, row=2, sticky="w")
        tk.Label(finestra, text="Introdueix el teu email: ").grid(column=0, row=0, sticky="w")
        email = tk.Entry(finestra).grid(column=0, row=1)
        tk.Label(finestra, text="Introdueix la teva contrasenya: ").grid(column=0, row=2, sticky="w")
        contrasenya = tk.Entry(finestra).grid(column=0, row=3)
        """
        valor = 1

    return valor

if iniciar_sessio():
    print("Accedint a la base de dades...")
    tk.Label(finestra, text="Accedint a la base de dades...").grid(column=0, row=0, sticky="w")


finestra.mainloop()
>>>>>>> Stashed changes
