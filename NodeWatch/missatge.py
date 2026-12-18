### Enviament de missatge al o als responsable dels sensors que han enviat dades incorrectes.

import sql
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Configuració de correu
SMTP_ACTIU = False # Canviar a True si es vol enviar correous reals.
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_EMISSOR = "nodewatch.alertes@gmail.com"
EMAIL_PASSWORD = "contrasenya"

# Enviament de correu al destinari gestor dels sensors
def enviar_correu(destinatari, assumpte, cos_html):
    # Primer de tot mirarem si els sensors tenen un responsable
    if not destinatari:
        print("[AVÍS] El sensor no té cap responsable amb correu assignat.")
        return False

    # Simulació d'enviament de correu electrònic si SMTP_ACTIU es False.
    if not SMTP_ACTIU:
        print("\n" + "="*60)
        print(f"Per a: {destinatari}")
        print(f"Assumpte: {assumpte}")
        print(f"Missatge:\n{cos_html}")
        print("="*60 + "\n")
        return True

    # Aqui podem veure la construcció del correu, la conexió i l'enviament del correu
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = assumpte
        msg["From"] = f"NodeWatch System <{EMAIL_EMISSOR}>"
        msg["To"] = destinatari
        msg.attach(MIMEText(cos_html, "html"))

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(EMAIL_EMISSOR, EMAIL_PASSWORD)
            server.sendmail(EMAIL_EMISSOR, destinatari, msg.as_string())
        return True
    except Exception as e:
        print(f"No s'ha pogut enviar el correu a {destinatari}: {e}")
        return False

# Crearem la funcio per crear les alertes als responsables i posteriorment enviar
def enviar_alerta_sensor(sensor, tipus_error, descripcio, valor_detectat=None):
    # Identificarem el destinatari, la data actual i el valor detectat en variables, per a que sigui més facil de treballar.
    destinatari = sensor.get("responsable_email")
    data_actual = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    val_str = f"{valor_detectat}" if valor_detectat is not None else "N/A"

    # Indicarem quin es l'assumpte del mail.
    assumpte = f"[Alerta NodeWatch] {tipus_error} al sensor {sensor['nom']} ({sensor['codi_sensor']})"

    # Indicarem tot el cos del missatges, indicant les dades dels sensors.
    cos = f"""
    <html>
     <body style="font-family: Arial, sans-serif; color: #333;">
        <h2 style="color: #d9534f;"> Anomalia detectada a NodeWatch</h2>
        <p>S'ha registrat una incidència en un dels dispositius monitoritzats:</p>
        <ul>
          <li><b>Sensor:</b> {sensor['nom']} (<code>{sensor['codi_sensor']}</code>)</li>
          <li><b>Ubicació:</b> {sensor['ubicacio']}</li>
          <li><b>Tipus d'error:</b> <span style="color: #d9534f;"><b>{tipus_error}</b></span></li>
          <li><b>Valor detectat:</b> {val_str} (Rang permès: {sensor['valor_min']} - {sensor['valor_max']})</li>
          <li><b>Detall:</b> {descripcio}</li>
          <li><b>Data i hora</b> {data_actual}</li>
        </ul>
        <p>Accedeix al panell de control de <b>NodeWatch</b> per revisar l'historial i marcar la incidència com a resolta.</p>
      </body>
    </html>
    """
    return enviar_correu(destinatari, assumpte, cos)

# Aquí crearem una funció que serveix per enviar un resum de les ultimes 24 hores dels sensors al seu responsable via mail.
def enviar_resum_24():
    # Primer de tot obrindrem les dades de tots el sensors.
    sensors = db.obtindre_tots_sensors()
    if not sensors:
        return

    # Crearem una variable per guardar el sensors del responsable en qüestió
    per_responsable = {}
    for s in sensors:
        s_dict = dict(s)
        email = s_dict.get("resposable_mail")
        if email:
            per_responsable.setdefault(email, []).append(s_dict)

    # Contruirem i enviarem el missatge.
    for email, llista_sensors in per_responsable.items():
        # Inicialitcem la cadena per anar guardant les files posteriors.
        files_html = ""
        # Indicarem la taula d'informació.
        for s in llista_sensors:
            color = "#28a745" if s["estat"] == "ACTIU" else "#dc3545"
            files_html += f"""
            <tr> 
              <td style="padding: 8px; border:1px solid #ddd;">{s['nom']} ({s['codi_sensor']})</td>
              <td style="padding: 8px; border:1px solid #ddd;">{s['ubicacio']}</td>
              <td style="padding: 8px; border:1px solid #ddd; color:{color};"><b>{s['estat']}</b></td>
              <td style="padding: 8px; border:1px solid #ddd;">{s['ultima_lectura'] or 'Sense dades'}</td>
            </tr>
            """

        # Inciquem quin és l'assumpte del missatge.
        assumpte = f"[NodeWatch] Informe diari d'estat de sensors ({datetime.now().strftime('%d/%m/%Y')})"
        # Indicarem el cos del missatge.
        cos = f"""
        <html>
          <body style="font-family: Arial, sans-serif;">
            <h2>Resum d'estat de les últimes 24 hores</h2>
            <table style="border-collapse: collapse; width: 100%;">
              <tr style="background-color: #f2f2f2;">
                <th style="padding:8px; border:1px solid #ddd;">Sensor</th>
                <th style="padding:8px; border:1px solid #ddd;">Ubicacio</th>
                <th style="padding:8px; border:1px solid #ddd;">Estat Actual</th>
                <th style="padding:8px; border:1px solid #ddd;">Última lectura</th>
              </tr>
              {files_html}
            </table>
          </body>
        </html>
        """
        # Enviarem el mail.
        enviar_correu(email, assumpte, cos)

