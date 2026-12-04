# BT-06_Weblogger – Entwicklungsauftrag für Codex

Entwickle einen portablen, vollständig lokalen Klimamonitor für schimmelgefährdete Messstellen mit BT06 BLE Temperatur-/Feuchtigkeitslogger. Projektname BT-06_Weblogger (bisheriger Arbeitsname KlimaMonitor_BT06).

Verbindliche Spezifikation: [PROJEKTBESCHREIBUNG.md](PROJEKTBESCHREIBUNG.md). Prioritäten und Versionsplan: [ROADMAP.md](ROADMAP.md). P0 = Muss für Linux V1.0; P1 = Wunsch nach V1.0; P2 = spätere Erweiterung. Windows erst behandeln, wenn Linux funktioniert. Bei Konflikten hat die Priorisierung in ROADMAP.md Vorrang; ausdrückliche Benutzeranweisungen haben Vorrang.

## Bestätigte Anpassungen vom 21.11.2026
- Windows-Umsetzung und Machbarkeitsprüfung vollständig zurückstellen.
- Kein gesondertes Backup-/Restore-System. Programmeinstellungen per Save Settings / Load Settings als JSON sichern und laden.
- Am 22.11.2026 bestätigt der Nutzer, dass alle Daten gesichert sind, und autorisiert ausdrücklich das Wiederherstellen der Werkseinstellungen. Kein bloßer Aufzeichnungsneustart als Ersatz. Nur belegte Herstellerprozedur verwenden; aktuell kein verifizierter Werksreset implementiert.
- Am 22.11.2026 anschließend bestätigt: ohne Werksreset fortfahren. Einmaliger Aufzeichnungsstart mit 25 Minuten trotz unbekanntem aktuellem Gerätebestand und möglichem Verlust verbliebener Gerätedaten ausdrücklich freigegeben; gesicherte Originalhistorie erhalten. Geräteuhr darf bei belegtem Verfahren aktuell gesetzt werden. Keine geratenen Uhrbefehle.
- Potenziell destruktive Geräteänderungen weiterhin nicht automatisch ausführen. Vorher Historie regulär auslesen und Vollständigkeit prüfen; kein zusätzlicher Backupdienst oder doppeltes Archiv nötig.
- Testdaten reproduzierbar generieren. Private Zigbee-Geräte können lokale Vorlagen liefern; Kennungen und Parameter bleiben unter `private/`, generierte Daten unter `simulation/`. Keine dieser Dateien veröffentlichen.
- SMApi-Verträglichkeit berücksichtigen: sparsame Laufzeit, getrennte Umgebung, gemeinsamer Bluetooth-Adapter als zu prüfende Ressource. Keine ungefragte Installation auf SMApi.

## Bestätigte Prioritäten vom 30.11.2026
- Am 02.12.2026 automatisches Historiennachladen alle 30 Minuten ausdrücklich freigegeben und aktiviert. Neuer Zyklus ausdrücklich gewählt; echter automatischer Lesepfad hat 24 neue Werte mit 16 geprüften Überlappungswerten ergänzt (44 insgesamt). Konfiguration gerätegebunden gespeichert. Keine automatischen Start-/Stop-/Uhr-/Konfigurationsbefehle daraus ableiten. Sieben tatsächliche Zeitplanläufe und drei erfolgreiche weitere Läufe nach beobachtetem Systemneustart am 02.12.2026 nachgewiesen; keine automatische Loggeränderung daraus ableiten.
- Am 01.12.2026 ausdrücklich angeforderter Aufzeichnungsstart erfolgreich ausgeführt: genau ein START, 25-Minuten-Intervall, danach GATT-Status 16 und frisches Advertising „zeichnet auf“ bestätigt. Aufnahme läuft; keinen weiteren Start zu Testzwecken senden. Geräteuhr zuvor erfolgreich korrigiert, alte Hostarchive erhalten.
- Nutzer hat den vorgeschlagenen Versuch mit Sendeintervall 30 → 1 Sekunde einschließlich möglicher Gerätehistorienlöschung und anschließend gestoppter Aufzeichnung ausdrücklich freigegeben. Geschützten Vorbereitungs-/Schreibablauf verwenden, vorhandene Hostarchive erhalten. Uhrkorrektur ebenfalls erlaubt, sobald Verfahren und Kodierung belegt sind; keine erneute pauschale Freigabe nötig. Ein späterer Aufzeichnungsneustart ist dadurch nicht automatisch autorisiert.
- Authentifizierte Proxy-/Endgeräteabnahme entfällt. `/klima/` soll ohne Anmeldung erreichbar sein; Schutz anderer Dashboard-Anwendungen nicht verändern. CSRF-/Origin-Prüfung und Anwendungsgrenzen erhalten.
- Aktuelle Performance ist vorerst ausreichend; weitere Beschleunigung großer Erstabfragen blockiert V1.0 nicht.
- Geräteuhr, Funkmodus/Long Range und zuverlässiger automatischer Historienzugriff haben jetzt Vorrang. Keine ungesicherten Uhr-/Funkbefehle senden.

## Bestätigter späterer Ausbau
- Bedienungsanleitungen der unterstützten Logger sollen direkt im Programm abrufbar sein, passend zum Modell und möglichst lokal als PDF. Dokumentstand/Sprache/Herstellerquelle sichtbar machen; lokale Bereitstellung und öffentliche Weiterverteilung getrennt behandeln.

## Gestaltung und Bedienung der Weboberfläche
- Navigation nach Beobachten, Verwalten und Werkzeugen gliedern. Häufige Aufgaben direkt zugänglich halten; seltene Geräte-/Diagnoseaktionen bei Bedarf aufklappbar anbieten.
- Logger, Messstelle und Zeitraum über gemeinsame Auswahlfelder steuern. Keine duplizierten Eingaben oder versteckten Diagrammabfragen auf Auswertungsseiten; alte Berichte und laufende Antworten bei Auswahlwechsel zuverlässig abgrenzen.
- Neue Funktionen nicht automatisch als weitere dauerhaft offene Panels auf die Übersicht oder Loggerseite setzen. Messwerte, Aufnahmezustand, Datenquelle und relevante Warnungen priorisieren.
- Offene Vorbereitungen und unbestätigte Geräteaktionen deutlich markieren und sichtbar machen. Aufklappen darf keine Geräteaktion oder Bestätigung auslösen.
- Hell/Dunkel und kleine Bildschirme berücksichtigen; Menü per Tastatur bedienbar, kein horizontaler Seitenüberlauf. Bestehende Sicherheits- und Herkunftshinweise erhalten.

## Arbeitsregeln
- Tests nach Änderungsumfang auswählen: standardmäßig nur betroffene Funktionen und Schnittstellen prüfen. Gesamtsuite bei breiten Änderungen, gemeinsamen Kernfunktionen oder vor größeren Freigaben; vollständige Browserprüfung nur bei entsprechend breiten UI-Änderungen. Bestehende Tests behalten, keine unnötigen neuen Tests oder Wiederholungen. Sicherheits- und Datenintegritätsprüfungen nicht auslassen.
- Linux ist führende Entwicklungsversion; Windows bleibt bis zur funktionierenden Linux-Version zurückgestellt.
- Vorhandenen ESPA-Monitor sofern zugänglich als Architektur- und Bedienreferenz analysieren; kompakte Growbox-Weboberfläche als Gestaltungsreferenz, sofern verfügbar. Referenzprojekte nicht verändern.
- Originalmessdaten ausschließlich in CSV, keine SQLite oder andere Datenbank. Einstellungen JSON. Gemeinsame Weboberfläche und API.
- Stabilität, Messdatensicherheit, verifizierte BLE-Kommunikation und korrekte Klimaberechnung haben Vorrang. Keine Wunschfunktionen vorziehen, keine geratenen Gerätebefehle.
- Keine Logger-Konfigurationsänderung oder Speicherlöschung ohne ausdrückliche Nutzeraktion; potenziell destruktive Änderungen erst nach vollständigem verifiziertem Historienauslesen und Bestätigung.
- Wiederkehrende Aufgaben möglichst durch wiederverwendbare Skripte automatisieren. Keine unnötigen permanenten Hilfsdienste. Keine unnötigen Root-/Administratorrechte.
- Öffentlicher Quellcode: keine realen Messdaten, Zugangsschlüssel, privaten Referenzquellcode oder persönlichen Gerätekennungen committen. Testdaten synthetisch und getrennt halten.
- Kleine überprüfbare Versionsschritte, Tests, konsistente Versionsangaben, CHANGELOG und offene Punkte pflegen. Keine funktionierenden Bereiche ohne Grund umbauen.
- Hardwaregrenzen und nicht verfügbare Referenzen transparent dokumentieren; keine Testergebnisse vortäuschen.
- V1.0 erst nach Abnahme aller hardwareseitig realisierbaren P0-Funktionen. Prioritätsänderungen mit Auftraggeber abstimmen.

## Erster Auftrag
Lies alle drei Dokumente. Untersuche Herstellerunterlagen und tatsächliche Firmware, prüfe Lizenz und Machbarkeit, analysiere ESPA-Referenz falls verfügbar. Erstelle README, Architektur, CSV-/API-Spezifikation, Protokolldokumentation, Projektstruktur und Skripte. Beginne mit V0.1 und BLE-Diagnose ohne Logger-Schreibbefehle. Keine vorhandenen Loggerdaten oder Einstellungen verändern. Betriebssystem-Kopplung nur auf ausdrücklichen Klick/CLI-Option. Aktuellen Stand und Hardwaregrenzen in README und CHANGELOG dokumentieren.
