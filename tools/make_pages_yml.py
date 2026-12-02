#!/usr/bin/env python3
"""Erzeugt .pages.yml (Konfiguration für Pages CMS).
Nur nötig, wenn eine neue Sprache oder ein neues Feld dazukommt:
    python tools/make_pages_yml.py
"""
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent

S = lambda name, label, **kw: {"name": name, "label": label, "type": "string", **kw}
T = lambda name, label, **kw: {"name": name, "label": label, "type": "text", **kw}
OBJ = lambda name, label, fields, **kw: {"name": name, "label": label, "type": "object", "fields": fields, **kw}

LEISTUNG_IDS = ["wohnung", "buero", "treppenhaus", "fenster", "grund", "polster", "bau"]
ICONS = ["haus", "buero", "treppe", "fenster", "schluessel", "sofa", "rolle"]

texte_fields = [
    S("sprache_name", "Name der Sprache (im Sprachmenü)"),
    S("sprache_kurz", "Kürzel (z. B. DE)"),
    {"name": "richtung", "label": "Schreibrichtung", "type": "select",
     "options": {"values": ["ltr", "rtl"]}},
    OBJ("meta", "Google-Suche (Titel & Beschreibung)", [
        S("titel", "Seitentitel (max. ca. 60 Zeichen)"),
        T("beschreibung", "Beschreibung (max. ca. 155 Zeichen)"),
    ]),
    OBJ("ui", "Kleine Texte (Buttons, Menü)", [
        S("menue", "Menü"), S("schliessen", "Schließen"), S("sprache_waehlen", "Sprache wählen"),
        S("anrufen", "Anrufen"), S("whatsapp", "WhatsApp"), S("email", "E-Mail"),
        T("whatsapp_nachricht", "Vorausgefüllte WhatsApp-Nachricht"),
        S("zum_inhalt", "Zum Inhalt springen"),
        S("ort_zeile", "Ort in der obersten Leiste"),
        S("whatsapp_leistung", "WhatsApp-Nachricht pro Leistung ({leistung} = Name der Leistung)"),
        S("alle_orte", "Alle Orte"),
        S("symbolbild_hinweis", "Wort für 'Symbolbild' (Bildbeschreibung)"),
        OBJ("tage", "Wochentage", [S("mo-fr", "Montag–Freitag"), S("sa", "Samstag"), S("so", "Sonntag")]),
        S("geschlossen", "geschlossen"), S("uhr", "Uhr (leer lassen, wenn nicht üblich)"),
        T("rechtstexte_hinweis", "Hinweis: Rechtstexte nur auf Deutsch (bei Deutsch leer)"),
    ]),
    OBJ("nav", "Menüpunkte", [S("leistungen", "Leistungen"), S("senioren", "Seniorenangebot"),
                               S("ablauf", "So geht's"), S("gebiet", "Einsatzgebiet"),
                               S("faq", "Fragen"), S("kontakt", "Kontakt")]),
    OBJ("hero", "Startbereich (oben)", [
        S("oberzeile", "Kleine Zeile über dem Titel"), S("titel", "Großer Titel"), T("text", "Text"),
        S("button_haupt", "Button WhatsApp"), S("button_zweit", "Button Anrufen"),
        S("badge", "Text im Senioren-Kärtchen"),
        S("merkmale", "Häkchen-Punkte", list=True),
    ]),
    OBJ("leistungen_bereich", "Leistungen – Überschrift", [
        S("oberzeile", "Kleine Zeile"), S("titel", "Titel"), T("text", "Text"), S("anfragen", "Link 'Anfragen'")]),
    OBJ("leistungen", "Leistungen", [
        {"name": "id", "label": "Leistung (nicht ändern)", "type": "select",
         "options": {"values": LEISTUNG_IDS}},
        S("titel", "Name der Leistung"), T("text", "Kurzer Text"),
        S("punkte", "Punkte", list=True),
    ], list=True),
    OBJ("preis", "Preis-Hinweis ({preis} = Stundenpreis aus Firmendaten)", [
        S("zeile", "Preiszeile"), T("hinweis", "Erklärung darunter")]),
    OBJ("senioren", "Seniorenangebot", [
        S("oberzeile", "Kleine Zeile"), S("titel", "Titel"), T("text", "Text"),
        T("hinweis", "Hinweis im Kasten"), S("button", "Button")]),
    OBJ("ablauf", "So geht's (Ablauf)", [
        S("oberzeile", "Kleine Zeile"), S("titel", "Titel"),
        OBJ("schritte", "Schritte", [S("titel", "Titel"), T("text", "Text")], list=True)]),
    OBJ("vorteile", "Warum wir (Vorteile)", [
        S("oberzeile", "Kleine Zeile"), S("titel", "Titel"),
        OBJ("punkte", "Vorteile", [S("titel", "Titel"), T("text", "Text")], list=True)]),
    OBJ("gebiet", "Einsatzgebiet", [
        S("oberzeile", "Kleine Zeile"), S("titel", "Titel"), T("text", "Text"),
        T("hinweis", "Hinweis"), S("google_link", "Text des Google-Links")]),
    OBJ("faq_bereich", "Fragen – Überschrift", [S("oberzeile", "Kleine Zeile"), S("titel", "Titel")]),
    OBJ("faq", "Häufige Fragen", [S("frage", "Frage"), T("antwort", "Antwort")], list=True),
    OBJ("kontakt", "Kontakt", [
        S("oberzeile", "Kleine Zeile"), S("titel", "Titel"), T("text", "Text"),
        S("inhaber", "Wort 'Inhaber'"), S("zeiten_titel", "Überschrift Erreichbarkeit"),
        S("adresse_titel", "Überschrift Adresse")]),
    OBJ("footer", "Fußzeile", [
        S("slogan", "Slogan"), S("impressum", "Impressum"), S("datenschutz", "Datenschutz"),
        S("rechte", "Alle Rechte vorbehalten"), S("bilder_hinweis", "Hinweis Symbolbilder")]),
]

bild = lambda name, label: OBJ(name, label, [
    {"name": "bild", "label": "Bild", "type": "image"},
    {"name": "symbolbild", "label": "'Symbolbild' auf das Bild schreiben", "type": "boolean"},
])

firma_fields = [
    S("firmenname", "Firmenname"), S("inhaber", "Inhaber"), S("rechtsform", "Rechtsform"),
    S("strasse", "Straße und Hausnummer"), S("plz", "PLZ"), S("ort", "Ort"),
    S("telefon_anzeige", "Telefon (wie angezeigt)"),
    S("telefon_international", "Telefon international (z. B. +4917642966317)"),
    S("whatsapp_nummer", "WhatsApp-Nummer ohne + (z. B. 4917642966317)"),
    S("email", "E-Mail"), S("wirtschafts_id", "Wirtschafts-Identifikationsnummer"),
    S("google_profil", "Link zum Google-Unternehmensprofil"),
    S("website_url", "Adresse der Website (ohne / am Ende)"),
    {"name": "suchmaschinen_erlauben", "label": "Bei Google anzeigen (erst nach Domain-Umzug einschalten)", "type": "boolean"},
    OBJ("oeffnungszeiten", "Erreichbarkeit", [
        {"name": "tage", "label": "Tage", "type": "select", "options": {"values": ["mo-fr", "sa", "so"]}},
        S("von", "von (z. B. 08:00)"), S("bis", "bis (z. B. 18:00)")], list=True),
    S("einsatzgebiet", "Orte im Einsatzgebiet (erster Ort = Mittelpunkt)", list=True),
    {"name": "preis_ab_stunde", "label": "Stundenpreis 'ab' in € (leer = kein Preis anzeigen)", "type": "number"},
    {"name": "senioren_rabatt_prozent", "label": "Seniorenrabatt in %", "type": "number"},
    {"name": "senioren_ab_alter", "label": "Seniorenrabatt ab Alter", "type": "number"},
    S("sprachen", "Sprachen (Reihenfolge im Menü, erste = Startseite)", list=True),
    bild("titelbild", "Titelbild (oben)"),
    OBJ("leistungen", "Bilder der Leistungen", [
        {"name": "id", "label": "Leistung (nicht ändern)", "type": "select", "options": {"values": LEISTUNG_IDS}},
        {"name": "icon", "label": "Symbol", "type": "select", "options": {"values": ICONS}},
        {"name": "bild", "label": "Bild", "type": "image"},
        {"name": "symbolbild", "label": "'Symbolbild' auf das Bild schreiben", "type": "boolean"},
    ], list=True),
    bild("bild_vorteile", "Bild im Bereich 'Warum wir'"),
]

namen = {"de": "Deutsch", "ar": "Arabisch (العربية)", "en": "Englisch", "tr": "Türkisch",
         "ku": "Kurdisch (Kurmancî)", "fr": "Französisch", "pl": "Polnisch", "ru": "Russisch",
         "uk": "Ukrainisch", "fa": "Persisch"}
firma = yaml.safe_load((ROOT / "content" / "firma.yml").read_text(encoding="utf-8"))

config = {
    "media": {"input": "assets/uploads", "output": "/assets/uploads"},
    "content": [
        {"name": "firma", "label": "Firmendaten & Bilder", "type": "file",
         "path": "content/firma.yml", "fields": firma_fields},
    ] + [
        {"name": f"texte_{l}", "label": f"Texte – {namen.get(l, l)}", "type": "file",
         "path": f"content/texte/{l}.yml", "fields": texte_fields}
        for l in firma["sprachen"]
    ],
}

header = ("# Konfiguration für Pages CMS (https://pagescms.org)\n"
          "# Automatisch erzeugt mit: python tools/make_pages_yml.py\n")
(ROOT / ".pages.yml").write_text(header + yaml.safe_dump(config, allow_unicode=True, sort_keys=False, width=120),
                                 encoding="utf-8")
print("'.pages.yml' geschrieben.")
