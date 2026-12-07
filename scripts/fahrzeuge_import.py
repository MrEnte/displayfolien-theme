#!/usr/bin/env python3
"""
Fahrzeugdaten (Metaobjects Marke → Modell → Baureihe → Displayausführung) per CSV pflegen.

Eine Zeile pro Displayausführung. Spalten:
    Marke; Modell; Baureihe; Baujahr von; Baujahr bis; Display; Erkennungshinweis;
    Passform bestätigt; Display-Handle; Produkte (nur Info)

Aufruf (WSL-Terminal, im Projektordner):
    # 1) Aktuellen Stand aus dem Shop als CSV holen (nur lesen)
    python3 scripts/fahrzeuge_import.py <shop>.myshopify.com --export scripts/fahrzeuge.csv

    # 2) CSV bearbeiten (Excel/LibreOffice, als CSV speichern), dann Probelauf – ändert NICHTS
    python3 scripts/fahrzeuge_import.py <shop>.myshopify.com scripts/fahrzeuge.csv

    # 3) Änderungen wirklich schreiben
    python3 scripts/fahrzeuge_import.py <shop>.myshopify.com scripts/fahrzeuge.csv --ausfuehren

Regeln:
- Es wird nie etwas gelöscht. Einträge im Shop, die in der CSV fehlen, bleiben unverändert.
- Marke/Modell/Baureihe werden über den Namen (innerhalb der übergeordneten Ebene) gefunden,
  sonst neu angelegt. Displays über „Display-Handle“, sonst über den Namen innerhalb der Baureihe.
- Eine Namensänderung bei Marke/Modell/Baureihe legt deshalb einen NEUEN Eintrag an –
  Namen im Admin ändern, nicht in der CSV.
- Alle Spalten außer „Produkte (nur Info)“ werden geschrieben: leere Zelle = Feld leeren
  (z. B. „Baujahr bis“ leer = bis heute).
- Logo (Marke) und Bild (Display) werden nicht per CSV gepflegt, sondern im Admin; sie bleiben erhalten.
- Welches Produkt zu einem Display gehört, steht am Produkt (CSV-Spalte „Kompatible Displays“
  im Shopify-Produktimport). Die Spalte „Produkte (nur Info)“ zeigt das nur an.

Voraussetzung: shopify store auth (Scopes read/write_metaobjects, read_products), siehe CLAUDE.md.
"""
import csv
import io
import json
import re
import subprocess
import sys

SPALTEN = ["Marke", "Modell", "Baureihe", "Baujahr von", "Baujahr bis", "Display",
           "Erkennungshinweis", "Passform bestätigt", "Display-Handle", "Produkte (nur Info)"]
PFLICHT = ["Marke", "Modell", "Baureihe", "Baujahr von", "Display", "Passform bestätigt"]
JA = {"ja", "j", "true", "wahr", "1", "x", "yes"}
NEIN = {"nein", "n", "false", "falsch", "0", "", "no"}


# --------------------------------------------------------------------------- #
# GraphQL über die Shopify CLI
# --------------------------------------------------------------------------- #
def gql(store, query, variables=None, mutation=False):
    cmd = ["shopify", "store", "execute", "--store", store, "--json", "--no-input", "--query", query]
    if variables is not None:
        cmd += ["--variables", json.dumps(variables)]
    if mutation:
        cmd.append("--allow-mutations")
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = r.stdout
    start = out.find("{")
    try:
        data = json.JSONDecoder().raw_decode(out[start:])[0] if start != -1 else None
    except json.JSONDecodeError:
        data = None
    if r.returncode != 0 or data is None or data.get("errors") or "error" in data:
        print(out)
        print(r.stderr, file=sys.stderr)
        sys.exit("Fehler beim Aufruf der Shopify CLI (siehe oben).")
    return data.get("data", data)


Q_METAOBJECTS = """
query($type: String!, $after: String) {
  metaobjects(type: $type, first: 250, after: $after) {
    pageInfo { hasNextPage endCursor }
    nodes {
      id handle
      fields { key value }
      referencedBy(first: 20) { nodes { referencer { ... on Product { handle } } } }
    }
  }
}
"""

M_CREATE = """
mutation($metaobject: MetaobjectCreateInput!) {
  metaobjectCreate(metaobject: $metaobject) {
    metaobject { id handle }
    userErrors { field message code }
  }
}
"""

M_UPDATE = """
mutation($id: ID!, $metaobject: MetaobjectUpdateInput!) {
  metaobjectUpdate(id: $id, metaobject: $metaobject) {
    metaobject { id handle }
    userErrors { field message code }
  }
}
"""


def lade(store, typ):
    eintraege, after = [], None
    while True:
        d = gql(store, Q_METAOBJECTS, {"type": typ, "after": after})["metaobjects"]
        for n in d["nodes"]:
            f = {x["key"]: x["value"] for x in n["fields"]}
            produkte = [r["referencer"]["handle"] for r in n["referencedBy"]["nodes"]
                        if r.get("referencer") and r["referencer"].get("handle")]
            eintraege.append({"id": n["id"], "handle": n["handle"], "f": f, "produkte": produkte})
        if not d["pageInfo"]["hasNextPage"]:
            return eintraege
        after = d["pageInfo"]["endCursor"]


def lade_alles(store):
    return {t: lade(store, t) for t in
            ("fahrzeug_marke", "fahrzeug_modell", "fahrzeug_baureihe", "display_ausfuehrung")}


def slug(*teile):
    s = "-".join(teile).lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss"), (",", "-")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def norm(s):
    return " ".join((s or "").split()).casefold()


# --------------------------------------------------------------------------- #
# Export
# --------------------------------------------------------------------------- #
def export(store, pfad):
    daten = lade_alles(store)
    by_id = {e["id"]: e for t in daten.values() for e in t}
    zeilen = []
    for d in daten["display_ausfuehrung"]:
        br = by_id.get(d["f"].get("baureihe"))
        mo = by_id.get(br["f"].get("modell")) if br else None
        ma = by_id.get(mo["f"].get("marke")) if mo else None
        if not (br and mo and ma):
            print(f"  ! Display {d['handle']} hat keine vollständige Kette Baureihe/Modell/Marke – übersprungen")
            continue
        zeilen.append([
            ma["f"].get("name", ""), mo["f"].get("name", ""), br["f"].get("name", ""),
            br["f"].get("baujahr_von") or "", br["f"].get("baujahr_bis") or "",
            d["f"].get("name", ""), d["f"].get("erkennungshinweis") or "",
            "ja" if d["f"].get("passform_bestaetigt") == "true" else "nein",
            d["handle"], ", ".join(d["produkte"]),
        ])
    zeilen.sort(key=lambda z: (norm(z[0]), norm(z[1]), z[3], norm(z[2]), norm(z[5])))
    # Semikolon + UTF-8 mit BOM: öffnet sich in deutschem Excel direkt korrekt
    with open(pfad, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh, delimiter=";", lineterminator="\n")
        w.writerow(SPALTEN)
        w.writerows(zeilen)
    print(f"{len(zeilen)} Displayausführungen exportiert nach {pfad}")


# --------------------------------------------------------------------------- #
# CSV lesen + prüfen
# --------------------------------------------------------------------------- #
def lese_csv(pfad):
    roh = open(pfad, "rb").read()
    for enc in ("utf-8-sig", "cp1252"):
        try:
            text = roh.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    erste = text.split("\n", 1)[0]
    trenner = ";" if erste.count(";") >= erste.count(",") else ","
    reader = csv.DictReader(io.StringIO(text, newline=""), delimiter=trenner)
    fehlend = [s for s in SPALTEN[:-2] if s not in (reader.fieldnames or [])]
    if fehlend:
        sys.exit(f"Spalten fehlen in der CSV: {', '.join(fehlend)}")
    fehler, zeilen = [], []
    for nr, z in enumerate(reader, start=2):
        z = {k: (v or "").strip() for k, v in z.items() if k}
        if not any(z.values()):
            continue
        for s in PFLICHT:
            if not z.get(s):
                fehler.append(f"Zeile {nr}: „{s}“ fehlt")
        jahre = {}
        for s in ("Baujahr von", "Baujahr bis"):
            if z.get(s):
                if not re.fullmatch(r"(19[5-9]\d|20\d\d)", z[s]):
                    fehler.append(f"Zeile {nr}: „{s}“ = {z[s]!r} ist kein Jahr")
                else:
                    jahre[s] = int(z[s])
        if len(jahre) == 2 and jahre["Baujahr bis"] < jahre["Baujahr von"]:
            fehler.append(f"Zeile {nr}: Baujahr bis liegt vor Baujahr von")
        pf = z.get("Passform bestätigt", "").lower()
        if pf not in JA | NEIN:
            fehler.append(f"Zeile {nr}: „Passform bestätigt“ = {z['Passform bestätigt']!r} (erlaubt: ja/nein)")
        z["_passform"] = "true" if pf in JA else "false"
        z["_nr"] = nr
        zeilen.append(z)

    # Gleiche Baureihe muss überall dieselben Baujahre haben; Displays nicht doppelt
    br_jahre, displays = {}, {}
    for z in zeilen:
        key = (norm(z["Marke"]), norm(z["Modell"]), norm(z["Baureihe"]))
        j = (z.get("Baujahr von"), z.get("Baujahr bis"))
        if key in br_jahre and br_jahre[key][0] != j:
            fehler.append(f"Zeile {z['_nr']}: Baureihe „{z['Baureihe']}“ hat andere Baujahre als in "
                          f"Zeile {br_jahre[key][1]}")
        br_jahre.setdefault(key, (j, z["_nr"]))
        dkey = z.get("Display-Handle") or key + (norm(z["Display"]),)
        if dkey in displays:
            fehler.append(f"Zeile {z['_nr']}: Display doppelt (siehe Zeile {displays[dkey]})")
        displays.setdefault(dkey, z["_nr"])
    if fehler:
        print("CSV enthält Fehler – es wurde nichts geändert:")
        for f in fehler:
            print("  ✗", f)
        sys.exit(1)
    return zeilen


# --------------------------------------------------------------------------- #
# Abgleich
# --------------------------------------------------------------------------- #
class Abgleich:
    def __init__(self, store, ausfuehren):
        self.store, self.ausfuehren = store, ausfuehren
        self.daten = lade_alles(store)
        self.handles = {t: {e["handle"] for e in es} for t, es in self.daten.items()}
        self.neu = self.geaendert = self.gleich = 0
        self.zaehler_tmp = 0

    def finde(self, typ, name, eltern_key=None, eltern_id=None):
        for e in self.daten[typ]:
            if norm(e["f"].get("name")) == norm(name) and (eltern_key is None or e["f"].get(eltern_key) == eltern_id):
                return e
        return None

    def schreibe(self, typ, eintrag, felder, handle_vorschlag, label):
        """Legt an oder aktualisiert nur geänderte Felder. Gibt die ID zurück (im Probelauf ggf. Platzhalter)."""
        if eintrag is None:
            handle = handle_vorschlag
            i = 1
            while handle in self.handles[typ]:
                i += 1
                handle = f"{handle_vorschlag}-{i}"
            self.handles[typ].add(handle)
            self.neu += 1
            print(f"  + neu      {typ}/{handle}  ({label})")
            if not self.ausfuehren:
                self.zaehler_tmp += 1
                neu = {"id": f"neu:{typ}:{self.zaehler_tmp}", "handle": handle, "f": dict(felder), "produkte": []}
                self.daten[typ].append(neu)
                return neu["id"]
            p = gql(self.store, M_CREATE, {"metaobject": {
                "type": typ, "handle": handle,
                "fields": [{"key": k, "value": v} for k, v in felder.items()]}},
                mutation=True)["metaobjectCreate"]
            self.pruefe(p, f"{typ}/{handle}")
            neu = {"id": p["metaobject"]["id"], "handle": handle, "f": dict(felder), "produkte": []}
            self.daten[typ].append(neu)
            return neu["id"]

        diff = {k: v for k, v in felder.items() if (eintrag["f"].get(k) or "") != v}
        if not diff:
            self.gleich += 1
            return eintrag["id"]
        self.geaendert += 1
        print(f"  ~ ändern   {typ}/{eintrag['handle']}  ({label})")
        for k, v in diff.items():
            alt = (eintrag["f"].get(k) or "").replace("\n", " ⏎ ")
            print(f"        {k}: {alt[:60]!r} → {v.replace(chr(10), ' ⏎ ')[:60]!r}")
        if self.ausfuehren:
            p = gql(self.store, M_UPDATE, {"id": eintrag["id"], "metaobject": {
                "fields": [{"key": k, "value": v} for k, v in diff.items()]}},
                mutation=True)["metaobjectUpdate"]
            self.pruefe(p, f"{typ}/{eintrag['handle']}")
        eintrag["f"].update(diff)
        return eintrag["id"]

    @staticmethod
    def pruefe(payload, was):
        if payload is None:
            sys.exit(f"Fehler bei {was}: leere Antwort (fehlende Berechtigung/Scope?)")
        if payload.get("userErrors"):
            sys.exit(f"Fehler bei {was}: {json.dumps(payload['userErrors'], indent=2, ensure_ascii=False)}\n"
                     "Abbruch – bis hierhin ausgeführte Änderungen bleiben bestehen.")

    def zeile(self, z):
        ma = self.finde("fahrzeug_marke", z["Marke"])
        ma_id = self.schreibe("fahrzeug_marke", ma, {"name": z["Marke"]}, slug(z["Marke"]), z["Marke"])

        mo = self.finde("fahrzeug_modell", z["Modell"], "marke", ma_id)
        mo_id = self.schreibe("fahrzeug_modell", mo, {"name": z["Modell"], "marke": ma_id},
                              slug(z["Marke"], z["Modell"]), f"{z['Marke']} {z['Modell']}")

        br = self.finde("fahrzeug_baureihe", z["Baureihe"], "modell", mo_id)
        br_id = self.schreibe("fahrzeug_baureihe", br, {
            "name": z["Baureihe"], "modell": mo_id,
            "baujahr_von": z["Baujahr von"], "baujahr_bis": z.get("Baujahr bis", ""),
        }, slug(z["Marke"], z["Baureihe"]), f"{z['Marke']} {z['Baureihe']}")

        if z.get("Display-Handle"):
            di = next((e for e in self.daten["display_ausfuehrung"] if e["handle"] == z["Display-Handle"]), None)
            if di is None:
                sys.exit(f"Zeile {z['_nr']}: Display-Handle {z['Display-Handle']!r} gibt es im Shop nicht. "
                         "Für neue Displays die Spalte leer lassen.")
        else:
            di = self.finde("display_ausfuehrung", z["Display"], "baureihe", br_id)
        self.schreibe("display_ausfuehrung", di, {
            "name": z["Display"], "baureihe": br_id,
            "erkennungshinweis": z.get("Erkennungshinweis", ""),
            "passform_bestaetigt": z["_passform"],
        }, slug(z["Marke"], z["Baureihe"], z["Display"]), f"{z['Marke']} {z['Baureihe']} – {z['Display']}")
        return di


def importiere(store, pfad, ausfuehren):
    zeilen = lese_csv(pfad)
    print(f"{len(zeilen)} Zeilen gelesen. {'ÄNDERUNGEN WERDEN GESCHRIEBEN' if ausfuehren else 'Probelauf – es wird nichts geändert'}\n")
    a = Abgleich(store, ausfuehren)
    ohne_produkt = []
    for z in zeilen:
        di = a.zeile(z)
        if z["_passform"] == "true" and not (di and di["produkte"]):
            ohne_produkt.append(f"{z['Marke']} {z['Baureihe']} – {z['Display']}")
    print(f"\nNeu: {a.neu}, geändert: {a.geaendert}, unverändert: {a.gleich}")
    if ohne_produkt:
        print("\nHinweis – Passform bestätigt, aber kein Produkt verweist darauf (im Shop nicht kaufbar):")
        for d in ohne_produkt:
            print("  •", d)
    if not ausfuehren and (a.neu or a.geaendert):
        print("\nZum Schreiben denselben Befehl mit --ausfuehren starten.")


def main():
    args = sys.argv[1:]
    if not args or not args[0].endswith(".myshopify.com"):
        sys.exit(__doc__)
    store = args[0]
    if "--export" in args:
        i = args.index("--export")
        if i + 1 >= len(args):
            sys.exit("Aufruf: … --export <datei.csv>")
        export(store, args[i + 1])
    elif len(args) >= 2:
        importiere(store, args[1], "--ausfuehren" in args)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
