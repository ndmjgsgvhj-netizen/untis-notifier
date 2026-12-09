# Untis-Ausfall per WhatsApp

Prüft WebUntis regelmäßig (GitHub Actions) und schickt dir per CallMeBot eine WhatsApp, sobald eine Stunde oder ein Block entfällt. Jeder Ausfall wird nur einmal gemeldet.

## Einrichtung

### 1. CallMeBot aktivieren
Die aktuelle Anleitung steht auf https://www.callmebot.com/blog/free-api-whatsapp-messages/ (die Bot-Nummer ändert sich manchmal, deshalb dort nachsehen).
Kurz: Bot-Nummer als Kontakt speichern, ihr per WhatsApp den dort genannten Aktivierungssatz schicken, dann bekommst du einen **API-Key**.

### 2. WebUntis-Daten herausfinden
Öffne WebUntis im Browser. Die Adresse sieht ungefähr so aus:
`https://nessa.webuntis.com/WebUntis/?school=IGS-Stade#/basic/main`
- **UNTIS_SERVER** = der Teil nach `https://` bis zum ersten `/` (hier `nessa.webuntis.com`)
- **UNTIS_SCHOOL** = der Wert hinter `school=` (hier `IGS-Stade`)
- **UNTIS_USER / UNTIS_PASSWORD** = dein WebUntis-Login

### 3. GitHub-Repository
1. Neues Repository anlegen und alle Dateien dieses Ordners hochladen (inkl. `.github/workflows/untis.yml`).
2. Unter *Settings → Secrets and variables → Actions → New repository secret* diese sechs Secrets anlegen:
   `UNTIS_SERVER`, `UNTIS_SCHOOL`, `UNTIS_USER`, `UNTIS_PASSWORD`, `CALLMEBOT_PHONE` (mit +49 …), `CALLMEBOT_APIKEY`
3. Unter *Actions* den Workflow „Untis Ausfall-Check" öffnen und mit **Run workflow** einmal von Hand starten. In den Logs siehst du, ob alles klappt.

## Hinweise
- **Öffentlich oder privat?** Private Repos haben nur 2000 Gratis-Minuten pro Monat. Bei 5-Minuten-Takt reicht das nicht ganz (Zeitplan dann auf `*/15` stellen). Öffentliche Repos haben unbegrenzt Minuten. Deine Zugangsdaten liegen als Secrets und sind nicht einsehbar, im Code steht nichts Persönliches. Bei öffentlichen Repos pausiert GitHub geplante Workflows nach 60 Tagen ohne Aktivität im Repo; dann einmal in *Actions* wieder aktivieren.
- **Takt:** 5 Minuten ist das Minimum bei GitHub. Zu Stoßzeiten starten die Läufe oft verspätet (teils 10 bis 20 Minuten).
- **Zeitplan:** Die Cron-Zeit ist UTC. `5-14` deckt in Winter- und Sommerzeit die Schulzeit ab.
- **Vertretungen:** In `untis.yml` `NOTIFY_SUBSTITUTIONS` auf `"1"` setzen, um auch Änderungen zu melden.
- **Falls der Login scheitert:** Manche Schulen sperren die JSON-API für Schüler-Accounts. Die Fehlermeldung steht dann im Workflow-Log.
