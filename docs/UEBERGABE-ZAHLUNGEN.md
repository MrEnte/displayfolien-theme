# Checkliste: Zahlungsarten einrichten

Für den Inhaber, **nach der Übertragung des Shops**. Im Prototyp sind bewusst keine echten Zahlungsarten
aktiv: Shopify Payments darf vor der Übertragung nicht aktiviert werden, und die Zahlungen sollen auf das
Konto des Inhabers laufen. Bis dahin gibt es nur das Test-Gateway („Bogus Gateway“).

Alle Schritte im Shopify-Admin unter **Einstellungen → Zahlungen**, sofern nicht anders angegeben.
Stand der Angaben: Shopify-Hilfe, Dezember 2026. Shopify fragt beim Einrichten selbst ab, welche
Unterlagen nötig sind.

## Überblick: Welche Zahlungsart worüber läuft

| Zahlungsart | Worüber | Aufwand |
|---|---|---|
| Kreditkarte (Visa, Mastercard, Amex, Maestro) | Shopify Payments | automatisch |
| Apple Pay, Google Pay, Shop Pay | Shopify Payments | automatisch (Express-Buttons im Checkout) |
| Klarna (Rechnung / Ratenkauf) | Shopify Payments | einschalten |
| PayPal | PayPal Express Checkout | PayPal-Geschäftskonto verbinden |
| Vorkasse / Überweisung | manuelle Zahlungsart | Text mit Bankdaten eintragen |

**Gebühren:** Bei Shopify Payments fallen nur die Kartengebühren an. Ist Shopify Payments aktiv, berechnet
Shopify auf PayPal-Zahlungen keine zusätzliche Transaktionsgebühr. Andere Zahlungsanbieter (z. B. Mollie)
kosten immer eine Shopify-Transaktionsgebühr zusätzlich (Satz je Tarif, siehe shopify.com/pricing).
Manuelle Zahlungsarten (Vorkasse) sind gebührenfrei.

## Vor der Übertragung (Entwickler)
- [ ] Unter Einstellungen → Zahlungen prüfen, dass **kein PayPal-Konto** und kein anderer Anbieter mit
      Daten des Entwicklers verbunden ist. Falls doch: Verbindung trennen.
- [ ] Testbestellungen archivieren, damit sie nicht in den echten Bestellungen auftauchen.

## Nach der Übertragung (Inhaber)

### 1. Tarif und Test-Gateway
- [ ] Tarif **Basic** wählen (wird bei der Übertragung abgefragt).
- [ ] Test-Gateway („Bogus Gateway“ / „(for testing) Bogus Gateway“) **deaktivieren**.

### 2. Shopify Payments aktivieren
- [ ] „Shopify Payments aktivieren“ und die Angaben vervollständigen: Unternehmen/Rechtsform, Adresse,
      Steuernummer bzw. USt-IdNr., persönliche Angaben mit Ausweis, Bankkonto (IBAN) für Auszahlungen.
- [ ] Bezeichnung auf der Kartenabrechnung des Kunden festlegen (z. B. „DISPLAYFOLIEN“).
- [ ] Prüfen, dass **Apple Pay, Google Pay und Shop Pay** eingeschaltet sind (sind standardmäßig aktiv).
- [ ] **Klarna** unter den Zahlungsmethoden von Shopify Payments einschalten.
- [ ] Auszahlungsrhythmus prüfen.

### 3. PayPal verbinden
- [ ] PayPal-**Geschäftskonto** bereithalten (ein Privatkonto reicht nicht; bei PayPal kostenlos umstellbar).
- [ ] Unter „Unterstützte Zahlungsmethoden“ PayPal aktivieren und mit dem PayPal-Konto anmelden.
- [ ] Bei PayPal ggf. die E-Mail-Adresse bestätigen, sonst kommen keine Zahlungen an.

### 4. Optional: Vorkasse / Überweisung
- [ ] „Manuelle Zahlungsmethoden“ → Banküberweisung hinzufügen.
- [ ] Zahlungsanweisung eintragen, z. B.:
      „Bitte überweise den Betrag innerhalb von 7 Tagen auf: Kontoinhaber …, IBAN …, BIC …,
      Verwendungszweck: deine Bestellnummer. Wir starten die Fertigung nach Zahlungseingang.“
- [ ] Wichtig für die Fertigung auf Bestellung: Vorkasse-Bestellungen erst nach Zahlungseingang als
      „bezahlt“ markieren. Die Übergabe an die Produktion startet erst bei bezahlten Bestellungen.

### 5. Testen
- [ ] Testkauf mit echter Karte über einen kleinen Betrag, danach im Admin erstatten.
- [ ] Testkauf mit PayPal, danach erstatten.
- [ ] Auf dem Smartphone prüfen, dass Apple Pay (iPhone/Safari) bzw. Google Pay (Android/Chrome)
      im Checkout erscheint.

### 6. Shop-Texte
- [ ] Zahlungsarten in AGB bzw. auf einer Seite „Zahlung & Versand“ aufführen.
- [ ] Zahlungs-Icons im Footer: Im Theme-Editor im Footer den Block „Zahlungsmethoden“ hinzufügen.
      Er zeigt automatisch die aktiven Zahlungsarten.
