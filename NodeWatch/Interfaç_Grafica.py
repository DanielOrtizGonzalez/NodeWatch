#tkinter es un modul que permet crear interfaços grafiques
import tkinter as tk

finestra = tk.Tk()
resultat = tk.IntVar(value = None)
finestra.title("NodeWatch")
finestra.geometry("600x500")


def comprobació_dades(Hola, Adeu):
    return 1


def iniciar_sessio():
    error = 0
    tk.Label(finestra, text="Introdueix el teu email: ").grid(column=0, row=0, sticky="w")
    email = tk.Entry(finestra)
    email.grid(column=0, row=1)
    tk.Label(finestra, text="Introdueix la teva contrasenya: ").grid(column=0, row=2, sticky="w")
    contrasenya = tk.Entry(finestra)
    contrasenya.grid(column=0, row=3)
    tk.Button(finestra, text="Accedir", command=lambda: confirmació(email, contrasenya)).grid(column=1, row=1, sticky="e")
    etiqueta_error = tk.Label(finestra, text="Gmail inexistent o contrasenya equivocada!", fg="red")
    etiqueta_error.grid(column=3, row=2, sticky="w")
    etiqueta_error.grid_remove()
    while True:
        finestra.wait_variable(resultat)
        if resultat.get() == 1:
            return 1

        else:    
            
            
            etiqueta_error.grid()
            error += 1
            

#Aquesta funció serveix per veure que s'ha introduit un codi o per confirmar que esta a la base de dades, s'ha d'acabar
def confirmació(email, contrasenya):
    gmail = email.get().strip()
    clau = contrasenya.get().strip()
    if comprobació_dades(gmail, clau) == 1:
        resultat.set(1)
    else:
        resultat.set(None)
        

if iniciar_sessio():
    for widget in finestra.winfo_children():
        widget.destroy()
    tk.Label(finestra, text="Accedint a la base de dades...").grid(column=0, row=0, sticky="w")


finestra.mainloop()
<<<<<<< Updated upstream:NodeWatch/Interfaç_Grafica.py
>>>>>>> Stashed changes
=======
>>>>>>> Stashed changes:NodeWatch/web/interfaç_grafica.py
