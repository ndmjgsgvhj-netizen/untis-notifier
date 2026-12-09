# Untis-Ausfall als Push-Nachricht

Prüft WebUntis regelmäßig (GitHub Actions) und schickt dir per ntfy eine Push-Nachricht aufs Handy, sobald eine Stunde oder ein Block entfällt. Jeder Ausfall wird nur einmal gemeldet.

## Einrichtung

### 1. ntfy auf dem Handy
1. App **ntfy** installieren (Android: Play Store oder F-Droid, iPhone: App Store).
2. In der App auf **+** tippen und ein Thema abonnieren. Nimm einen langen, zufälligen Namen, z. B. `untis-k3j9x2m4q8`. Jeder, der den Namen kennt, kann mitlesen, also nicht erraten lassen und nicht teilen.
3. Diesen Themennamen brauchst du gleich als Secret `NTFY_TOPIC`.

### 2. WebUntis-Daten herausfinden
Öffne WebUntis im Browser. Die Adresse sieht ungefähr so aus:
`https://nessa.webuntis.com/WebUntis/?school=Beispielschule#/basic/main`
- **UNTIS_SERVER** = der Teil nach `https://` bis zum ersten `/` (hier `nessa.webuntis.com`)
- **UNTIS_SCHOOL** = der Wert hinter `school=` (hier `Beispielschule`)
- **UNTIS_USER / UNTIS_PASSWORD** = dein WebUntis-Login

### 3. GitHub-Repository
1. Neues öffentliches Repository anlegen. `untis_notifier.py` hochladen.
2. Über *Add file → Create new file* die Datei `.github/workflows/untis.yml` anlegen und den Inhalt aus diesem Ordner einfügen.
3. Unter *Settings → Secrets and variables → Actions → New repository secret* diese fünf Secrets anlegen:
   `UNTIS_SERVER`, `UNTIS_SCHOOL`, `UNTIS_USER`, `UNTIS_PASSWORD`, `NTFY_TOPIC`
4. Unter *Actions* den Workflow „Untis Ausfall-Check" öffnen und mit **Run workflow** einmal von Hand starten. In den Logs siehst du, ob alles klappt.

## Hinweise
- **Öffentlich oder privat?** Private Repos haben nur 2000 Gratis-Minuten pro Monat. Bei 5-Minuten-Takt reicht das nicht ganz (Zeitplan dann auf `*/15` stellen). Öffentliche Repos haben unbegrenzt Minuten. Deine Zugangsdaten liegen als Secrets und sind nicht einsehbar. Bei öffentlichen Repos pausiert GitHub geplante Workflows nach 60 Tagen ohne Aktivität im Repo; dann einmal in *Actions* wieder aktivieren.
- **Takt:** 5 Minuten ist das Minimum bei GitHub. Zu Stoßzeiten starten die Läufe oft verspätet (teils 10 bis 20 Minuten).
- **Zeitplan:** Die Cron-Zeit ist UTC. `5-14` deckt in Winter- und Sommerzeit die Schulzeit ab.
- **Vertretungen:** In `untis.yml` `NOTIFY_SUBSTITUTIONS` auf `"1"` setzen, um auch Änderungen zu melden.
- **Falls der Login scheitert:** Manche Schulen sperren die JSON-API für Schüler-Accounts. Die Fehlermeldung steht dann im Workflow-Log.
