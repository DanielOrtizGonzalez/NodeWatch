# NodeWatch

NodeWatch és una aplicació web desenvolupada en Python dissenyada per a la supervisió automatitzada i la detecció d'anomalies en xarxes de sensors (ambientals, de telecomunicacions o domòtica).

En infraestructures on múltiples dispositius conviuen alhora generan fluxos continus de dades, la revisió manual es fa tediosa. NodeWatch centralitza la recepció d'aquestes lectures, calida el correcte funcionament inicial de cada sensor i analitza els patrons en temps real per identificar falles silencioses, sensors bloquejats o pics anòmals abans que provoquin caigudes del servei.

---

## Característiques principals

<ul type="caracteristiques">
 <li><strong>Validació automàtica d'inici:</strong> Analitza les primeres 30 lectures d'un sensor nou per certificar que transmet a temps, dins de rang i amb variabilitat abans de marcar-lo com actiu</li>
 <li><strong>Detecció d'anomalies en temps real:</strong> Identifica valors fora de límit, pics estadístics, sensors penjats i falles sinlecioses</li>
 <li><strong>Sistema d'alertes:</strong> Notifica automàticament al responsable del sistema quan es detecta una incidència o s'emet l'informe diari d'estat.</li>
 <li><strong>Panell de control web:</strong> Interfície amb accés protegiut per credencials per consultar l'estat actual de cada dispositiu, l'historial de lectures, els gràfics i el registre d'alertes.</li>
</ul>