import sqlite3
from datetime import datetime

NOMBRE_DB = "NodeWatch.db"

conn = sqlite3.connect(NOMBRE_DB)

def connectar():
    # Retorna una connexió activa a la base de dades

    conn = sqlite3.connect(NOMBRE_DB)

    conn.row_factory = sqlite3.Row

    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def inicialitzar_db():
    # Crear les tables si encara no existeixen

    with connectar() as conn:
        cursor = conn.cursor()

        # Creació de la Taula d'usuaris
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS usuaris (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                contrasenya TEXT NOT NULL,
                data_creacio TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

        # Creació de la Taula de sensors
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sensors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codi_sensor TEXT UNIQUE NOT NULL,
                nom TEXT NOT NULL,
                tipus TEXT NOT NULL,
                ubicacio TEXT NOT NULL,
                valor_min REAL NOT NULL,
                valor_max REAL NOT NULL,
                interval_segons INTEGER NOT NULL,
                estat TEXT DEFAULT 'CALIBRANT',
                mitjana_base REAL DEFAULT 0.0,
                desviacio_base REAL DEFAULT 0.0,
                responsable_id INTEGER,
                data_registre TEXT DEFAULT CURRENT_TIMESTAMP,
                ultima_lectura TEXT,
                FOREIGN KEY (responsable_id) REFERENCES usuaris(id)    
                )
            """)

        # Creació de la Taula de lectures
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS lectures (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sensor_id INTEGER NOT NULL,
                valor REAL NOT NULL,
                es_anomalia INTEGER DEFAULT 0,
                data_hora TEXT NOT NULL,
                FOREIGN KEY (sensor_id) REFERENCES sensors(id) ON DELETE CASCADE
                )
            """)

        # Creació de la Taula d'alertes
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alertes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sensor_id INTEGER NOT NULL,
                tipus_error TEXT NOT NULL,
                descripcio TEXT NOT NULL,
                valor_detectat REAL,
                resolta INTEGER DEFAULT 0,
                data_hora TEXT NOT NULL,
                FOREIGN KEY (sensor_id) REFERENCES sensors(id) ON DELETE CASCADE
                )
            """)
        conn.commit()

# Funcions per als usuaris a la base de dades, afegir, trobar, mostrar tots.
def afegir_usuaris(nom, email, contrasenya_hash):

    try:
        with connectar() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO usuaris (nom, email, contrasenya) VALUES (?, ?, ?)",
                (nom, email, contrasenya_hash)
            )
            conn.commit()
            return True
    except sqlite3.IntegrityError:
        return False

def obtindre_per_mail(email):

    with connectar() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM usuaris WHERE email = ?",
            (email,)
        )
        return cursor.fetchone()

def obtindre_tots_usuaris():
    with connectar() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, nom, email, data_creacio FROM usuaris"
            )
        return cursor.fetchall()


# Funcions per als sensors a la base de dades, trobar, afegir, eliminar, etc.
def afegir_sensors(codi_sensor, nom, tipus, ubicacio, valor_min, valor_max, interval_segons, responsable_id):
    try:
        with connectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO sensors
                (codi_sensor, nom, tipus, ubicacio, valor_min, valor_max, interval_segons, responsable_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (codi_sensor, nom, tipus, ubicacio, valor_min, valor_max, interval_segons, responsable_id))
            conn.commit()
            return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None

def obtindre_tots_sensors():
    with connectar() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT s.*, u.nom AS responsable_nom, u.email AS responsable_email
            FROM sensors s
            LEFT JOIN usuaris u ON s.responsable_id = u.id
        """)
        return cursor.fetchall()

def obtindre_sensor_codi(codi_sensor):
    with connectar() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT s.*, u.nom AS responsable_nom, u.email AS responsable_email
            FROM sensors s
            LEFT JOIN usuaris u ON s.responsable_id = u.id
            WHERE s.codi_sensor = ?
        """, (codi_sensor))
        return cursor.fetchone()

def obtindre_sensor_usuari(usuari_id):
    with connectar() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM sensors WHERE id = ?", (usuari_id,))
        return cursor.fetchall()

def actualitzar_estat_sensor(sensor_id, nou_estat, mitjana=None, desviacio=None):
    with connectar() as conn:
        cursor = conn.cursor()
        if mitjana is not None and desviacio is not None:
            cursor.execute("""
                UPDATE sensors
                SET estat = ?, mitjana_base = ?, desviacio_base = ?
                WHERE id = ?
            """, (nou_estat, mitjana, desviacio, sensor_id))
        else:
            cursor.execute(
                """UPDATE sensors SET estat = ? WHERE id = ?""",
                (nou_estat, sensor_id)
                )
        conn.commit()

def eliminar_sensor(sensor_id):
    with connectar() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            DELETE FROM sensors WHERE id = ?
        """, (sensor_id))
        conn.commit()

# Funcions per a les lectures i les alertes
def guardar_lectura(sensor_id, valor, es_anomalia=0, data_hora=None):
    if data_hora is None:
        data_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with connectar() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO lectures (sensor_id, valor, es_anomalia, data_hora) VALUES (?, ?, ?, ?)
        """, (sensor_id, valor, es_anomalia, data_hora))
        cursor.execute("""
            UPDATE sensors SET ultima_lectura = ? WHERE id = ?
        """, (data_hora, sensor_id))
        conn.commit()

def obtindre_ultimes_lectures(sensor_id, limit=50):
    with connectar() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM lectures
            WHERE sensor_id = ?
            ORDER BY id DESC LIMIT ?
        """, (sensor_id, limit))

        return list(reversed(cursor.fetchall()))

def guardar_alerta(sensor_id, tipus_error, descripcio, valor_detectat=None):
    data_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with connectar() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO alertes (sensor_id, tipus_error, descripcio, valor_detectat, data_hora)
            VALUES (?, ?, ?, ?, ?)
        """, (sensor_id, tipus_error, descripcio, valor_detectat, data_hora))
        conn.commit()

def obtindre_alertes(nomes_pendents=False):
    with connectar() as conn:
        cursor = conn.cursor()
        query = """
            SELECT a.*, s.nom AS sensor_nom, s.codi_sensor, s.ubicacio
            FROM alertes a
            JOIN sensors s ON a.sensor_id = s.id
        """
        if nomes_pendents:
            query += " WHERE a.resolta = 0"
        query += " ORDER BY a.id DESC"
        cursor.execute(query)
        return cursor.fetchall()

def resoldre_alerta(alerta_id):
    with connectar() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE alertes SET resolta = 1 WHERE id = ?
        """, (alerta_id))
        conn.commit()

def obtindre_estadistiques_sensor(sensor_id):
    with connectar() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                SUM(CASE WHEN es_anomalia = 0 THEN 1 ELSE 0 END) AS vegades_actiu,
                SUM(CASE WHEN es_anomalia = 1 THEN 1 ELSE 0 END) AS vegades_defectuos
            FROM lectures
            WHERE sensor_id = ?
        """, (sensor_id,))
        fila = cursor.fetchone()
        return{
            "actiu": fila["vegades_actiu"] or 0,
            "defectuos": fila["vegades_defectuos"] or 0
        }

def temps_sense_fallar(sensor_id):
    with connectar() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT data_hora FROM alertes
            WHERE sensor_id = ?
            ORDER BY id DESC LIMIT 1
        """, (sensor_id,))
        fila = cursor.fetchone()

    if not fila:
        return "Mai ha fallat!"

    ultima_falla = datetime.strptime(fila["data_hora"], "%Y-%m-%d %H:%M:%S")
    diferencia = datetime.now() - ultima_falla

    segons_total = int(diferencia.total_seconds())
    hores = segons_total // 3600
    minuts = (segons_total % 3600) // 60
    segons = segons_total % 60

    return f"{hores}h {minuts}m {segons}s"