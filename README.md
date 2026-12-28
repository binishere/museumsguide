# Museumsguide

Kleines Starterprojekt für einen deutschsprachigen Museums-Chatbot mit der
OpenAI-kompatiblen API von [KI:connect.nrw](https://chat.kiconnect.nrw/app).

## Voraussetzungen

- Python 3.9 oder neuer
- Ein KI:connect.nrw-Konto und ein dort erzeugter API-Schlüssel
- Der genaue Modellname aus der KI:connect-Modellübersicht

## Starten

API-Schlüssel und Modellname als Umgebungsvariablen setzen (nicht in den
Quellcode oder ins Frontend eintragen):

```sh
export KICONNECT_API_KEY="dein-api-schluessel"
export KICONNECT_MODEL="dein-modellname"
python app.py
```

Unter Windows PowerShell:

```powershell
$env:KICONNECT_API_KEY = "dein-api-schluessel"
$env:KICONNECT_MODEL = "dein-modellname"
python app.py
```

Anschließend [http://127.0.0.1:8000](http://127.0.0.1:8000) öffnen. Der
Browser kommuniziert mit dem lokalen Python-Server; nur dieser Server sendet
den API-Schlüssel an `https://chat.kiconnect.nrw/api/v1/chat/completions`.

Die verfügbaren Modelle und API-Einstellungen findest du in deinem
KI:connect.nrw-Konto.

Die Beispieloberfläche ist ein Entwicklungsstarter und nicht für den
unmittelbaren öffentlichen Betrieb gedacht. Für eine Veröffentlichung sind
mindestens HTTPS, Zugriffsschutz, Rate-Limits und ein passendes Datenschutz-
und Impressumskonzept nötig.

## Tests

```sh
python -m unittest discover -s tests
```
