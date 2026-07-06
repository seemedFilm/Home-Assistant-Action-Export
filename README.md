# Home Assistant Actions Exporter

Dieses Tool exportiert alle verfügbaren Actions/Services aus Home Assistant in verschiedenen Formaten.

## Voraussetzungen

```bash
pip install aiohttp
```

## Verwendung

### Methode 1: Interaktiv

```bash
python export_actions.py
```

Das Skript fragt dann nach:
- Home Assistant URL (z.B. `http://homeassistant.local:8123`)
- Long-lived Access Token

### Methode 2: Mit Parametern

```bash
python export_actions.py <HA_URL> <TOKEN>
```

Beispiel:
```bash
python export_actions.py http://192.168.1.100:8123 eyJhbGciOiJ...
```

## Token erstellen

1. In Home Assistant einloggen
2. Auf dein Profil klicken (unten links)
3. Runterscrollen zu "Sicherheit"
4. Unter "Long-lived access tokens" auf "Token erstellen" klicken
5. Namen eingeben und Token kopieren

## Ausgabeformate

Das Tool erstellt drei Dateien:

### 1. `ha_actions.json`
Vollständige JSON-Datei mit allen Details:
- Domain und Service-Name
- Beschreibungen
- Parameter mit Typen
- Beispiele
- Target-Informationen

### 2. `ha_actions.md`
Lesbare Markdown-Dokumentation:
- Inhaltsverzeichnis nach Domains
- Detaillierte Service-Beschreibungen
- Parameter mit Erklärungen
- Beispiele

### 3. `ha_actions.csv`
Tabellarische Übersicht für Excel/Sheets:
- Domain
- Service-Name
- Beschreibung
- Anzahl Parameter

## Beispiel-Ausgabe

```
Home Assistant Actions Exporter
==================================================

📡 Verbinde zu http://homeassistant.local:8123...
✓ 45 Domains gefunden

🔄 Formatiere Services...
✓ 423 Services verarbeitet

📝 Exportiere Daten...

✓ Services exportiert nach: ha_actions.json
✓ Dokumentation exportiert nach: ha_actions.md
✓ CSV exportiert nach: ha_actions.csv

📊 Statistiken:
   - Gesamt Services: 423
   - Domains: 45
   - Services mit Parametern: 312
   - Services mit Target: 156

   Top 5 Domains:
   - light: 34 Services
   - automation: 28 Services
   - script: 22 Services
   - switch: 18 Services
   - media_player: 16 Services

✓ Export abgeschlossen!
```

## Sicherheitshinweis

⚠️ **Wichtig:** Der Access Token gewährt vollen Zugriff auf deine Home Assistant Instanz!

- Token niemals öffentlich teilen
- Token nicht in Git committen
- Token regelmäßig erneuern
- Für Skripte separate Tokens erstellen und bei Bedarf widerrufen

## Fehlerbehandlung

**"Connection refused" / "Cannot connect":**
- URL korrekt? (mit http:// oder https://)
- Port korrekt? (Standard: 8123)
- Home Assistant erreichbar?

**"401 Unauthorized":**
- Token korrekt kopiert? (keine Leerzeichen)
- Token noch gültig?

**"SSL Certificate Error":**
- Bei selbst-signierten Zertifikaten die URL-Zeile ändern

## Weiterverwendung

Die exportierten Daten können verwendet werden für:

- **Dokumentation** - Übersicht aller verfügbaren Automatisierungen
- **Entwicklung** - Referenz für Skripte und Automatisierungen
- **API-Integration** - Service-Calls in anderen Anwendungen
- **Backup** - Dokumentation der verfügbaren Features
- **Schulung** - Übersicht für neue Benutzer

## Lizenz

MIT
