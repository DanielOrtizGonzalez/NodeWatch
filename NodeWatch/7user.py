# Codi per gestionar als usuaris

import sql

def registrar_usuari(nom, correu, contrasenya):
    """
    Registra un nou usuari a la base de dades.
    
    Arguments que registra:
        nom (str): Nom de l'usuari.
        correu (str): Correu electrònic de l'usuari.
        contrasenya (str): Contrasenya de l'usuari.
    
    Retorna una bool: True si l'usuari s'ha registrat correctament, False en cas contrari.
    """
    return sql.afegir_usuaris(nom, correu, contrasenya)