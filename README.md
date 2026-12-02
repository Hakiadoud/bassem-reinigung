# Website Bassem Reinigung

Statische, mehrsprachige Firmenwebsite (de, ar, en, tr, ku, fr) – ohne Cookies, ohne Tracking, ohne externe Schriftarten.

## Aufbau

| Ordner / Datei | Inhalt |
|---|---|
| `content/firma.yml` | Firmendaten, Erreichbarkeit, Einsatzgebiet, Bilder |
| `content/texte/<sprache>.yml` | alle Texte einer Sprache |
| `templates/` | HTML-Vorlagen (Startseite, Impressum, Datenschutz, 404) |
| `assets/` | CSS, JavaScript, lokale Schriften, Logo, Original-Fotos |
| `build.py` | baut die fertige Website nach `_site/` |
| `.pages.yml` | Konfiguration für Pages CMS (erzeugt mit `tools/make_pages_yml.py`) |
| `.github/workflows/deploy.yml` | baut und veröffentlicht automatisch auf GitHub Pages |

## Inhalte ändern (ohne Programmieren)

1. <https://app.pagescms.org> öffnen und anmelden.
2. Repository `hakiadoud/bassem-reinigung` wählen.
3. „Firmendaten & Bilder“ oder „Texte – …“ öffnen, ändern, **Speichern**.
4. Nach ca. 1–2 Minuten ist die Änderung online.

Neue Fotos einfach im Feld „Bild“ hochladen. Die Website verkleinert sie automatisch
und schreibt „Symbolbild“ darauf, solange der Haken „'Symbolbild' auf das Bild schreiben“ gesetzt ist.
Für echte Fotos von eigenen Einsätzen den Haken entfernen.

## Lokal testen

```bash
pip install -r requirements.txt
python build.py
python -m http.server 8000 --directory _site
# dann im Browser: http://localhost:8000
```

## Eigene Domain (später)

1. Domain kaufen (auf den Namen Saeid Omar).
2. Im Projektordner eine Datei `CNAME` mit der Domain anlegen (z. B. `bassem-reinigung.de`).
3. In `content/firma.yml`: `website_url` auf `https://bassem-reinigung.de` ändern und
   `suchmaschinen_erlauben: true` setzen.
4. Beim Domain-Anbieter die DNS-Einträge für GitHub Pages eintragen, in GitHub unter
   *Settings → Pages* die Domain eintragen und „Enforce HTTPS“ aktivieren.
5. Datenschutzerklärung prüfen (Hosting-Abschnitt), falls der Anbieter wechselt.

## Neue Sprache hinzufügen

1. `content/texte/de.yml` kopieren, z. B. nach `content/texte/pl.yml`, und übersetzen.
2. In `content/firma.yml` unter `sprachen` den Code `pl` ergänzen.
3. `python tools/make_pages_yml.py` ausführen (damit Pages CMS die Sprache kennt).

## Wichtige Regeln

- Preis: nur „ab … € pro Stunde“ (Feld `preis_ab_stunde` in firma.yml), keine Preislisten.
- Keine Tracking-Dienste, keine Cookies, keine eingebetteten Google-Karten oder Videos,
  keine Google Fonts (sonst Datenschutzerklärung anpassen und Einwilligung nötig).
- Kein Kontaktformular – Kontakt nur über WhatsApp, Telefon und E-Mail-Link.
- Daten dieser Firma nie mit anderen Firmen mischen.
