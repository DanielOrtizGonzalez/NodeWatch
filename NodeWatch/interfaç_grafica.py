#############################################################################
#En principi el codi funciona be, nomes falten les funcions per comprobar que existeix l'usuari i per guardar l'usuari, que han d'estar a la carpeta sql
#############################################################################

#tkinter es un modul que permet crear interfaços grafiques
import tkinter as tk
from sql import afegir_usuaris

finestra = tk.Tk()
resultat = tk.IntVar(value = None)
finestra.title("NodeWatch")
finestra.geometry("600x500")
acció = tk.IntVar(value = None)

#S'ha d'acabar la funció, es necesita accedir a la base de dades
def comprobació_dades(Hola, Adeu):
    return 1

#Aquesta funció serveix per iniciar sessió, mostrant per pantalla els widgets per introduir l'email, la contrasenya i un boto per accedir, tambe comproba que les credencials existeixin.
def iniciar_sessio():
    
    #Serveix per borrar els widgets de la finestra
    for widget in finestra.winfo_children():
        widget.destroy()
    #=============================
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
        if resultat.get() == 0:
            return 1

        else:    
            
            
            etiqueta_error.grid()
            
            

#Aquesta funció serveix per confirmar que esta a la base de dades, s'ha d'acabar
def confirmació(email, contrasenya):
    gmail = email.get().strip()
    clau = contrasenya.get().strip()
    if comprobació_dades(gmail, clau) == 1:
        resultat.set(0)
    else:
        resultat.set(1)


#Aquesta funcio agafa les dades de l'usuari per comprobar que encara no s'ha inscrit i per guardarles a la base de dades
def inscripció():
    #Serveix per borrar els widgets de la finestra
    for widget in finestra.winfo_children():
        widget.destroy()
    #=============================00
    tk.Label(finestra, text="Introdueix el teu nom: ").grid(column=0, row=0, sticky="w")
    nom = tk.Entry(finestra)
    nom.grid(column=0, row=1)
    tk.Label(finestra, text="Introdueix el teu email: ").grid(column=0, row=2, sticky="w")
    email = tk.Entry(finestra)
    email.grid(column=0, row=3)
    tk.Label(finestra, text="Introdueix la teva contrasenya: ").grid(column=0, row=4, sticky="w")
    contrasenya = tk.Entry(finestra)
    contrasenya.grid(column=0, row=5)
    tk.Button(finestra, text="Accedir", command=lambda: confirmació(email, contrasenya)).grid(column=0, row=6, sticky="e")
    etiqueta_error = tk.Label(finestra, text="Gmail ja existeix", fg="red")
    etiqueta_error.grid(column=3, row=2, sticky="w")
    etiqueta_error.grid_remove()
    while True:
        finestra.wait_variable(resultat)
        if resultat.get() == 1:
            afegir_usuaris(nom, email, contrasenya)
            return 1

        else:    
            
            etiqueta_error.grid()
            

    
#Aquesta funció crea la pantalla inicial on es pregunta si es vol iniciar sessió, o si es el primer cop, inscriures
def pantalla_inicial():
    tk.Button(finestra, text="Iniciar sessió", command=lambda: acció.set(1)).grid(column=0, row=0)
    tk.Button(finestra, text="Inscriures", command=lambda: acció.set(0)).grid(column=0, row=1)
    finestra.wait_variable(acció)
    if acció.get() == 1:
        return 1
    elif acció.get() == 0:
        return 0


#El seguent bloc es el codi principal de la finestra, de moment nomes recull les dades per iniciar sessió o per inscriures
######################################


if pantalla_inicial():
    if iniciar_sessio():
        for widget in finestra.winfo_children():
            widget.destroy()
        tk.Label(finestra, text="Accedint a la base de dades...").grid(column=0, row=0, sticky="w")
elif pantalla_inicial() == 0:
    if inscripció():
        for widget in finestra.winfo_children():
            widget.destroy()
        tk.Label(finestra, text="T'has inscrit correctament").grid(column=0, row=0, sticky="w")
    



finestra.mainloop()
######################################