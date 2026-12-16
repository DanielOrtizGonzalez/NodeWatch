### Codi per afegir sensors

import sql

def registrar_sensor(codi_sensor, nom, tipus, ubicacio, valor_min, valor_max, interval_segons, responsable_id):

    #Comprobem que els valors siguin float
    try:
        v_min = float(valor_min)
        v_max = float(valor_max)
        interval = int(interval_segons)
    except ValueError:
        return{"ok": False, "missatge": "Els valors mínim, màxim i interval han estat mal introduits"}

    #Comprobem que les especificacions estan ben agafade
    if v_min >= v_max:
        return{"ok": False, "missatge": "El valor mínim ha de ser inferior al valor màxim."}

    if interval <= 0:
        return{"ok": False, "missatge": "L'interval d'enviament ha de ser major que 0 segons."}

    #Creem l'identificador per la base de dades
    sensor_id = sql.afegir_sensors(
        codi_sensor.strip(),
        nom.strip(),
        tipus.strip(),
        ubicacio.strip(),
        v_min,
        v_max,
        interval,
        responsable_id
    )

    
    if sensor_id is None:
        return{"ok": False, "missatge": f"Ja existeix in sensors amb el codi '{codi_sensor}'"}

    return{
        "ok": True,
        "sensor_id": sensor_id,
        "missatge": f"Sensor '{nom}' registrat correctament. Esperant 30 lectures inicials per validar-lo"
    }

def llistar_sensors():
    return[dict(s) for s in sql.obtindre_tots_sensors()]