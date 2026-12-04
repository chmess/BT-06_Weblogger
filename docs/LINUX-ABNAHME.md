# Linux-Abnahme · Stand 04.12.2026

V0.9.24-dev läuft auf dem DeskPi; die Geräteaufzeichnung ist nach ausdrücklich freigegebener Namensänderung gestoppt. Dies ist ein belegter Zwischenstand, keine V1.0-Freigabe. Frühere Funktionsprüfungen stehen in [TESTS.md](TESTS.md), Hardwarebefunde in [BLE-PROTOKOLL.md](BLE-PROTOKOLL.md). „Implementiert“ bedeutet bei Geräteänderungen nicht automatisch „am Gerät ausgeführt“.

## Gebündelter Software-Prüfabschluss

Am 04.12.2026 wurde Quellstand `41ce07f` einmal vollständig softwareseitig geprüft: 333 Python-Tests bestanden; isolierte Browserabnahme mit 45 Prüfpunkten und 16 Screenshots bestanden, keine JavaScript-Ausnahmen oder externen Anfragen. Anschließende reine Statusprüfung des echten Dienstes: V0.9.22, frischer Empfang, aktive Geräteaufzeichnung, Automatik ohne aktuellen Fehler. Keine neuen Gerätebefehle und kein Dienstneustart.

Der vollständige [P0-Abgleich](LINUX-P0-MATRIX.md) zeigte zwei zusätzliche Softwarelücken: Phasenkennzahlen/Ereignisanzahl im gemeinsamen Statistikbericht und Messstellenfilter für Ereignisse. Beide sind inzwischen gezielt geprüft geschlossen: Filter mit V0.9.23, Statistikbericht mit V0.9.24. Hardwarepunkte bleiben offen; deshalb weiterhin keine vollständige V1.0-Freigabe. Frühere zwölfstündige Betriebsbeobachtung unten bleibt ein eigener zeitlich begrenzter Beleg und ist nicht die aktuelle Dienstlaufzeit nach den späteren Aktualisierungen.

## Aktueller Betrieb

Seit dem korrigierenden Dienststart am 03.12.2026 um 20:40:57 MEZ bis zur Prüfung am 04.12.2026 um 08:55 MEZ:

- 24 erfolgreiche geplante Historienabrufe, keine protokollierten automatischen Fehlversuche oder Fehlerereignisse seit diesem Dienststart.
- 138 archivierte Werte im aktuellen Zyklus. Die zuvor gesicherten 108 Werte sind in den verglichenen Roh-, Sequenz-, Messwert- und Kalenderfeldern identisch erhalten.
- Vollständige aktuelle Archivkette ohne Befund: 16 Stände, 48 Dateien. Keine Aussage über andere, hier nicht erneut geprüfte Archive.
- Dienst seit gut zwölf Stunden aktiv, Liveempfang frisch, Gerät meldet aktive Aufzeichnung. Automatik ohne aktuellen Fehler, nächster Abruf geplant.
- Ein kurzer vorhandener GET-Prüflauf über nginx: Verlauf, Statistik und Original-CSV erfolgreich; 16.677 Hostzeilen, CSV-Präfix identisch zur Quelle. Advertising während des Prüflaufs weiter empfangen. Kein erneuter Last-/Langzeittest.

Die privaten Belege liegen unter `private/logger-acceptance-2026-12-04.json` und `private/live-query-check-2026-12-04.json`. Keine echten Gerätekennungen oder Messdaten veröffentlichen. Die Messung belegt weder einen absichtlichen Stromausfall noch langfristige Störungsfreiheit.

## Abnahmestand nach Bereichen

| Bereich | Beleg / verbleibende Grenze |
|---|---|
| Liveempfang, CSV und Wiederanlauf | Reale Speicherung und beobachteter Wiederanlauf belegt; kontrollierter Stromausfall nicht geprüft. |
| Vollhistorie und inkrementelles Nachladen | Reale Übertragungen und Archivintegrität belegt; 30-Minuten-Automatik ausdrücklich aktiviert und wiederholt erfolgreich. |
| Uhr und Aufzeichnung | Uhrsetzen/Rücklesen und genau ein bestätigter Start belegt; Aufzeichnungsintervall 25 Minuten. Aufnahme nach freigegebenem Namenswechsel am 04.12. gestoppt; kein weiterer Start gesendet. |
| Name, Sende-/Aufzeichnungsintervall | Geschützter Schreibablauf real belegt; Name am 04.12. einschließlich Archivschutz und finalem Rücklesen bestätigt. Weitere Änderungen nur bei konkretem Bedarf und passender Freigabe. |
| Sendeleistung, Temperatureinheit, Alarme | Geschützter Schreibpfad implementiert und softwareseitig geprüft. Keine pauschale Hardwareabnahme dieser Setter aus Intervalltests ableiten. |
| Funkmodus / Long Range | Gelesener Code 0 nicht sicher zugeordnet. Regelmäßiger GATT-Zugriff funktioniert im aktuellen Zustand; das beweist keine Long-Range-Einstellung. Unbelegte Änderung gesperrt. |
| Zugangsschlüssel, Startverzögerung, Speicherverhalten | Firmwarefähigkeiten beziehungsweise sichere Schreibverfahren nicht hinreichend belegt. SDK-/App-Abgleich: SetLogSetting schreibt nur Intervall und Einheit; übrige Argumente belegen keine Fähigkeit. Konkrete Herstellerfragen sind vorbereitet. Offen, nicht als unmöglich oder unterstützt behaupten. |
| Werksreset / Löschbefehl | Keine verifizierte Herstellerprozedur. Nutzer hat Fortfahren ohne Werksreset akzeptiert; keinen Ersatzbefehl erfinden. |
| Speicher und Batterie | Nennkapazität/Zeithorizont und datierter Archivumfang sichtbar. Tatsächlich freie Restdauer und belastbare Batterieleergrenze unbekannt; keine erfundene Prozentanzeige/Warnschwelle. Manuelle Batteriewechsel-Vermerke mit Quelle Benutzer sind verfügbar; automatische Batterieereignisse bleiben offen. |
| Klima, Statistik, Messstellen, Export, Save/Load | Implementiert; bisherige Funktions-/Browserprüfungen dokumentiert. Aktueller Verlauf-/Statistik-/CSV-Zugriff zusätzlich real bestätigt. Keine vollständige erneute UI-Abnahme an diesem Datum. |
| Webzugang und Anleitung | Anmeldefreier Loggerzugang; Datenrouten nach V0.9.20-Regression korrigiert und geprüft. BT06-PDF V1.4 Englisch lokal verfügbar; andere Dashboard-Schutzregeln erhalten. |
| Plattformen | DeskPi-Linux real betrieben. Andere Linux-Systeme und SMApi nicht daraus abgenommen; Windows ausdrücklich zurückgestellt. |

## Nächste Schritte

1. Offene Gerätefunktionen anhand vorhandener Hersteller-/Firmwarebelege klären; besonders Funkcode 0. Unbekannte Werte bleiben gesperrt. Kein weiterer Uhr-/Startversuch und keine absichtliche Unterbrechung der laufenden Aufnahme dafür.
2. Automatische Batterieereignisse nur auf belastbare Gerätekennzeichnungen oder belegte Zustandsübergänge stützen. Der Batterietausch liefert noch keine zuverlässige leere Spannungsschwelle.
3. Vor V1.0 die hardwareseitig realisierbaren P0-Anforderungen einzeln gegen Belege abgleichen. Verbleibende Einschränkungen ausdrücklich ausweisen; offene Fähigkeiten nicht stillschweigend streichen.

## Kurze Prüfung nach Änderungen an Datenrouten

Ein erfolgreicher `/api/status`-Aufruf allein genügt nicht: V0.9.20 konnte dort 200 liefern, während Datenrouten abbrachen. Die betroffenen Datenpfade mitprüfen. Für eine vorhandene kleine Hostquelle steht dieser rein lesende Ein-Runden-Prüflauf bereit:

```sh
python3 tools/check_live_queries.py --url http://127.0.0.1/klima --host deskpi.fritz.box --seconds 1 --output private/live-query-check.json
```

Das Werkzeug prüft Verlauf, Statistik und Original-CSV, erzeugt keine Messwerte und sendet keine BLE-Befehle. Es bricht bei mehreren Hostquellen oder Überschreiten seines Datenbudgets ab. Für Gerätehistorien die betroffene Historienroute separat prüfen; vorhandene API-Tests für Simulation, Host- und Gerätequellen entsprechend der Änderung auswählen. Keine bestandenen Prüfungen ohne Anlass wiederholen.
