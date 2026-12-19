### Codi per gestionar els sensors i les dades que aquests generen i comprovar que funcionen correctament.

import sql
import statistics
from datetime import datetime
import missatge
import fitxers

lectures_calibracio = 30
finestra_analisi = 50
lectures_bloqueig = 20

# Aquesta funció serveix per registrar i enviar el mail per les alertes.
def registrar_i_notificar_anomalia(sensor, tipus_error, descripcio, valor=None):
    sql.guardar_alerta(sensor["id"], tipus_error, descripcio, valor)
    missatge.enviar_alerta_sensor(sensor, tipus_error, descripcio, valor)

# Aquesta funció serveis per fer la comprovació de que el sensor no doni dades fora de rang, que siguin similars.
# Si pasa aquestes proves indicar que esta ACTIU i guardar les dades i si es el contrari DEFECTUOS i enviar avis.
def validar_calibracio_inicial(sensor, lectures_row):

    valor = [row["valor"] for now in lectures_row]
    v_min = sensor["valor_min"]
    v_max = sensor["valor_max"]

    fora_de_rang = any(v < v_min or v > v_max for v in valor)
    totes_iguals = len(set(valor)) == 1

    mitjana = statistics.mean(valor)
    desviacio = statistics.stdev(valor) if len(valor) > 1 else 0.0

    if fora_de_rang or totes_iguals:
        motiu = "lectures fora del rang configurat" if fora_de_rang else "totes les 30 lectures són idèntiques (sensor bloquejat)"
        sql.actualitzar_estat_sensor(sensor["id"], "DEFECTUOS", mitjana, desviacio)
        registrar_i_notificar_anomalia(
            sensor,
            "FALLA_INCIAL",
            f"El senor ha fallat la validació incial de 30 lectures: {motiu}"
        )
        fitxers.generar_informe_incial(sensor, False, mitjana, desviacio, valor)
        print(f"Sensor {sensor['codi_sensor']} marcat com a DEFECTUÓS ({motiu}).")
    else:
        sql.actualitzar_estat_sensor(sensor["id"], "ACTIU", mitjana, desviacio)
        fitxers.generar_informe_incial(sensor, True, mitjana, desviacio, valor)
        print(f"Sensor {sensor['codi_sensor']} VALIDAT i marcat com a ACTIU (Mitjana: {mitjana:.2f}, Desv: {desviacio:.2f})")

# Aquesta funció mirara si el sensor esta calibrat o si te alguna anomalia.
def processar_nova_lectura(codi_sensor, valor, data_hora=None):
    # Actualitzar la lectura del sensor i comprovar si hi ha anomalies
    
    sensor_row = sql.obtindre_sensor_codi(codi_sensor)
    if sensor_row is None:
        print(f"[IGNORAT] Lectura rebuda d'un sensor no registrat: {codi_sensor}")
        return{"ok": False, "motiu": "Sensor no registrat"}

    sensor = dict(sensor_row)

    try:
        valor_num = float(valor)
    except ValueError:
        return{"ok": False, "motiu": "Valor no numèric"}

    if data_hora is None:
        data_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if sensor["estat"] == "SENSE_DADES":
        sql.actualitzar_estat_sensor(sensor["id"], "ACTIU")
        sensor["estat"] = "ACTIU"

    if sensor["estat"] == "CALIBRANT":
        sql.guardar_lectura(sensor["id"], valor_num, es_anomalia=0, data_hora=data_hora)
        lectures = sql.obtindre_ultimes_lectures(sensor["id"], limit=lectures_calibracio)

        if len(lectures) >= lectures_calibracio:
            validar_calibracio_inicial(sensor, lectures)
        else:
            print(f"Calibrant {codi_sensor}: {len(lectures)}/{lectures_calibracio} lectures rebudes.")
        return {"ok": True, "estat": "CALIBRANT"}

    lectures_previes = sql.obtindre_ultimes_lectures(sensor["id"], limit=finestra_analisi)
    valors_previs = [row["valor"] for row in lectures_previes]

    anomalia_detectada = None
    descripcio = ""

    # Comprovacio si esta fora de rang.
    if valor_num < sensor["valor_min"] or valor_num > sensor["valor_max"]:
        anomalia_detectada = "FORA_DE_RANG"
        descripcio = f"Valor {valor_num} fora dels límits [{sensor['valor_min']}, {sensor['valor_max']}]."

    # Comprovació de si te pics.
    elif len(valors_previs) >= 10:
        mitjana = statistics.mean(valors_previs)
        desviacio = statistics.stdev(valors_previs)

        if desviacio > 0.0001 and abs(valor_num - mitjana) > (3 * desviacio):
            anomalia_detectada = "PIC"
            descripcio = f"Pic anòmal detectat: valor {valor_num} s'allunya més de 3 de la mitjana ({mitjana:.2f} +- {desviacio:.2f})."

    # Comprovació de si el sensor esta bloquejat.
    if anomalia_detectada is None and len(valors_previs) >= (lectures_bloqueig - 1):
        ultims_20 = valors_previs[-(lectures_bloqueig - 1):] + [valor_num]
        if len(set(ultims_20)) == 1:
            anomalia_detectada = "SENSOR_BLOQUEJAT"
            descripcio = f"El sensor porta {lectures_bloqueig} lectures consecutives repetint el mateix valor ({valor_num})."

    # Guardarem la lectura si ha sigut anomalia o no.
    es_anomalia = 1 if anomalia_detectada else 0
    sql.guardar_lectura(sensor["id"], valor_num, es_anomalia=es_anomalia, data_hora=data_hora)

    if anomalia_detectada:
        print(f"ANOMALIA [{anomalia_detectada}] a {codi_sensor}: {descripcio}")
        registrar_i_notificar_anomalia(sensor, anomalia_detectada, descripcio, valor_num)

    return {"ok": True, "anomalia": anomalia_detectada}

# Comprovacio cada 10 segons de que els sensors estiguin actius.
def comprovar_sensors_desconnectats():

    sensors = sql.obtindre_tots_sensors()
    ara = datetime.now()

    for s_row in sensors:
        sensor = dict(s_row)

        # Ara comprovarem els sensors actius que ja hagin enviat alments una lectura.
        if sensor["estat"] == "ACTIU" and sensor["ultima_lectura"]:
            ultima = datetime.strptime(sensor["ultima_lectura"], "%Y-%m-%d %H:%M:%S")
            segons_sense_dades = (ara - ultima).total_seconds()
            limit_temps = 3 * sensor["interval_segons"]

            if segons_sense_dades > limit_temps:
                sql.actualitzar_estat_sensor(sensor["id"], "SENSE_DADES")
                descripcio = f"Fa {int(segons_sense_dades)}s que no es reben dades (límit màxim: {limit_temps})."
                print(f"DESCONNEXIÓ a {sensor['codi_sensor']}: {descripcio}")
                registrar_i_notificar_anomalia(sensor, "SENSE_DADES", descripcio)

