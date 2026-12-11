import sqlite3

NOMBRE_DB = "NodeWatch.db"

conn = sqlite3.connect(NOMBRE_DB)

def connectar():
    # Retorna una connexió activa a la base de dades

    conn = sqlite3.connect(NOMBRE_DB)

    conn.row_factory = sqlite3
    return conn

def inicialitzar_db():
    # Crear les tables si encara no existeixen

    with connectar() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS usuaris (
                if INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL
                contrasenya TEXT NOT NULL
                )
            """)

def afegir_usuaris(nom, email, contrasenya):
    with connectar() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO usuaris (nombre, email, contrasenya) VALUES (?, ?, ?)"
        )

def obtindre_usuaris():
    with connectar() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM usuaris")
        return cursor.fetchall()
