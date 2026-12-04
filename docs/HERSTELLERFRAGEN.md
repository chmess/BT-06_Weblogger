# Offene Herstellerfragen zum BT06

Vorbereitete technische Rückfragen zur BT06-Firmware 2.05; nicht versandt. Keine Gerätekennungen, Messwerte, Zugangsschlüssel oder privaten Referenzauszüge beifügen.

Öffentliche Referenz: [BT06 User Manual V1.4](https://d.tzonedigital.com/f/d/BT%20Series/User%20Manual/BT06-User%27s%20Manual%20V1.4.pdf). Bisherige Befunde: [BLE-PROTOKOLL.md](BLE-PROTOKOLL.md).

## Long Range

1. Welche Bedeutung haben die Rückgabewerte 0, 1 und 2 des BT06-Funkmodusgetters `7237` bei Firmware 2.05? Insbesondere: Ist 0 ein gültiger Zustand, ein nicht unterstütztes Merkmal oder ein anderer Betriebsmodus?
2. Welche Werte darf der zugehörige Setter entgegennehmen? Bitte Firmware-/Hardwarevarianten und die Zuordnung zu Standard-BLE beziehungsweise Long Range angeben.
3. Verändert ein Wechsel Messspeicher, Aufzeichnungsstatus oder andere Parameter? Welche Save-/Abschlussbefehle und welches Rücklesen sind erforderlich?
4. Gilt die im Handbuch beschriebene temporäre Umschaltung durch kurzen START auf Standard-BLE auch bei Rückgabecode 0? Wie lässt sich der tatsächliche Funkmodus rein lesend eindeutig feststellen?

## Aufzeichnungsparameter und Speicher

1. Unterstützt diese BT06-Firmware Startverzögerung, zeitgesteuerten Start, Stopp über Tasten oder wählbares Verhalten bei vollem Speicher? Falls ja, bitte modellbezogene Payload-/Statusdokumentation angeben.
2. Welche Bedeutung haben die übrigen Bytes im 15-Byte-Aufzeichnungsblock außer Intervall an Byte 0/1 und Einheit an Byte 6? Die untersuchten BT06-SetLogSetting-Implementierungen schreiben nur diese drei Bytes; zusätzliche SDK-Methodenargumente sind deshalb kein Funktionsnachweis.
3. Was geschieht tatsächlich nach Erreichen der angegebenen Nennkapazität von 32.000 Werten: Aufnahmeende, Überschreiben oder variantenabhängiges Verhalten? Gibt es einen zuverlässig lesbaren Zähler freier/belegter Einträge?

## Batterie und Zugang

1. Gibt es ein dokumentiertes Low-Battery-Flag oder einen modell-/batterietypbezogenen sicheren Grenzwert? Ist die Display-Balkenanzeige eine andere Information als die Advertising-Spannung?
2. Wie lässt sich der aktuelle Anwendungs-Zugangsmodus sicher rein lesend prüfen? Welche Auswirkungen hat eine Zugangsschlüsseländerung auf Historie, Aufzeichnung und nachfolgende Verbindungen? Bluetooth-Pairing bitte getrennt beschreiben.

## Umgang mit den Antworten

Erst modell- und firmwarebezogene Belege auswerten. Vor potenziell destruktiven Geräteversuchen vollständigen aktuellen Bestand prüfen und den konkreten Ablauf mit Folgen freigeben lassen. Die laufende Aufnahme nicht für unbestätigte Befehle unterbrechen. Aus ausbleibender Dokumentation keine fehlende Hardwarefähigkeit ableiten.
