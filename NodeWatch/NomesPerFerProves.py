
import tkinter as tk

finestra = tk.Tk()
finestra.title("NodeWatch")
finestra.geometry("600x500")

def iniciar_sessio():
    tk.Label(finestra, text="Introdueix el teu email:").grid(column=0, row=0)
    email = tk.Entry(finestra)
    email.grid(column=0, row=1)

    tk.Label(finestra, text="Introdueix la teva contrasenya:").grid(column=0, row=2)
    contrasenya = tk.Entry(finestra, show="*")
    contrasenya.grid(column=0, row=3)

    tk.Button(
        finestra,
        text="Accedir",
        command=lambda: confirmació(email, contrasenya)
    ).grid(column=0, row=4)

def confirmació(email, contrasenya):
    gmail = email.get().strip()
    clau = contrasenya.get().strip()
    # Comprova les dades aquí
    return 1

iniciar_sessio()
finestra.mainloop()