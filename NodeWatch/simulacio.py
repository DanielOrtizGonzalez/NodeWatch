# Aquest fitxer servira per a la simulació y verificació de sensors.

import random
import time
from datetime import datetime
import sql
import sensors

# Sensors de prova per verificar el funcionament del programa.
sensors_prova = [
    {
        "codi": "TEMP_01",
        "nom": "Temperatura Rack A",
        "tipus": "Temperatura",
        "ubicacio": "Sala Servidors 1",
        "min": 18.0,
        "max": 28.0,
        "interval": 5
    },
    {
        "codi": "HUM_01",
        "nom": "Humitat Rack A",
        "tipus": "Humitat",
        "ubicacio": "Sala Servidors 1",
        "min": 30.0,
        "max": 60.0,
        "interval": 5
    },
    {
        "codi": "PRESS_01",
        "nom": "Pressió Refrigeració",
        "tipus": "Pressió",
        "ubicacio": "Planta Baixa",
        "min": 1.0,
        "max": 2.5,
        "interval": 5
    },
    {
        "codi": "VOLT_01",
        "nom": "Voltatge SAI Principal",
        "tipus": "Voltatge",
        "ubicacio": "Quadre Elèctric",
        "min": 220.0,
        "max": 240.0,
        "interval": 4
    },
    {
        "codi": "VIBR_01",
        "nom": "Vibració Ventilador",
        "tipus": "Vibració",
        "ubicacio": "Rack B",
        "min": 0.0,
        "max": 5.0,
        "interval": 6
    },
    {
        "codi": "CO2_01",
        "nom": "Qualitat Aire (CO2)",
        "tipus": "CO2",
        "ubicacio": "Oficina Tècnica",
        "min": 400.0,
        "max": 1000.0,
        "interval": 10
    }
]

# Crearem aquesta funció per fer sensors de prova.
def crear_sensors(usuari_id=1):

    existents = {s["codi_sensor"] for s in sql.obtindre_tots_sensors()}
    creats = 0

    for s in sensors_prova:
        if s["codi"] not in existents:
            res = sensors.registrar_sensor(
                s["codi"],
                s["nom"],
                s["tipus"],
                s["ubicacio"],
                s["min"],
                s["max"],
                s["interval"],
                usuari_id
            )
            if res["ok"]:
                creats += 1
                print(f"Sensor creat: {s['codi']} ({s['nom']})")

    if creats == 0:
        print("Tots els sensor de prova ja eisteixen a la base de dades.")

# Funció per a la creació de valors simulats.
def generar_valors(v_min, v_max):

    dau = random.random()

    if dau < 0.75:
        valor = round(random.uniform(v_min, v_max), 2)
        return valor, "ACTIU", None

    elif dau < 0.90:
        marge = max((v_max - v_min) * 0.3, 1.0)
        if random.choice([True, False]):
            valor = round(v_max + random.uniform(0.5, marge), 2)
            motiu = f"Valor massa alt ({valor} > màx {v_max})"
        else:
            valor = round(v_min - random.uniform(0.5, marge), 2)
            motiu = f"Valor massa baix ({valor} < mín {v_min})"
        return valor, "DEFECTUOS", motiu

    else:
        return None, "SENSE_DADES", "No s'han rebut dades del sensor"

# Funció per a la generació de lectures i alertes.
def executar_simulació(interval_segons = 3):
    
    print("=" * 50)
    print("Iniciant simulació de sensors NodeWatch...")
    print("Prem Ctrl+C per aturar la simulació.")
    print("=" * 50)

    crear_sensors()

    try:
        while True:
            llista_sensors = sql.obtindre_tots_sensors()
            ara = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            for s in llista_sensors:
                valor, estat, motiu = generar_valors(s["valor_min"], s["valor_max"])

                # Guardar la lectura a la BD
                if valor is not None:
                    es_anomalia = 1 if estat == "DEFECTUOS" else 0
                    sql.guardar_lectura(s["id"], valor, es_anomalia, ara)

                # Actualitzar l'estat del sensor
                if hasattr(sql, "actualitzar_estat_sensor"):
                    sql.actualitzar_estat_sensor(s["id"], estat, ara if valor is not None else s["ultima_lectura"])

                # Guardar l'alerta a la BD 
                if motiu:
                    tipus_error = "FORA_DE_RANG" if estat == "DEFECTUOS" else "SENSE_DADES"
                    sql.guardar_alerta(s["id"], tipus_error, motiu, valor)

                val_txt = f"{valor}" if valor is not None else "---"
                print(f"[{ara}] {s['codi_sensor']:8} | {s['tipus']:11} | Valor: {val_txt:7} | Estat: {estat}")

            print("-" * 50)
            time.sleep(interval_segons)

    except KeyboardInterrupt:
        print("\nSimulació aturada per l'usuari")

if __name__ == "__main__":
    executar_simulació(interval_segons=3)