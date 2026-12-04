# Linux-P0-Abgleich · 04.12.2026

Verbindliche Basis: [ROADMAP.md](../ROADMAP.md), [Projektspezifikation](../PROJEKTBESCHREIBUNG.md) und bestätigte Nutzeranpassungen. Umfassender Prüflauf: `41ce07f`, V0.9.22-dev. Fortschreibung bis V0.9.24: gemeinsame Statistik mit 63 betroffenen Python-Prüfungen und sieben gezielten Browserprüfpunkten ergänzt; V0.9.23: Ereignis-Messstellenfilter mit 34 betroffenen Python-Prüfungen und sechs gezielten Browserprüfpunkten ergänzt. Das ist der Abschluss des aktuellen Software-Prüflaufs, keine vollständige V1.0-Freigabe.

BELEGT = im genannten Umfang implementiert und geprüft; TEILWEISE = ausdrücklich genannte Lücke; OFFEN = kein ausreichender Nachweis. Hardwareabnahme gilt nur für den tatsächlich betriebenen BT06 und DeskPi. Einzelne grüne Tests ersetzen keine Anforderung.

| ID | P0-Bereich | Stand und Belege |
|---|---|---|
| L01 | Portable Linux-Ausführung, Start/Stop/Status, getrennte Datenwurzel | BELEGT auf DeskPi; Instanz-/Prozessschutz, Wiederanlauf und separate Wurzeln softwareseitig geprüft. Anleitungsimport mit separater Wurzel ebenfalls geprüft. Andere Architekturen/SMApi nicht real abgenommen. |
| L02 | BLE-Suche, Auswahl, Identifikation, Advertising, Wiederverbindung | BELEGT für das bestätigte BT06-2.05-Format; echter aktueller Empfang. Kopplung kein Zwang für den laufenden Leser. Unbekannte Formate/Identitäten werden abgewiesen. |
| L03 | Vollhistorie, Dedupe, inkrementelles Nachladen, Automatik | BELEGT real und softwareseitig; aktuelle Archivkette geprüft, 30-Minuten-Zeitplan läuft. Unterschiedliche Zyklen bleiben getrennt. |
| L04 | Gerätekonfiguration und Aufnahmeschutz | TEILWEISE: Intervall-/Uhr-/Namensänderung und Start real belegt. Namenssetter am 04.12. mit Vollarchiv vor/nach Stopp jeweils 140 Werte, finalem Rücklesen und gestoppter Aufnahme bestätigt. Leistung, Einheit und Alarmsetter implementiert/softwareseitig geprüft, keine pauschale Hardwareabnahme. Potenziell destruktive neue Versuche benötigen einen konkreten bestätigten Ablauf. |
| L05 | Long Range, Zugangsschlüssel, Startverzögerung, Speicherverhalten | OFFEN: Code 0 nicht zugeordnet; weitere Fähigkeiten/Schreibverfahren nicht ausreichend belegt. SDK-Signaturen sind kein Firmwarebeweis. Siehe Herstellerfragen und Protokoll. |
| L06 | Native CSV, Monatsgrenzen, Dedupe, Beschädigung, atomare Konfiguration | BELEGT durch Original-/Exportprüfungen, Integritätsdiagnose und Fehler-/DST-/Recoverytests. Kein Datenbankersatz und kein gesonderter Backupdienst. |
| L07 | Deutsche responsive Offline-Weboberfläche | BELEGT; V0.9.26 gestaltet/gliedert Oberfläche neu. 45 bestehende und zwölf gezielte Browserprüfpunkte inklusive 390-Pixel-Menü, Warnsichtbarkeit und Hell/Dunkel bestanden, ohne JavaScript-Ausnahmen oder externe Anfragen. Lokale Assets und SVG-/ICO-Favicons erhalten. |
| L08 | Übersicht, Aufnahme-/Verbindungs-/Speicher-/Batteriestatus | TEILWEISE: verfügbare Mess-/Statuswerte und Unbekannt-Kennzeichnung vorhanden; tatsächliche freie Speicherrestzeit und belastbarer Batterieleerzustand bleiben unbekannt. Keine erfundenen Prozent-/Restlaufzeitangaben. |
| L09 | Interaktiver Verlauf, Zeitraum, Zoom, Achsen, Grenzen, Verdichtung | BELEGT im vorhandenen Funktionsumfang durch Browser-/Verdichtungsprüfungen; umfangreiche Performancebelege in PERFORMANCE.md. Performance vom Nutzer vorerst akzeptiert. Keine neue Millionenzeilenmessung für diesen Abschluss. |
| L10 | Taupunkt, absolute Feuchte, Oberflächenrechner, Annahmen | BELEGT durch Referenz-/Grenzwerttests und Browserprüfung. Oberfläche wird nur mit ausdrücklicher Temperaturannahme berechnet. |
| L11 | Zeitabhängige Feuchtephasen, Dauer, Hysterese, Lücken | BELEGT in eigener Taupunkt-/Feuchteansicht und für aktiv zugeordnete neue Hostwerte. Keine Schimmelwahrscheinlichkeit und keine Entwarnung über unbekannte Zeit. |
| L12 | Statistik einschließlich Feuchtestunden/längster Phase/Ereigniszahl | BELEGT seit V0.9.24: Originalwertstatistik und Feuchtephasen im selben Bericht/Zeitraum; Kriterien/Annahmen/Unbekannt-Zeit sichtbar. Gespeicherte Hostereignisse separat passend gezählt, nicht auf Simulation/Gerätezeit übertragen. Original-CSV unverändert. |
| L13 | Ereignisse, Filter und CSV | TEILWEISE: persistente Ereignisse, Zeit-/Logger-/Typ-/Stufenfilter und vollständiger gefilterter CSV-Export belegt; manuelle Batteriewechsel-Vermerke vorhanden. Messstellenfilter seit V0.9.23 vorhanden; gespeicherte Zuordnung bleibt auch nach Loggerwechsel erhalten. Automatische Batterieereignisse ohne sicheren Zustandsbeleg offen. |
| L14 | Original-CSV und Auswahl-/Klimaexport | BELEGT mit Herkunfts-/Zeitkennzeichnung, Zeitbereich und tatsächlichen Originalwerten; Export aus Übersicht/Verlauf/Statistik und eigener Exportansicht. |
| L15 | Messstellen und historische Loggerzuordnung | BELEGT durch Zuordnungs-/Wechseltests und Browserprüfung. Unzugeordnete Altwerte werden nicht nachträglich erfundenen Messstellen zugeschlagen. |
| L16 | Save/Load Settings, Vorschau, Datenisolation | BELEGT durch Import-/Konfigurations- und Browserprüfungen; Vorschau verändert nichts, Übernahme explizit. |
| L17 | Zugriffsschutz, Serialisierung, Fehleranzeige, Recovery | BELEGT im implementierten Umfang durch Origin-/CSRF-/Pfad-/Job-/Fehler-/Recoverytests. Anmeldefreier Loggerzugang ausdrücklich gewünscht; Schutz anderer Dashboard-Anwendungen bleibt bestehen. Physischer Stromausfall nicht geprüft. |
| L18 | Diagnose, Dokumentation und automatisierte Prüfungen | BELEGT für die vorhandenen Diagnosefunktionen. Abschlusslauf: 333 Python-Tests und 45 Browserprüfpunkte erfolgreich, 16 private Screenshots. Hardwaregrenzen und zusätzliche Softwarelücken sind ausgewiesen. |

## Ergebnis und Reihenfolge

Der aktuelle Software-Prüflauf ist erfolgreich abgeschlossen. V1.0 bleibt wegen der offenen beziehungsweise teilweise erfüllten P0-Punkte ungefreigegeben. Keine Einschränkung wurde stillschweigend aus dem Auftrag gestrichen.

Messstellenfilter aus L13 und Statistikzusammenführung L12 sind geschlossen und gezielt geprüft. Die noch offenen Punkte betreffen vor allem belegbare Gerätefähigkeiten, reale Setterabnahmen und automatische Batterieereignisse. Keine vollständige Testsuite ohne neuen Anlass wiederholen. Für offene Hardwarefähigkeiten weiter belastbare Belege beschaffen; keine geratenen Setter und keine Unterbrechung der laufenden Aufnahme. Weitere reale Settertests nur bei konkretem Bedarf und freigegebenen Folgen.

Windows bleibt zurückgestellt. SMApi und ein kontrollierter physischer Stromausfall sind zusätzliche, aktuell nicht bestandene Plattform-/Betriebsprüfungen. Kein neuer Start, Save, Reset oder Dienstneustart wurde für diese Abnahme ausgeführt.

Prüfprotokolle liegen privat in `test-results/linux-acceptance-unit.log`, `test-results/linux-acceptance-browser.log` und `private/linux-software-acceptance.json`. Frühere Funktions-/Hardwarebelege: [TESTS.md](TESTS.md), [BLE-PROTOKOLL.md](BLE-PROTOKOLL.md), [LINUX-ABNAHME.md](LINUX-ABNAHME.md).
