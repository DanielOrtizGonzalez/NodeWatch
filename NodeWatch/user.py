# Codi per gestionar als usuaris

import hashlib
import sql

def encriptar(contrasenya):
    return hashlib.sha256(contrasenya.encode('utf-8')).hexdigest()

def registrar_usuari(nom, email, contrasenya):
    """
    Registra un nou usuari a la base de dades.
    
    Arguments que registra:
        nom (str): Nom de l'usuari.
        email (str): Email electrònic de l'usuari.
        contrasenya (str): Contrasenya de l'usuari.
    
    Retorna una bool: True si l'usuari s'ha registrat correctament, False en cas contrari.
    """
    if not nom or not email or not contrasenya:
        return False
    
    contrasenya_hash = encriptar(contrasenya)
    return sql.afegir_usuaris(nom, email, contrasenya_hash)

def verificar_login(email, contrasenya):

    usuari = sql.obtindre_per_mail(email)
    if usuari is None:
        return None

    contrasenya_hash = encriptar(contrasenya)
    if usuari["contrasenya"] == contrasenya_hash:
        return dict(usuari)
    return None