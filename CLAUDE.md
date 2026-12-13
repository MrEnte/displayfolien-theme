# Displayfolien-Shop – Shopify-Theme & Store-Setup

## Projekt
Onlineshop für passgenaue Display-Schutzfolien für Auto-Infotainment- und Tachodisplays (Einzelfolie und Montage-Set).
Deutschsprachiger B2C-Shop für Deutschland, Preise in EUR inkl. MwSt. Launch geplant Q1 2027.
Aktuell: Meilenstein 1 – kostenloser, passwortgeschützter Prototyp.

- Store: `displayfolien-shop-b6zvvgf1.myshopify.com` (Shop zur Übertragung / Client-Transfer-Store im Partner-Konto)
- Theme: Shopify **Horizon** (Fork von github.com/Shopify/horizon, Remote `upstream`)
- Kommunikation, Texte im Shop und Commit-Messages: **Deutsch**

## Harte Regeln für diesen Store
Der Store wird später an den Inhaber übertragen und läuft dann im **Basic**-Tarif. Deshalb:
- **Keine** Entwurfs-/Custom-Apps installieren, **keine** Developer-Previews aktivieren.
- **Shopify Payments nicht aktivieren, auch nicht im Testmodus** (blockiert die Übertragung). Testzahlungen nur über das „Bogus Gateway“.
- Keine Funktionen nutzen, die es nur in Advanced/Plus gibt.
- Passwortschutz bleibt aktiv.
- Vor jeder Mutation gegen den Store kurz sagen, was geändert wird. Nichts löschen ohne Rückfrage.
- Passwörter und Tokens nie in Dateien schreiben oder committen.
  Einzige Ausnahme: das Store-Passwort in der lokalen `.env` (`DF_STORE_PW=…`, steht in `.gitignore` und
  `.shopifyignore`) für Screenshots der `theme dev`-Vorschau. Die Datei legt nur der Inhaber/Entwickler selbst an;
  Claude liest den Wert nur zur Laufzeit im Skript und gibt ihn nie aus.

## Deployment (GitHub-Integration)
- Live-Theme **`displayfolien-theme/main`** (#211350258001) ist per Shopify-GitHub-Integration mit
  `MrEnte/displayfolien-theme`, Branch `main`, verbunden: **jeder Push auf `main` geht automatisch live**
  (hinter dem Passwortschutz). Deshalb nur geprüften Stand auf `main` pushen (`shopify theme check` ohne Fehler,
  Vorschau angesehen); größere Umbauten auf einem Feature-Branch.
- Shopify committet Änderungen aus dem Theme-Editor des Live-Themes zurück nach GitHub → **vor jeder Arbeit
  `git pull` auf `main`**, sonst gibt es Konflikte.
- Shopify ergänzt in den Locale-Dateien einen Kommentarkopf („auto-generated“); das ist inhaltlich unverändert.
- Weitere Themes: `Horizon` (#211330302289, Original, Sicherung), `"Horizon – main"` (#211334201681, alte,
  nicht mehr verbundene Kopie – kann nach Rückfrage gelöscht werden), Development-Theme von `theme dev`.

## Werkzeuge
- Theme lokal: `shopify theme dev --store displayfolien-shop-b6zvvgf1.myshopify.com --theme-editor-sync`
  (Store-Passwort fragt die CLI ab). Lokale Vorschau `http://127.0.0.1:9292`; dort zeigt Shopifys Cookie-Banner
  bei jedem Seitenwechsel erneut (nur lokal über http, im echten Shop nicht). Realistischer Test über
  `https://displayfolien-shop-b6zvvgf1.myshopify.com/?preview_theme_id=<ID>`.
- Theme prüfen: `shopify theme check`
- Admin-API: `shopify store auth --store … --scopes …` einmalig (aktuelle Scopes: read/write_metaobject_definitions, read/write_metaobjects, read/write_products, read/write_themes, read/write_publications, read_locales; Datei-Uploads per `stagedUploadsCreate` + `fileCreate` funktionieren damit ebenfalls), danach `shopify store execute --store … [--allow-mutations]`
- Vor dem Schreiben von GraphQL/Liquid die Shopify-AI-Toolkit-Skills nutzen (Doku durchsuchen, gegen Schema validieren).
- Hilfsskripte liegen in `scripts/` (stehen in `.shopifyignore`, werden nicht ins Theme hochgeladen).

## Fahrzeug-Datenmodell (Metaobjects)
Alle Definitionen mit Storefront-Zugriff `PUBLIC_READ`, Anzeigename = Feld `name`.

| Typ | Felder |
|---|---|
| `fahrzeug_marke` | name (Text, Pflicht), logo (Bild) |
| `fahrzeug_modell` | name (Pflicht), marke → fahrzeug_marke (Pflicht) |
| `fahrzeug_baureihe` | name (Pflicht), modell → fahrzeug_modell (Pflicht), baujahr_von (Ganzzahl, Pflicht), baujahr_bis (Ganzzahl, leer = bis heute) |
| `display_ausfuehrung` | name (Pflicht), baureihe → fahrzeug_baureihe (Pflicht), erkennungshinweis (mehrzeilig), bild (Bild), passform_bestaetigt (Boolean), produkt (Produkt-Referenz, **wird nicht mehr genutzt**, s. u.) |

Produkt-Metafeld: `custom.kompatible_displays` = Liste von `display_ausfuehrung` (angeheftet).
Die Zuordnung Display ↔ Produkt wird **nur** dort gepflegt (Produkt-CSV). Die Fahrzeugauswahl leitet den Produktlink
daraus ab (`snippets/vehicle-selector-data.liquid`); das Metaobject-Feld `produkt` wird ignoriert.

Im Shop nur Displayausführungen anzeigen, bei denen `passform_bestaetigt = true` ist.
Passformdaten müssen vom Inhaber bestätigt sein. Einträge mit „BEISPIELDATEN“ im Erkennungshinweis sind ungeprüfte Testdaten.

**Testwerte (nur zum Testen der Fahrzeugauswahl, vor dem Launch auf `false` zurücksetzen):**
Diese BEISPIELDATEN-Displays stehen seit 15.11.2026 vorübergehend auf `passform_bestaetigt = true`:
- `vw-golf-8-10-navi-discover-pro` (VW Golf 8, 10" Navi Discover Pro)
- `tesla-model-3-highland-15-4-zentraldisplay` (Tesla Model 3 Highland, 15,4" Zentraldisplay)
- `bmw-3er-g20-10-25-zentraldisplay` (BMW 3er G20, 10,25" Zentraldisplay) – seit 07.12.2026, per `fahrzeuge_import.py`

Ebenfalls per Skript-Test am 07.12.2026 angelegt (BEISPIELDATEN, unbestätigt): Baureihe `vw-golf-8-5` (Golf 8.5, ab 2024)
mit Display `vw-golf-8-5-12-9-infotainment`.

**Testprodukte** (angelegt mit `scripts/testprodukte_setup.py`, Tag `TESTPRODUKT`, Preise sind Platzhalter):
- `displayschutzfolie-vw-golf-8-10-navi-discover-pro` ↔ Display `vw-golf-8-10-navi-discover-pro`
- `displayschutzfolie-tesla-model-3-highland-15-4-zentraldisplay` ↔ Display `tesla-model-3-highland-15-4-zentraldisplay`
- `displayschutzfolie-bmw-3er-g20-10-25-zentraldisplay` ↔ Display `bmw-3er-g20-10-25-zentraldisplay` (am 07.12.2026
  per CSV-Import angelegt; Display unbestätigt, keine Bilder, Vorlage `product.json`)
- Ein Produkt pro Displayausführung; Optionen „Oberfläche“ (Klar/Matt) × „Lieferumfang“ (Einzelfolie/Montage-Set),
  Lagerbestand nicht geführt (Fertigung auf Bestellung), SKU-Schema `DF-<FAHRZEUG>-<DISPLAY>-<KL|MT>-<EF|SET>`.

## Produktpflege per CSV
Nativer CSV-Import im Admin (Produkte → Importieren), Anleitung für den Inhaber in `scripts/CSV-ANLEITUNG.md`,
Vorlage `scripts/produkte_beispiel.csv`. Am 07.12.2026 im Store getestet (2 Updates, 1 Neuanlage):
- `custom.kompatible_displays` lässt sich per CSV setzen, Wert = **Handles** der Displayausführungen, getrennt mit `; `.
- Bei Updates bleiben weggelassene Spalten erhalten (Bilder, Variantenbilder, `templateSuffix`, Varianten-IDs blieben gleich).
- Shopify nutzt neue Spaltennamen (`URL handle`, `Description`, `SKU`, `Price`, …).
- Es gibt **keine Spalte für die Produktvorlage**: per CSV neu angelegte Produkte bekommen `product.json`.
  Deshalb ist `templates/product.json` eine Kopie von `product.displayfolie.json` (Displayfolien-Layout).
- **Fahrzeugdaten** (Metaobjects) gehen nicht per Shopify-CSV. Dafür `scripts/fahrzeuge_import.py` mit
  `scripts/fahrzeuge.csv` (eine Zeile pro Display): `--export` holt den Stand aus dem Shop, ohne Flag = Probelauf,
  `--ausfuehren` schreibt. Legt an/ändert, löscht nie. Marke/Modell/Baureihe werden über den Namen gefunden.
- Neu angelegte Produkte werden in allen Vertriebskanälen veröffentlicht (auch Point of Sale, Shop).

## Theme-Konventionen
- Eigene Übersetzungsschlüssel nur in `locales/de(.schema).json` und `locales/en.default(.schema).json`;
  die übrigen Locales bleiben identisch mit upstream. `MatchingTranslations` ist dafür in `.theme-check.yml` deaktiviert.
- Fahrzeugauswahl: `sections/vehicle-selector.liquid`, `snippets/vehicle-selector-data.liquid`, `assets/vehicle-selector.js`.
- Produktseite: Template `templates/product.displayfolie.json` (Produkte mit `templateSuffix = displayfolie`);
  `templates/product.json` ist inhaltlich identisch (für per CSV angelegte Produkte) – Änderungen in beiden machen.
  Eigene Blöcke: `blocks/product-compatibility.liquid` (liest `custom.kompatible_displays`, nur bestätigte Passform),
  `blocks/product-delivery-scope.liquid` + `assets/product-delivery-scope.js` (Text je nach Variante Einzelfolie/Set).
  Lieferzeit, Montagehinweise und Video sind Horizon-Standardblöcke (Text, Akkordeon, Video) im Template.
  Weitere Blöcke: `product-fit-badge` (+ `assets/product-fit-badge.js`, zeigt „Passt zu deinem Fahrzeug“ anhand des
  localStorage-Eintrags der Fahrzeugauswahl) und `product-trust` (Vertrauensbox). Unter dem Produkt: Vorteilsleiste,
  Klar vs. Matt, Montage-Schritte, FAQ (Sections `feature-cards`/`faq`).
- Design „technisch & premium“: Palette Navy `#0B1222`, Akzent Elektroblau `#2F6BFF`, Hellblau `#E8EEFF`,
  Überschriften Space Grotesk, Text Inter (in `config/settings_data.json`).
- Logo: Wortmarke „Displayfolien.“ als `logo-displayfolien.png` (navy) und `logo-displayfolien-weiss.png` (für den
  transparenten Header auf der Startseite) in den Shop-Dateien – Platzhalter, bis ein echtes Logo existiert.
- `vehicle-quicklinks` (Kacheln „Beliebte Fahrzeuge“, eine pro Baureihe mit bestätigtem Display) verlinkt auf
  `/?baureihe=<handle>#fahrzeugauswahl`; die Fahrzeugauswahl füllt damit Marke/Modell vor.
- Range-Settings: max. 101 Schritte (z. B. 0–200 nur mit step 2), sonst lehnt Shopify das Schema ab.
- Eigene Sections: `feature-cards` (Layouts Leiste/Karten/Schritte, Hintergrund Standard/Weiß/Hellblau/Dunkel,
  Icons in `snippets/feature-icon.liquid`) und `faq`. Section-Hintergründe brauchen die Spezifität
  `.shopify-section:not(.header-section) .section-background.<klasse>`, sonst überschreibt Horizon die Farbe.

## Meilenstein 1 – Umfang
1. ✅ Partner-Konto, Client-Transfer-Store
2. ✅ Lokales Setup (CLI, Horizon, GitHub)
3. ✅ Startseite mit Fahrzeugauswahl im Kopfbereich (Marke → Modell → Baujahr → Display)
4. ✅ Fahrzeug-Datenmodell (siehe oben) + 3–5 Beispielmodelle
5. ✅ Fahrzeugauswahl (Eigenbau im Theme)
6. ✅ Produktseiten-Template: Bilder, Kompatibilität, Lieferumfang, Montagehinweise/Video, Lieferzeit
7. ✅ Varianten: matt/klar × Einzelfolie/Set (Testprodukte, siehe oben)
8. ✅ Testbestellung (Bogus Gateway), Bestellbestätigung, Übergabe an Produktion per Shopify Flow

## Bestellung & Produktion (eingerichtet 13.12.2026, im Admin)
- Zahlung: nur „(for testing) Bogus Gateway“ (Karte `1` = ok, `2` = abgelehnt). Shopify Payments bleibt aus.
- Versand Deutschland (Platzhalter): Standardversand 2,90 € bis 29,99 €, kostenlos ab 30 €.
- Rechtstexte (Widerruf, AGB, Datenschutz, Versand, Impressum) aus Shopify-Vorlagen, als „ENTWURF“ markiert.
- Bestellbestätigung: E-Mail-Branding (Logo, Akzent `#2F6BFF`) + Hinweisbox „So geht es weiter“ nach
  `<p>{{ email_body }}</p>`; Quelltext in `docs/benachrichtigungen/bestellbestaetigung-hinweis.html`.
- Shopify Flow „Übergabe an Produktion“: Auslöser **Bestellung bezahlt** → Tag `Produktion` + interne E-Mail
  (Vorlage `docs/flow/produktion-email.html`). Empfänger im Prototyp = Entwickler. Flow-Variablen müssen exakt
  Admin-API-Feldern entsprechen (kein `.size`). Der `.flow`-Export liegt nur lokal (enthält die Empfänger-Adresse).
- Shop-Grundeinstellungen (13.12.2026): Shop-Name „Displayfolien“, Preisformat „14,90 €“, Kontaktseite `/pages/kontakt`
  (Vorlage `contact`), Hauptmenü (Fahrzeug finden, Alle Displayfolien, Kontakt), Footer-Menü (Suche, Kontakt,
  Widerrufsrecht, Versand & Lieferung, AGB, Datenschutz, Impressum → `/policies/…`), Versandtarif „Standardversand DHL“.
- Getestet mit 4 Testbestellungen (Fahrzeugauswahl → Kauf, 2 Positionen/Gratisversand, abgelehnte Karte, Flow).

## Übergabe an den Inhaber
- Flow-Empfänger und Shop-E-Mail auf Adressen des Inhabers umstellen; Testbestellungen archivieren.
- Zahlungsarten (Shopify Payments, PayPal, Klarna, Vorkasse) richtet der Inhaber **nach** der Übertragung ein:
  Checkliste `docs/UEBERGABE-ZAHLUNGEN.md`. Weitere Übergabe-Dokumente ebenfalls in `docs/` (per `.shopifyignore` ausgeschlossen).

## Offene Punkte
- Rechtstexte und Impressum sind ENTWÜRFE mit Platzhaltern in eckigen Klammern – vor dem Launch echte Angaben des
  Inhabers eintragen und rechtlich prüfen lassen.
- Zwei Vorlagen `product.json` und `product.displayfolie.json` sind doppelt. Später Testprodukte auf die
  Standardvorlage umstellen und `product.displayfolie.json` entfernen (Store-Mutation, nach Rückfrage).
- Fahrzeugauswahl auf Kollektionsseiten: `snippets/vehicle-selector-data.liquid` nutzt `{% paginate %}`, das den
  URL-Parameter `?page=` mitliest. Auf Kollektionsseiten ab Seite 2 wäre die Fahrzeugliste deshalb leer/unvollständig.
  Vor dem Einsatz dort Daten anders laden (z. B. per JS über Section Rendering API oder Storefront API).
- Liquid liest max. 250 Displayausführungen (inkl. unbestätigter). Ab ca. 200 Einträgen auf Nachladen per JS umbauen.
- Testwerte `passform_bestaetigt = true` und Testprodukte (siehe oben) vor dem Launch zurücksetzen bzw. ersetzen.
- Produktseite: Texte für Lieferzeit, Lieferumfang und Montage sind Platzhalter im Template. Die Testprodukte haben je
  6 generierte Platzhalterbilder (gelbes Label „PLATZHALTER“, Variantenbilder Klar/Matt) – vor dem Launch durch echte
  Fotos ersetzen. Montagevideo fehlt noch (Video-Block zeigt bis dahin einen Platzhalter).
