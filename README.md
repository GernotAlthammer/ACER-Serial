# ACER-Serial

Home-Assistant-Integration zur Steuerung von Projektoren über RS232. Enthalten: **Acer Beamer Serial Code Gruppen A bis K** (160 Modelle).

## Funktionen
- Einrichtung über die Oberfläche (Modell, serielle Schnittstelle)
- Schalter *Ein/Aus* und eine Taste je Befehl
- Aktion `acer_serial.send_command`, auf Wunsch mit Antwort des Projektors
- Neue Modelle per JSON-Datei, ohne Codeänderung
- Ab Home Assistant 2026.5 (`serialx`, auch ESPHome Serial Proxy)

## Installation
HACS → ⋮ → *Benutzerdefinierte Repositories* → `https://github.com/GernotAlthammer/ACER-Serial` (Typ *Integration*).
Oder `custom_components/acer_serial` nach `<config>/custom_components/` kopieren.
Danach neu starten und unter *Einstellungen → Geräte & Dienste* **ACER-Serial** hinzufügen.

## Umstieg von den Shell-Commands
Vorher den `sensor: platform: serial` für denselben Port und die `shell_command`-Einträge `projector_*` entfernen,
sonst greifen zwei Stellen auf den Port zu. Empfohlen wird der Pfad unter `/dev/serial/by-id/`.

Die Befehls-IDs entsprechen den alten Namen ohne `projector_` (Ausnahme: `power_on`, `power_off`).

```yaml
action: acer_serial.send_command
data:
  config_entry_id: <im Editor den Projektor auswählen>
  command: source_s_video
response_variable: antwort
```

## Status
Ohne Abfrage ist der Schaltzustand nur angenommen. Die Option *Lampenstatus abfragen* sendet alle 30 s
`* 0 Lamp ?\r` und erwartet `Lamp 1` / `Lamp 0`. Dieser Befehl stammt aus dem Acer-Protokoll anderer Modelle,
**nicht aus der X1261-Tabelle**, und ist am X1261 ungetestet.

## Weitere Modelle
Eine Datei `<config>/acer_serial_models/<hersteller>_<modell>.json` anlegen (bleibt bei HACS-Updates erhalten)
oder per Pull Request nach `custom_components/acer_serial/models/` legen. Danach die Integration neu laden;
für ein neu angelegtes Modell über *Neu konfigurieren* wählbar.

```json
{
  "manufacturer": "Acer",
  "name": "Beispiel",
  "serial": { "baudrate": 9600, "bytesize": 8, "parity": "N", "stopbits": 1 },
  "power": { "on": "power_on", "off": "power_off" },
  "commands": {
    "power_on":  { "name": "Power On",  "code": "* 0 IR 001\r" },
    "power_off": { "name": "Power Off", "hex": "2A 20 30 20 49 52 20 30 30 32 0D", "icon": "mdi:power" }
  }
}
```

- Je Befehl entweder `code` (ASCII) oder `hex`.
- Befehls-IDs: nur `a-z`, `0-9`, `_`.
- `power`, `state_query`, `serial` und `icon` sind optional.
- Eine eigene Datei mit gleichem Namen ersetzt die mitgelieferte.
- Fehlerhafte Dateien werden übersprungen und im Log gemeldet.
