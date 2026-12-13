# Displayfolien-Shop – Übersicht zum Prototyp

Stand: Dezember 2026 · Meilenstein 1 (Prototyp) abgeschlossen

Der Shop läuft als passwortgeschützter Prototyp auf Shopify. Er ist noch nicht öffentlich und nimmt keine echten
Zahlungen an. Nach der Übertragung an dich läuft er im Tarif **Basic**. Alles, was gebaut wurde, funktioniert
in diesem Tarif und braucht keine kostenpflichtigen Apps.

Ansehen: Shop-Adresse und Passwort bekommst du separat.

## Was der Prototyp kann

**Fahrzeugauswahl auf der Startseite**
Kunden wählen Marke → Modell → Baujahr → Display und landen direkt bei der passenden Folie.
Zusätzlich gibt es Kacheln „Beliebte Fahrzeuge“. Angezeigt werden nur Displays, deren Passform bestätigt ist.

**Produktseite je Display**
- Galerie, Varianten **Oberfläche** (Klar/Matt) × **Lieferumfang** (Einzelfolie/Montage-Set)
- Box „Passt zu deinem Fahrzeug“, wenn der Kunde vorher sein Fahrzeug gewählt hat
- Kompatibilitätsliste, Lieferumfang je Variante, Lieferzeit, Montagehinweise mit Video, FAQ, Vertrauensbox

**Bestellung und Fertigung**
- Checkout auf Deutsch, Preise inkl. MwSt., Versand Deutschland (2,90 €, ab 30 € kostenlos – Platzhalter)
- Bestellbestätigung auf Deutsch mit Hinweis zur Fertigung auf Bestellung
- **Automatische Übergabe an die Produktion:** Sobald eine Bestellung bezahlt ist, bekommt sie den Tag
  „Produktion“ und es geht eine E-Mail mit allen Positionen (Fahrzeug, Display, Variante, Artikelnummer)
  und der Versandadresse raus (Shopify Flow, kostenlos).

## Produkte und Fahrzeuge pflegen (CSV)

Die Pflege ist bewusst **zweigeteilt**, weil Produkte und Fahrzeugdaten in Shopify an verschiedenen Stellen liegen:

| Was | Wie oft | Womit | Wer |
|---|---|---|---|
| **Produkte** (Titel, Texte, Preise, Varianten, Zuordnung zum Display) | häufig | Shopify-eigener CSV-Import im Admin (Produkte → Importieren) | du selbst |
| **Fahrzeuge** (Marke, Modell, Baureihe, Baujahre, Displays, „Passform bestätigt“) | nur bei neuen Fahrzeugen | eigene Fahrzeug-CSV + Import-Skript | vorerst der Entwickler |

Die Verbindung zwischen beiden ist der **Display-Handle** (z. B. `vw-golf-8-10-navi-discover-pro`): Er steht
in der Fahrzeug-CSV und in der Produkt-CSV in der Spalte „Kompatible Displays“. Ablauf für ein neues Fahrzeug:

1. Fahrzeug/Display in die Fahrzeug-CSV eintragen und importieren → Display-Handle entsteht.
2. Produkt in der Produkt-CSV anlegen, Display-Handle unter „Kompatible Displays“ eintragen, im Admin importieren.
3. Sobald die Passform geprüft ist: „Passform bestätigt“ auf `ja` → das Fahrzeug erscheint in der Auswahl.

Details und Regeln: [`scripts/CSV-ANLEITUNG.md`](../scripts/CSV-ANLEITUNG.md), Vorlagen
`scripts/produkte_beispiel.csv` und `scripts/fahrzeuge.csv`.

## Zahlungsarten

Im Prototyp sind keine echten Zahlungsarten aktiv, nur ein Test-Zahlungsanbieter. Das ist Absicht: Shopify Payments
darf vor der Übertragung nicht aktiviert werden, und das Geld soll auf **dein** Konto laufen.
Nach der Übertragung richtest du im Admin unter Einstellungen → Zahlungen ein:

- **Shopify Payments** (Firmendaten + Bankverbindung eintragen) → Kreditkarte, **Apple Pay, Google Pay**, Shop Pay,
  **Klarna** (Rechnung/Raten)
- **PayPal** → mit deinem PayPal-Geschäftskonto verbinden
- optional **Vorkasse** (Überweisung)

Schritt für Schritt: [`docs/UEBERGABE-ZAHLUNGEN.md`](UEBERGABE-ZAHLUNGEN.md)

## Was wir von dir brauchen (vor dem Launch)

- [ ] **Fahrzeug- und Passformdaten:** welche Fahrzeuge/Displays es zum Start gibt, mit bestätigter Passform.
      Die aktuellen Einträge (VW Golf 8, Tesla Model 3, BMW 3er G20) sind **Beispieldaten**.
- [ ] **Produktfotos** je Folie (die aktuellen Bilder sind gekennzeichnete Platzhalter) und ein **Montagevideo**
- [ ] **Preise** je Variante (aktuell Platzhalter) und Versandkosten
- [ ] **Texte:** echte Lieferzeit, Lieferumfang des Montage-Sets, Montageanleitung
- [ ] **Rechtliches:** Angaben fürs Impressum; AGB, Widerruf und Datenschutz rechtlich prüfen lassen
      (aktuell als ENTWURF markierte Shopify-Vorlagen)
- [ ] **Logo** (aktuell Platzhalter-Schriftzug „Displayfolien.“)
- [ ] **E-Mail-Adressen:** Absender für Kunden-E-Mails und Empfänger für Produktionsaufträge

## Bis zum Launch (machen wir)

- Beispieldaten und Testprodukte durch echte Daten ersetzen, Testbestellungen archivieren
- E-Mail-Empfänger auf deine Adressen umstellen
- Shop an dich übertragen, du wählst Basic und richtest die Zahlungsarten ein
- Gemeinsamer Testkauf mit echter Zahlung, danach Passwortschutz entfernen → Shop ist online
