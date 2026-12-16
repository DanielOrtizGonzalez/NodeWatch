### Gestió de fitxers i directoris que arriben dels sensors i que s'han de processar.

import sql
import os
import json
import csv
from datetime import datetime

carpeta_informes = "informes"

# Crearem aquesta funció per asegurar-nos de que el directori ja esta creat, sino es el cas que el crei.
def assegurar_carpeta():
    if not os.path.exists(carpeta_informes):
        os.makedirs(carpeta_informes)

# Crearem aquesta funció per crear l'informe del sensor.
def generar_informe_incial(sensor, resultat_validacio, mitjana, desviacio, lectures_valors):
    # Primer cridarem a la funció per veure si el directori existeix.
    assegurar_carpeta()
    data_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    # Fem la construcció de la ruta del fitxer.
    nom_fitxer = f"{carpeta_informes}/informe_{sensor['codi_sensor']}_{data_str}.json"

    # Crearem l'informe del sensor.
    informe = {
        "titol": "Informe d'Incorporació i Validació de Sensors",
        "data_generació": datetime.now().strftime("%Y%m%d_%H%M%S"),
        "sensor": {
            "codi": sensor["codi_sensor"],
            "nom": sensor["nom"],
            "tipus": sensor["tipus"],
            "ubicacio": sensor["ubicacio"],
            "rang_configurat": {
                "minim": sensor["valor_min"],
                "maxim": sensor["valor_max"]
            },
            "interval_segons": sensor["interval_segons"]
        },
        "resultat_prova_30_lectures": {
            "estat_final": "ACTIU" if resultat_validacio else "DEFECTUOS",
            "total_lectures_analitzades": len(lectures_valors),
            "mitjana_inicial": round(mitjana, 4),
            "desviacio_estandard_inicial": round(desviacio, 4),
            "mostra_valors": lectures_valors
        }
    }

    with open(nom_fitxer, "w", encoding="utf-8") as f:
        json.dump(informe, f, indent=4, ensure_ascii=False)

    print(f"Informe inicial generat: {nom_fitxer}")
    return nom_fitxer

# Crearem aquesta funció per poder obtenir les ultimes 500 lectures d'un sensor.
def exportar_lectures_csv(sensor_id, ruta_sortida="export_lectures.csv"):
    # Demana les ultimes 500 dades del sensor.
    lectures = sql.obtindre_ultimes_lectures(sensor_id, limit=500)
    # Obrirem el fitxer per crear o sobrescriure el fitxer.
    with open(ruta_sortida, "w", newline="", encoding="utf-8") as f:
        write = csv.writer(f)
        write.writerow(["ID", "Sensor_ID", "Valor", "Es_Anomalia", "Data_Hora"])
        for l in lectures:
            # Obte les 5 dades de cada lectura i les escriu com una nova fila en el fitxer.
            write.writerow([l["id"], l["sensor_id"], l["valor"], l["es_anomalia"], l["data_hora"]])
    return ruta_sortida