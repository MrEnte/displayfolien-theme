# Produkte per CSV anlegen und bearbeiten

Shopify kann Produkte ohne App per CSV importieren: **Admin → Produkte → Importieren**.
Vorlage: [`produkte_beispiel.csv`](produkte_beispiel.csv) (3 Testprodukte mit je 4 Varianten).
Quelle der Regeln: <https://help.shopify.com/de/manual/products/import-export/using-csv>

## Ablauf
1. **Vorher exportieren** (Produkte → Exportieren, „Alle Produkte“, „Einfache CSV-Datei“). Das ist die Sicherung
   und zeigt die aktuellen Spaltennamen.
2. Datei bearbeiten (z. B. LibreOffice/Excel) und als **CSV, UTF-8, Trennzeichen Komma** speichern. Max. 15 MB.
3. Importieren, **„Produkte mit gleichem URL-Handle überschreiben“** anhaken, wenn bestehende Produkte geändert werden.
   Ohne Haken werden bestehende Handles übersprungen.
4. Die Vorschau prüfen, importieren, danach Stichprobe im Shop.

## Wichtige Regeln
- **Der URL-Handle ist der Schlüssel.** Darüber erkennt Shopify das Produkt. Schema:
  `displayschutzfolie-<display-handle>`, z. B. `displayschutzfolie-vw-golf-8-10-navi-discover-pro`.
  Handles nach dem Anlegen **nicht mehr ändern** (sonst entsteht ein neues Produkt, und Links brechen).
- **Eine Zeile pro Variante.** Die erste Zeile eines Produkts enthält alle Produktangaben (Titel, Beschreibung,
  Hersteller, Typ, Tags, Status, Kompatible Displays). Die weiteren Zeilen nur Handle + Variantenspalten.
- **Option1/Option2 (Oberfläche, Lieferumfang) immer mitliefern.** Fehlen sie, löscht Shopify die Varianten.
  Werte genau so schreiben: `Klar`/`Matt`, `Einzelfolie`/`Montage-Set`. Ein geänderter Optionswert erzeugt
  neue Varianten-IDs.
- **Leere Zelle = Wert wird gelöscht. Spalte weggelassen = Wert bleibt.** Deshalb nur die Spalten in die
  Datei nehmen, die man ändern will (Handle, Titel und Optionen immer).
  Bilder: Die Beispiel-CSV hat keine Bildspalten, dadurch bleiben vorhandene Bilder erhalten.
- **Löschen geht per CSV nicht** (Produkte → Auswahl → Löschen/Archivieren).
- Lagerbestand wird nicht geführt (`Inventory tracker` leer, `Continue selling…` = `continue`):
  Fertigung auf Bestellung.
- SKU-Schema: `DF-<FAHRZEUG>-<DISPLAY>-<KL|MT>-<EF|SET>`.
- Gewicht in Gramm (`Weight value (grams)`): Einzelfolie 50, Montage-Set 150 (Platzhalter).

## Kompatible Displays
Spalte `Kompatible Displays (product.metafields.custom.kompatible_displays)`, nur in der ersten Zeile.
Wert = **Handle der Displayausführung** (Admin → Inhalte → Metaobjekte → Displayausführung), mehrere getrennt
mit `; `, z. B. `vw-golf-8-10-navi-discover-pro; vw-golf-8-8-25-composition-media`.
Die Displayausführung muss vorher existieren. Im Shop erscheint sie nur, wenn „Passform bestätigt“ aktiv ist.

## Was nicht per CSV geht
- **Produktvorlage (Template):** Dafür gibt es keine CSV-Spalte. Neue Produkte bekommen die Standardvorlage –
  die ist bereits das Displayfolien-Layout, es muss also nichts eingestellt werden.
- Varianten-Metafelder (werden derzeit nicht genutzt).
- **Fahrzeuge (Marke, Modell, Baureihe, Display):** siehe nächster Abschnitt.

## Fahrzeuge pflegen (`fahrzeuge.csv`)
Fahrzeugdaten sind Metaobjekte und gehen nicht über den Shopify-Produktimport. Dafür gibt es
`scripts/fahrzeuge_import.py` (wird im Terminal ausgeführt, vorerst durch den Entwickler).
Eine Zeile pro Displayausführung, Trennzeichen `;` (öffnet sich direkt in Excel):

| Spalte | Inhalt |
|---|---|
| Marke, Modell, Baureihe | Namen wie im Shop. Unbekannte Namen werden neu angelegt. |
| Baujahr von / bis | Jahreszahl; „bis“ leer = bis heute. Pro Baureihe in allen Zeilen gleich. |
| Display | Name der Displayausführung, z. B. `10" Navi Discover Pro` |
| Erkennungshinweis | Wie erkennt der Kunde sein Display (darf leer sein) |
| Passform bestätigt | `ja` / `nein` – nur `ja` erscheint in der Fahrzeugauswahl |
| Display-Handle | Bei bestehenden Displays nicht ändern; bei neuen leer lassen (wird erzeugt) |
| Produkte (nur Info) | Wird beim Export gefüllt, beim Import ignoriert |

Ablauf: Export → bearbeiten → Probelauf (zeigt, was neu/geändert würde, ändert nichts) → `--ausfuehren`.
Danach den neuen Display-Handle in der Produkt-CSV unter „Kompatible Displays“ eintragen.
Es wird nie etwas gelöscht. Namen von Marke/Modell/Baureihe im Admin umbenennen, nicht in der CSV
(sonst entsteht ein neuer Eintrag). Logos und Displaybilder im Admin hochladen.
