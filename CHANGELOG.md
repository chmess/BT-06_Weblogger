# Änderungen

## 0.9.27-dev · 2026-12-04

- Gemeinsame einklappbare Auswahl für Logger, Messstelle, Testlauf/Historienstand und Zeitraum direkt über Verlauf, Feuchteauswertung, Statistik und Export. Aktive Auswahl in der Zusammenfassung sichtbar; Übersicht und Einrichtungsseiten bleiben kompakt. Keine duplizierten Bedienelemente oder geänderten Geräteaktionen.
- Auswahlwechsel markieren vorhandene Berichte als veraltet, verwerfen laufende Antworten und unpassende Export-/Zeitzuordnungszustände. Außerhalb der Verlaufseite keine unsichtbare Diagrammabfrage; Auswertung explizit starten. Freie Zeiträume auch dort übernehmbar. Verlauf-Schnellaktion lädt das Diagramm jetzt zuverlässig; Bildunterschrift nennt den Logger.
- Zehn gezielte Bedienprüfpunkte im Browser mit eingebetteten lokalen Assets und isolierter API-Anbindung erfolgreich; Desktop-/390-Pixel-Screenshots geprüft. Native Browser-HTTP-Navigation hängt in der aktuellen Ausführungsumgebung bereits vor den Prüfschritten, auch ohne Seiten-JavaScript; deshalb keine bestandene normale Browser-Gesamtsuite für diesen Stand behauptet. Webasset-/Favicon-MIME-Test bestanden, bisherige IDs eindeutig erhalten. Neue HTML/JS-Auslieferung und unveränderter Aufnahme-/Automatikzustand nach Dienstladen geprüft. Keine Geräteaktion.

## 0.9.26-dev · 2026-12-04

- Weboberfläche neu gegliedert und gestaltet: Navigation in Beobachten/Verwalten/Werkzeuge, ruhigere Hell-/Dunkelfarben, klarere Typografie, Karten und zweispaltige Formulare. Mobile Navigation als aufklappbares Menü mit Escape-/Fokusbehandlung und Sprunglink.
- Übersicht auf Messwerte und direkte Folgeaktionen konzentriert; Entwicklungsbeschreibung in Diagnose verschoben. Datenquelle/Provenienz nur auf passenden Datenseiten; kompakter sichtbarer Loggerstatus unterscheidet Empfang von Geräteaufnahme. Temperatur/Feuchte vor berechneten Zusatzwerten.
- Loggerseite priorisiert Empfang und Historiennachladen. Automatikstatus bleibt sichtbar; technische Details, Archive, seltene Geräteaktionen und Diagnoseprüfungen bei Bedarf aufklappbar. Offene Vorbereitungen und unbestätigte Geräteaktionen öffnen und markieren ihre Bereiche, ohne Bestätigungen vorwegzunehmen. Statistik-Phasenkennzahlen lesbarer gruppiert. Bestehende IDs, Formulare und Sicherheitsprüfungen erhalten.
- 45 bestehende Browserprüfpunkte sowie zwölf gezielte Gestaltungsprüfpunkte mit Hell/Dunkel, 390-Pixel-Menü, Fokus, Warnsichtbarkeit und fünf Screenshots bestanden. Nach visuellen Nachbesserungen und Hinweis-Markierung betroffene Browserprüfungen wiederholt; keine Python-Gesamtsuite. Vorhandener Webasset-/Favicon-MIME-Test bestanden. V0.9.26 geladen; neue HTML-Auslieferung, SVG/ICO-MIME, frischer Empfang, gestoppte Aufnahme und erhaltener Automatiktermin über nginx bestätigt. Keine Geräteaktion.

## 0.9.25-dev · 2026-12-04

- Unnötige wiederkehrende Leseversuche nach bestätigter Geräteantwort Status 3 bei frisch belegter inaktiver Aufnahme unterbinden. Kein genereller Lesestopp für gestoppte Logger: ohne diese konkrete Ablehnung bleibt reguläres Nachladen möglich. Bei aktivem Advertising gilt wieder der vorhandene Zeitplan. Kein automatischer Start und kein behaupteter Leerstand.
- Statusbyte typisiert von geprüfter Protokollantwort über Auftragsergebnis zur Automatik weiterreichen. Bestehende Fehlermeldungen, Zähler und Zustandsdateiformat erhalten; alter exakter Status-3-Fehler beim Laden erkannt. UI zeigt Wartegrund statt irreführendem Versuch-Countdown, früheren Fehler als „Letzter Abruf“ gekennzeichnet.
- 57 betroffene Python-Prüfungen und gezielte Status-Anzeigeprüfung bestanden. Die neue Statusweitergabe-Prüfung nach Korrektur ihres Leseauftrags gezielt erneut ausgeführt; keine Gesamtsuite wiederholt. V0.9.25 im freien Zeitfenster geladen, frischer Empfang und weiterhin gestoppte Aufnahme bestätigt. Wartezustand aktiv, kein neuer Abruf, Fehlerzähler und Termin erhalten. Keine Geräteeinstellung geändert.

## 0.9.24-dev · 2026-12-04

- Namensänderung am echten BT06 nach konkreter Nutzerfreigabe erfolgreich: frische Vorbereitung, vollständige Historie vor/nach bestätigtem Stopp jeweils 140 Werte dauerhaft gespeichert und unabhängig ohne Befund geprüft. Genau ein Namenssetter, Save und Finish jeweils positiv quittiert. Name und gestoppter Zustand final zurückgelesen, frisches Advertising ebenfalls gestoppt. Intervall 25 Minuten und übrige Parameter erhalten. Kein weiterer Start, Reset, Dienstneustart oder zusätzlicher Schreibtest. Rohbelege privat; Namenssetter damit real abgenommen, andere ungetestete Setter bleiben offen.

- Portables Linux-Quellpaket aus sauberem Commit ergänzt: freigegebene Quellen und lokale Assets/Lizenzen, Versions-/Commit-/Datei-Prüfsummenmanifest und Paket-SHA-256. Private/Runtime-Dateien, echte Konfiguration und Symlinks werden ausgeschlossen beziehungsweise bei erzwungener Versionierung abgewiesen. Atomare Ablage ohne Überschreiben. Drei gezielte Prüfungen für Ausschlüsse, Manifest, Wiederholbarkeit, schmutzigen Arbeitsstand und Links bestanden. Keine Laufzeitänderung und kein Dienstneustart; weiterhin Entwicklungsstand mit offenen Hardwarepunkten.

- Gemeinsamen Statistikbericht um die bestehende Feuchtephasenauswertung ergänzt: Feuchtestunden, längste Phase, Phasenanzahl und Anzahl mit Mindestdauer; explizite Kriterien, unbekannte Zeiten und optionale Oberflächenannahmen. Ein Durchlauf über Originalzeilen, keine vollständige Reihen-Kopie; Zuordnungsgrenzen und Lücken bleiben erhalten.
- Gespeicherte Hostereignisse separat im selben Logger-/Messstellenzeitraum zählen. Simulation und ungeprüfte Gerätezeit bleiben davon getrennt; fehlender Zeitraum oder unlesbares Ereignisprotokoll liefern unbekannt statt Null. Original-CSV unverändert; Kriterien und Exportabfrage getrennt gehalten. Kriterienänderungen verwerfen verspätete Antworten.
- 63 betroffene Python-Prüfungen (Statistik, Phasen, Messstellenwahl, API) und sieben gezielte Browserprüfpunkte bestanden. Den Test auf verspätete Antworten nach Beseitigung einer wartenden Promise im Testcode gezielt wiederholt. V0.9.24 geladen; echte Host-/Geräteberichte über nginx, frischer Empfang, aktive Aufzeichnung und erhaltener 30-Minuten-Termin bestätigt. Keine Gerätebefehle.

## 0.9.23-dev · 2026-12-04

- Messstellenfilter für Ereignistabelle und vollständigen CSV-Export ergänzt. Neue loggerbezogene Ereignisse speichern bekannte Zuordnung zur Host-Ereigniszeit; explizite alte Messstellenkennungen bleiben erhalten. Alte Einträge ohne Kennung werden nicht rückwirkend zugeordnet. Schema und Originaldateien unverändert.
- Auswahl mit aktuellen Messstellennamen, gespeicherte Kennung in Ereignistabelle, erneutes Laden nach Filteränderung. Filter greift vor dem Tabellenlimit und gilt unverändert für CSV. Historische Kennungen ohne aktuellen Katalogeintrag bleiben per API suchbar.
- 34 betroffene Python-Prüfungen (Ereignisse, Messstellen, Klimaereignisse, neue historische Filter-/API-Fälle) sowie sechs gezielte Browserprüfpunkte mit echtem CSV-Download und 390-Pixel-Ansicht bestanden. V0.9.23 im freien Zeitfenster geladen; Filter/CSV/Verlauf über nginx, frischer Empfang, laufende Aufzeichnung und erhaltener 30-Minuten-Termin bestätigt. Keine Gerätebefehle oder neuen Testereignisse im echten Bestand.

## 0.9.22-dev · 2026-12-04

- Gebündelte Linux-Softwareprüfung von Quellstand 41ce07f erfolgreich: 333 Python-Tests, 45 Browserprüfpunkte, keine JavaScript-Ausnahmen oder externen Anfragen. Anschließend echten Dienst rein lesend ohne Befund geprüft. Vollständigen P0-Abgleich ergänzt; zusätzliche Softwarelücken bei gemeinsamem Statistikbericht und Ereignis-Messstellenfilter ausdrücklich ausgewiesen. Keine vollständige V1.0-Freigabe, keine Geräteaktion oder Dienständerung.

- Portabilitätskorrektur im Anleitungsinstaller: `--root` wählt dieselbe separate Datenwurzel wie beim Weblogger. Ohne Option unverändertes Projektverzeichnis; relative Pfade ab aktuellem Arbeitsverzeichnis. Sechs gezielte Anleitungsprüfungen einschließlich echtem CLI-Aufruf mit Leerzeichen/relativem Ziel und fehlgeschlagenem Reimport bestanden. Nur CLI/Dokumentation geändert, laufender Dienst bleibt unverändert.

- Offene Gerätefähigkeiten statisch gegen beide vorhandenen Herstellerreferenzen abgeglichen. BT06-SetLogSetting schreibt nur Intervall und Einheit; zusätzliche Argumente beweisen keine Unterstützung von Startverzögerung oder Speicherverhalten. Zugangsschlüssel hat einen getrennten Befehlspfad, bleibt ungeprüft. Funkcode 0 weiterhin uneindeutig. Konkrete anonymisierte Herstellerfragen vorbereitet, nicht versandt. Keine Laufzeitänderung, zusätzliche BLE-Abfrage oder neuer Neustart.

- Manuellen Batteriewechsel-Vermerk für den bewusst ausgewählten Logger ergänzt. Ausdrückliche Checkboxbestätigung, Identitätsprüfung und gleicher Origin-/CSRF-Schutz; Benutzerquelle und Bestätigungszeit im Ereignisprotokoll/CSV. Nur frische identitätsgeprüfte Funkspannung mit Empfangszeit optional beigefügt. Keine erfundene Leergrenze, Prozentladung oder automatische Wechselerkennung.
- Doppelklick während des Speicherns gesperrt; Auswahlwechsel und jeder abgeschlossene Versuch löschen die Bestätigung. Unbestätigte Speicherung wird als Fehler gemeldet, Ereignisprotokoll vor Wiederholung prüfen. Keine historischen Wechsel automatisch nachgetragen, kein Gerätezugriff.
- 18 gezielte Python-Prüfungen für Ereignisse, Bestätigung/Identität/CSRF, Speicherungsausfall und bestehende Datenrouten sowie gezielte JavaScript-Bedienprüfung bestanden. V0.9.22 im freien Zeitfenster geladen, frischer Empfang und laufende Aufzeichnung bestätigt, nächster 30-Minuten-Termin erhalten. Echte UI-/Ereignistyp-/Historienabfrage über nginx erfolgreich; kein falsches Batterieereignis zu Testzwecken gespeichert.

## 0.9.21-dev · 2026-12-03

- Betriebsnachweis vom 04.12.: seit korrigierendem Dienststart 24 erfolgreiche geplante Abrufe ohne protokollierte Fehlerereignisse, 138 Werte, bisherige 108 unverändert. Aktuelle Archivkette vollständig ohne Befund (16 Stände/48 Dateien). Ein vorhandener kurzer GET-Prüflauf über nginx bestätigt Verlauf, Statistik und Original-CSV für 16.677 Hostzeilen. Konkrete Linux-Abnahmematrix ergänzt; offene Gerätefähigkeiten, Batterieereignisse und nicht geprüfte Plattformen bleiben ausdrücklich offen. Nur Beobachtung/Dokumentation, kein Dienstneustart oder Gerätebefehl.

- Regression aus V0.9.20 behoben: Die lokale Dokumentkennung in `do_GET` verdeckte die importierte Prüffunktion `identifier`. Dadurch brachen Diagramm-/Exportabfragen mit UnboundLocalError ab; nginx meldete einen nicht erreichbaren Weblogger trotz laufendem Dienst. Dokumentvariable in `manual_id` umbenannt.
- Vier bestehende gezielte API-Tests für Simulation, Hostempfänge, Gerätehistorie/Export und PDF bestanden. Korrektur im freien Zeitfenster geladen; echte Gerätehistorie mit 109 Werten und Hosthistorie durch nginx wieder HTTP 200, Liveempfang frisch, Anleitung verfügbar. Laufende Geräteaufzeichnung und nächster Automatiktermin erhalten. Keine Gerätebefehle und kein Hostneustart.

## 0.9.20-dev · 2026-12-03

- BT06-Herstelleranleitung V1.4 (Englisch) in der Loggeransicht: lokale PDF herunterladen, Dokumentstand/Sprache und Herstellerquelle anzeigen. Verfügbarkeit und fehlende lokale Datei verständlich ausgewiesen. Kein Hintergrundabruf und keine Veröffentlichung der PDF im Repository.
- Fester Dokumentkatalog und expliziter CLI-Import per Herstellerdownload oder lokaler Datei. Private atomare Ablage, 8-MiB-Grenze, PDF-Rahmenprüfung, registrierte Downloadroute ohne beliebige Pfade; application/pdf und nosniff.
- Sechs gezielte Datei-/API-Tests und Anzeigeprüfung mit/ohne lokale PDF bestanden. Offizielle Datei lokal installiert; Auslieferung durch nginx und Inhalt identisch geprüft. V0.9.20 im freien Zeitfenster geladen, frischer Empfang und laufende Aufzeichnung bestätigt, nächster Automatiktermin erhalten. Kein Hostneustart und keine Geräte-Schreibbefehle.
- Automatik über mehr als 26 Stunden beobachtet: 53 erfolgreiche geplante Abrufe, keine protokollierten Fehlversuche, Bestand 108 Werte. Ursprüngliches 44-Werte-Präfix identisch, vollständige aktuelle Archivkette ohne Befund. Belege bleiben privat; kein kontrollierter Stromausfalltest.

## 0.9.19-dev · 2026-12-02

- Speicheranzeige um den zuletzt geprüften Stand der gewählten Nachladebasis erweitert: Umfang, Anteil an der Hersteller-Nennkapazität und ursprünglicher Abfragezeitpunkt. Rechnerische Differenz zur Nennkapazität nur bei passendem Aufzeichnungsintervall; garantiert freie Restdauer bleibt null/unbekannt, Speicher-/Überschreibverhalten wird nicht geraten. Kein neuer Geräteabruf dafür.
- Fehlende/mehrdeutige Basis, ungültige Werte oder beschädigtes Archiv liefern keine Belegungsbehauptung. Fehler im optionalen Archivstand lassen die sonstigen Geräteeinstellungen weiterhin sichtbar. Originale, Geräteuhr und Aufzeichnungsintervalle unverändert.
- Elf gezielte Einstellungs-/API-Tests und gezielte Speicher-Anzeigeprüfung bestanden, JavaScript-Syntax geprüft. Bestehenden Loggerdienst im freien Zeitfenster selbst aktualisiert; neue Version, frischer Empfang, aktive Geräteaufzeichnung, erhaltene 30-Minuten-Automatik und unveränderter nächster Termin zurückgelesen. Echte API zeigt den gesicherten Umfang bei unbekannter tatsächlicher Restdauer; während des Abschlusses fälligen Abruf erfolgreich abgewartet (53 Werte), danach im freien Zeitfenster geladen. Kein Hostneustart und keine Geräte-Schreibbefehle.

## 0.9.18-dev · 2026-12-02

- Zeitplan am echten Gerät nachgewiesen: sieben automatische Durchläufe erfolgreich, Bestand 44 → 52. Bisheriges Originalpräfix unverändert; gesamte aktuelle Archivkette separat ohne Befund geprüft. Keine protokollierten Lese-/Wiederaufnahme-/Empfangs-/Speicherfehler im Beobachtungsfenster, Liveempfang frisch, Gerät zeichnet weiter auf.
- Zwischen den Läufen ist ein echter System-/Dienststart beobachtet; anschließend drei geplante Abrufe selbstständig erfolgreich. Gerätebindung und explizite Zykluswahl blieben erhalten. Aktueller Dienst aktiv, automatischer systemd-Neustartzähler 0. Das ist ein beobachteter Wiederanlauf, kein kontrollierter Stromausfalltest und kein durchgehend unterbrechungsfreier Langzeittest. Keine Software-/Geräteänderung oder neuer Neustart nötig.

- V0.9.18 läuft. Neue geprüfte 20-Werte-Basis ausdrücklich gewählt; echter einmaliger automatischer Lesepfad ohne Tasten erfolgreich: 24 neue Werte plus 16 bestätigte Überlappungswerte empfangen, 44 im Gesamtstand, range. Ursprüngliches 20-Werte-Präfix unverändert, separate Archivdiagnose ohne Befund, Auswahl folgt eindeutig dem neuen Stand. Keine Lese-/Wiederaufnahmefehler, frisches Advertising zeichnet weiterhin auf.
- Nutzer aktiviert anschließend ausdrücklich wiederkehrendes Nachladen alle 30 Minuten. Gerätebindung, Auswahl und Intervall dauerhaft gespeichert/zurückgelesen; nächster Versuch geplant, keine Speicherfehler. Erster tatsächlicher Zeitplanlauf und längerer Betrieb noch nicht nachgewiesen. Geräteaufzeichnung weiter 25 Minuten; keine Start-/Stop-/Uhr-/Save-Befehle in diesem Ablauf. Kein Dienstneustart erforderlich.

- Neue laufende Aufzeichnung vollständig rein lesend gesichert: 20/20 Werte im 1500-Sekunden-Raster, Archivdiagnose ohne Befund. Erster Gerätekalenderwert passt mit etwa drei Sekunden Abstand zum bestätigten Start bei programmierter deutscher Ortszeit; Getter-/Historienkorrelation separat erfolgreich. Keine alten Zeitzuordnungen geändert, keine neue UTC-Zuordnung behauptet.
- Echte Automatikvorbereitung zeigt mehrere erhaltene Aufzeichnungszyklen; bisherige automatische Basiswahl sperrt deshalb korrekt. Neue explizite Zyklusauswahl für Nachladen ergänzt, ohne Archive zu löschen oder zu verändern. Auswahl folgt ausschließlich eindeutigen exakten Präfixfortsetzungen; widersprüchliche Verzweigungen bleiben gesperrt. Zustand atomar als separater Metadatenindex gespeichert, Import-/Messdaten bleiben unverändert.
- Geschützte API und kleine Webauswahl mit Basisstatus ergänzt. Einmaliger Test nutzt den echten automatischen inkrementellen Lesepfad, aktiviert keinen Zeitplan und sendet keine Logger-Schreibbefehle. Historienautomatik bleibt ausgeschaltet.
- 30 gezielte Speicher-/Nachlade-/Automatik-/Auftrags-/API-Prüfungen bestanden; ergänzende Auswahl-Bedienprüfung und JavaScript-Syntax bestanden. Keine echte neue Auswahl gespeichert und kein automatischer Lesetest am Gerät ausgeführt. Aktivierung nach Dienstneustart, dann neuen Zyklus ausdrücklich auswählen und Lesetest ausführen.

## 0.9.17-dev · 2026-12-01

- Nutzer fordert neue Aufzeichnung ausdrücklich an. Echte frische Startvorbereitung mit exaktem Initialstatus und frischem inaktivem Advertising erfolgreich; bekannte Umfangsverweigerung mit akzeptiertem Verlust unbekannter Gerätedaten und geprüftem Altarchiv belegt. Genau ein START gesendet und quittiert; vollständiges Rücklesen bestätigt Status 16 und unverändertes 1500-Sekunden-Intervall. Journal recording, Prüfung über GATT; anschließender passiver Livecheck frisch und „zeichnet auf“, keine Wiederaufnahmefehler. Geräteuhr aktuell, keine zusätzlichen Setter/Save-/Stop-Befehle. Neue Historienbasis und automatische Nachladeprüfung bleiben offen. Kein Dienstneustart für diese Dokumentation nötig.

- Uhranzeige nutzt den zum ausgewählten Gerät gehörenden verifizierten Bericht: Gerätezeit als Stand der Abfrage plus letzte bestätigte Uhrkorrektur. Keine Aussage über Livefortschritt oder rückwirkende Historienzeitzuordnung. Fehlende, unklare, fremde oder zeitlich unpassende Berichte behalten die bisherige ungeprüfte Darstellung. Ausfall der zusätzlichen Uhrstatusabfrage verhindert nicht die Einstellungsanzeige.
- Exakten Initialstatus-Wächter für Uhr und Aufnahmestart gemeinsam verwenden. Startvorbereitung unterstützt jetzt den beobachteten Null-Detailstatus ausschließlich mit passender ausgewählter Identität/Firmware und höchstens 90 Sekunden altem inaktivem Advertising. Aktueller Umfangsschutz bleibt verbindlich; bekannte Umfangsverweigerung nur mit gesichertem Archiv und ausdrücklicher zusätzlicher Verlustbestätigung.
- Keine automatische Aufnahme: Vorbereitung bleibt rein lesend, Start verlangt eigenes Einmaltoken und ausdrückliche Bestätigung. Initialstatus nach Start-ACK bleibt pending; nur aktive Statusantwort oder verifizierter frischer Funkübergang beweist Aufnahme. Wiederholungen bleiben gesperrt.
- 32 gezielte Aufnahme-/Uhrtests bestanden; vier neue Startfälle für Initialstatus/Umfangsverweigerung/stale oder veränderte Belege/pending nach ACK. JavaScript-Syntax, gezielte Anzeigeprüfung und echter gespeicherter Uhrbericht ohne Gerätezugriff geprüft. Kein realer Start gesendet. Technische Gerätevorbereitung nach Dienstneustart offen.

## 0.9.16-dev · 2026-12-01

- Korrigierter vollständiger Uhrablauf am echten BT06 erfolgreich: frische Vorbereitung, Getterbasis 2000/Setterbasis 1980 geprüft, genau ein Uhrsetter, Save und Finish jeweils positiv quittiert. Vollständiges endgültiges Rücklesen bestätigt den Zielkalender der aktuellen deutschen Ortszeit; Journal verified, keine Lese-/Wiederaufnahmefehler. Initialstatus weiterhin separat gekennzeichnet, kein GATT-Stoppnachweis erfunden. Frischer Liveempfang meldet gestoppt; kein Aufzeichnungsstart. Alte 464 Werte bleiben archiviert, bisherige Historienzeitzuordnungen unverändert. Kein weiterer Neustart für diese Dokumentation nötig.

- Neuer echter V0.9.15-Versuch mit frischer Vorbereitung: Uhrsetter, Save und Finish jeweils positiv quittiert. Vor Save alte fortlaufende Uhr, danach Zielmonat/-tag/-uhrzeit übernommen, Jahresbyte jedoch um 20 kleiner als gesendet. Endprüfung korrekt uncertain, keine Wiederholung; Ausgangs-, Zwischen- und Endbelege gespeichert, Liveempfang ohne Wiederaufnahmefehler.
- Ursache eingegrenzt: Setter und Getter verwenden unterschiedliche Kalenderoffsets. Hersteller-SetDateTime kodiert Jahr minus 1980; das Gerät liefert den Kalendergetter gemäß unabhängigem Historienabgleich mit Basis 2000. Die bisherige Verwendung des Getteroffsets für den Setter war falsch. Neuer Encoder erlaubt ausschließlich die belegte Setterbasis 1980; Getterprüfung bleibt getrennt an den Archivbeleg gebunden. Plan/Journal ergänzen setter_year_base.
- Testantworten vom Sendepayload entkoppelt: unabhängige feste Referenzwerte für Schreibjahr und Getterjahr, explizite Zurückweisung des um 20 Jahre versetzten Rücklesejahrs. Alle 17 gezielten Uhrtests bestanden. Keine weiteren echten Schreibbefehle in diesem Versuch; neue vollständige Korrektur erst nach Neustart und frischer Vorbereitung.

## 0.9.15-dev · 2026-12-01

- Erster echter Uhrversuch mit V0.9.14: eine positive Setterquittung, vollständiges Rücklesen zeigt weiterhin den alten fortlaufenden Kalender. Journal korrekt uncertain, keine automatische Wiederholung und kein Save gesendet. Liveempfang ohne Wiederaufnahmefehler fortgesetzt; Originale gespeichert.
- Äußeren Hersteller-App-Ablauf zusätzlich ausgewertet: `BT06ConfigActivity$15.onSetDateTime` ruft nach erfolgreichem Setter bei unverändertem Zugangsschlüssel `SetSaveChanged` auf; dessen SDK-Callback sendet Finish. Dieser notwendige Speicherschritt fehlte im bisherigen Uhrpfad.
- Neuer manueller Ablauf: frische Vorbereitung, Uhrsetter, vollständiger Zwischenbeleg mit unveränderten Fremdfeldern und zulässigem Alt-/Zielkalender, danach genau einmal Save und Finish, anschließend endgültiges Rücklesen. Unerwarteter dritter Kalender, Hostzeitsprung oder Zustandssprung verhindern Save. Jede Fehlquittung stoppt ohne Wiederholung. Save kann Gerätehistorie löschen; vorhandene Bestätigungs-/Archivschutzregeln gelten weiterhin.
- Nach Commit wird die belegte Nullzusammenfassung akzeptiert, ohne einen gestoppten GATT-Zustand zu behaupten. Uhrbestätigung erfordert weiter passenden Zielkalender und alle übrigen Parameter; Webmeldung unterscheidet unbestätigten Aufzeichnungszustand.
- 17 gezielte Uhrtests einschließlich Reihenfolge, Altwert bis Save, finalem Zielwert, Nullzusammenfassung, Fehlern bei Setter/Save/Finish und unerwarteten Zwischenständen bestanden; JavaScript-Syntax geprüft. Neues vollständiges Verfahren noch nicht am echten Gerät ausgeführt. Aktivierung nach Dienstneustart; ursprüngliche Freigabe für Uhrkorrektur und möglichen Gerätehistorienverlust bleibt gültig.

## 0.9.14-dev · 2026-12-01

- Nach Batteriewechsel echten Initialzustand erfasst: exakt 30-Byte-Status 16000200 mit ausschließlich folgenden Nullbytes, Advertising gestoppt. Allgemeine Status-0-Schreibfreigabe bleibt gesperrt. Nur Uhrpfad akzeptiert diesen konkreten Beleg mit zusätzlich passendem, höchstens 90 Sekunden altem Advertising des ausgewählten Geräts; aktive/veraltete/fremde oder widersprüchliche Pakete sperren. Archiv- und Umfangsschutz unverändert.
- Herstellerreferenz behandelt nicht zugeordnete Detailcodes pauschal als Initialize. Die neue Ausnahme übernimmt diesen breiten Fallback ausdrücklich nicht; andere unbekannte Codes oder Nullstatusvarianten bleiben gesperrt.
- Einstellungs-Rohbelege auch vor einer möglicherweise sperrenden Zustandsprüfung speichern; Rücklesebeleg nach Uhrversuch auch vor dem Erfolgsabgleich sichern und im Journal referenzieren. Ein Initialstatus wird nicht als verifizierter GATT-Stopp ausgegeben; frisches inaktives Advertising separat kennzeichnen.
- 15 gezielte Uhrtests bestanden, darunter kompletter simulierter Initialstatusablauf, Sperren bei veraltetem/aktivem/fremdem Advertising und erhaltene Rohbelege bei Fehlprüfung. Gesicherten echten Status zusätzlich rein lesend mit frischem Advertising gegen neuen Wächter geprüft. Kein echter Uhrsetter gesendet; Dienstneustart zur Aktivierung nötig.

## 0.9.13-dev · 2026-11-30

- Unabhängiger Jahresabgleich aus demselben vollständigen Historienmitschnitt: Unix-Sekundenzähler gegen Kalendergetter bei aktiver Aufzeichnung. Am ausgewählten BT06 passt nur Basis 2000 (962 Sekunden nach letztem Wert bei 1500-Sekunden-Raster); Basis 1980 liegt rund 20 Jahre daneben. Dies belegt den Getterzusammenhang dieses Geräts, noch keinen erfolgreichen Setter oder eine UTC-Zuordnung alter Daten.
- Geschützter Uhrpfad als API ergänzt: ausgewählter BT06 2.05, geprüfter Vollarchivbeleg, eindeutig gestoppter Logger, frische Einstellungen und Historienprüfung, explizite Zustimmung zu nicht lesbarem Gerätebestand, zehn Minuten gültiges Einmaltoken. Frische synchronisierte Hostzeit in Europe/Berlin, keine freie Zeiteingabe und keine automatischen Wiederholungen. Acht-Byte-Kalenderlayout aus Herstellerreferenz; Jahresbasis aus unabhängigem Gerätebeleg. Kein Save/Finish/Start/Stop.
- Absicht und Rohbefehle dauerhaft vor dem Schreiben protokollieren; positive Quittung und anschließender Kalender-/Konfigurationsabgleich erforderlich. Mehrdeutige Ortszeit, Zeitumstellung, Hostzeitsprung, geänderter Bestand oder unklare Antwort blockieren bzw. bleiben ausdrücklich unbestätigt.
- 13 gezielte Uhrtests, zwei API-/CSRF-Prüfungen und drei bestehende Auftragsprüfungen bestanden; JavaScript-Syntax geprüft. Echte Uhränderung steht aus, Aufzeichnung weiterhin gestoppt. Neuer Dienststand muss erst geladen werden. Vollständige Web-Bedienung der Uhr folgt nach Hardwareprüfung; Auftragsmeldungen sind bereits verständlich eingebunden.

## 0.9.12-dev · 2026-11-30

- Nutzerfreigabe für Sendeintervall 30 → 1 Sekunde, möglichen Gerätehistorienverlust und gestoppte Aufzeichnung übernommen. Vorbereitungs- und Schreibablauf real erfolgreich; vor und nach dem Stopp jeweils vollständiger Bestand mit 464 Werten gesichert. Separater Archivcheck bestätigt Prüfsummen/Sequenzen/Umfänge ohne Befund. Sendeintervall nach Save/Finish bestätigt 1 Sekunde, Aufzeichnungsintervall unverändert 1500 Sekunden, Aufzeichnung per Status als App-Stopp bestätigt.
- Nach 30 Sekunden Wartezeit erster gezielter Einstellungsabruf ohne neues Tastensignal erfolgreich: 8/8 Antworten, keine Lese-/Wiederaufnahmefehler. Keine temporäre Hostfriständerung für diesen Versuch. Das ist noch keine automatische Historien- oder Dauerbetriebsabnahme; Automatik bleibt aus. Geräteuhr weiterhin nicht geändert, Korrektur ausdrücklich freigegeben, Firmwarekodierung noch zu klären.

- Zwei echte Versuche mit temporärer Hostfrist fehlgeschlagen; jeweils 20.000 → 60.000 → 20.000 ms mit bestätigter Rückstellung. Längeres Hostbudget ist keine bestätigte Lösung. Ein Mitschnitt enthält einen abgebrochenen HCI-Aufbau, der andere keinen Create-Connection-Befehl.
- Anschließend mit Tastensignal acht von acht Einstellungsabfragen erfolgreich gespeichert. Aktueller Bestand vollständig ausgelesen: 462 von 462 Werten, 25-Minuten-Raster, vollständiger Transfer und separate Archivprüfung ohne Befund; Hostempfang jeweils fehlerfrei wieder aufgenommen. Bisherige Originale erhalten.
- Zwei heutige Uhrantworten schreiten über rund 93 Minuten gleichmäßig mit der Hostzeit fort. Kalender bleibt versetzt und Jahresbasis ungeprüft; keine Uhrkorrektur oder Funkänderung. Hersteller-App behandelt Funkcode 2 als eingeschalteten Schalter; aktueller Code 0 wird weiterhin nicht als verifiziertes Long-Range-Aus interpretiert.

- Echte Verbindungsaufnahme ausgewertet: verbindbare Aussendungen etwa alle 30 Sekunden; Host bricht Verbindungsaufbau nach 21,354 Sekunden ab, nächstes Paket 8,645 Sekunden später. Management meldet Timeout, keine Einstellungsabfrage erreicht den Logger. Ursache noch nicht abschließend bewiesen.
- Einstellungsleser erhält 90 Sekunden Verbindungsbudget. Optionaler Diagnoseversuch verlängert ausschließlich die Host-LE-Verbindungsfrist vorübergehend auf mindestens 60 Sekunden, liest und protokolliert den Originalwert und stellt ihn geprüft wieder her. Ohne ausdrückliche Option kein Managementzugriff. Keine Logger-Setter; automatische Historienabfrage bleibt unverändert.
- Zehn isolierte Host-Management-Prüfungen und simulierte Aufnahmeabläufe einschließlich Rückstellung bestanden. Anschließende echte Auswertung siehe oben; V0.9.12 läuft nach Nutzerneustart.

## 0.9.11-dev · 2026-11-30

- Nutzerergänzung dauerhaft geplant: modellbezogene Bedienungsanleitungen später im Programm abrufbar, bevorzugt lokal/offline als PDF mit Dokumentstand und Herstellerquelle.
- Erste echte Funkaufnahme anhand Originalen bestätigt: ein verbindbares Paket ohne Tasten, 37 nach Signal; Legacy ADV_IND, keine Drops/Fragmente. Keine ausschließliche Tastenabhängigkeit der Advertising-Verbindbarkeit nachgewiesen; keine GATT-Aufbauereignisse im bisherigen Mitschnitt.
- Zusätzlicher begrenzter Diagnosehelfer zeichnet genau einen vorhandenen rein lesenden Einstellungsauftrag ohne Tasten mit passivem HCI-Monitor auf. Zwei gezielte simulierte Ablaufprüfungen bestanden; echte Ausführung steht aus. Keine neue Laufzeitversion oder Neustart erforderlich.

- V0.9.11 und echte anmeldefreie `/klima/`-Route bestätigt (200), übriger Dashboardzugang weiterhin geschützt (401).
- Passive HCI-Aufnahme und Offline-Auswertung für Verbindbarkeitsvergleich vor/nach Tastensignal vorbereitet. Zwölf gezielte Prüfungen einschließlich nativer Offline-Dekodierung und simuliertem Aufnahmeablauf bestanden. Keine Gerätebefehle, Root nur für den begrenzten Monitor; reale Aufnahme noch ausstehend, Agentenzugriff vom Betriebssystem verweigert. Kein neuer Dienstneustart erforderlich.

- Nutzerprioritäten übernommen: `/klima/` ohne Anmeldung, gesonderte authentifizierte Proxy-Abnahme entfällt; bisherige Geschwindigkeit vorerst ausreichend. Geräteuhr, Funkmodus und automatischer Historienzugriff erhalten Vorrang.
- nginx-Beispiel nimmt ausschließlich `/klima/` von geerbter Anmeldung aus. Isolierter nginx-Test bestätigt anonymen Weblogger, geschützten Nachbarpfad, CSRF und Upload-Limits; lokale Systeminstallation vorbereitet, noch nicht angewendet.
- Gerätezeitanzeige zeigt beide ungeprüften Jahreslesarten. Vier gezielte Anzeigeprüfungen bestanden; Referenzabgleich mit vorhandener Hersteller-App bestätigt 1980-Kodierung, Firmwarefrage bleibt offen.
- Acht neue reine Geräteabfragen nach Tastensignal erfolgreich: Aufzeichnung aktiv, 25 Minuten; anschließend einzelner Versuch ohne neue Taste nach 66 Sekunden im Timeout. Vorheriger Stand erhalten, Host-Wiederaufnahme ohne gemeldeten Fehler. Kein Uhr-/Funksetter, keine Historienänderung.

## 0.9.10-dev · 2026-11-30

- Begrenzte Leseprüfung am echten kleinen Hostbestand: 19 Runden über 90 Sekunden für Verlauf, Statistik und CSV, alle Originalpräfix-Vergleiche erfolgreich. Bestand 11.227 → 11.228 Werte; Empfangszähler stieg innerhalb einer Runde, Speicherung zwischen Runden. Eigener Loopback-Helfer mit Größen-/Zeitbudget ergänzt.
- Unvollständige Ressourcenbegleitmessung nicht gewertet; kurze ergänzende Abfragerunde mit verifiziertem Prozess und fehlerfreiem Dienst dokumentiert. Kein neuer Laufzeitcode oder Neustart erforderlich; echte Proxy-/Großbestands-/Dauerlastabnahme bleibt offen.

- Neuer begrenzter, rein lesender Beobachtungshelfer für Status/Empfänger und optional verifizierte Prozessressourcen. Künstliche JSON-/HTML-Antwortfälle geprüft. Echte 120-Sekunden-Beobachtung: 25 Proben ohne Fehler/Neustart, etwa 33,4 MiB RSS, +12 KiB RSS, 1,0 % eines CPU-Kerns. Dienstzähler +3 Aussendungen/+2 gespeicherte Werte, alle Proben frisch. Keine BLE-/Dienst-/Konfigurationsänderung; kein Dauerbetriebs- oder Lastnachweis.

- Nach Nutzerinstallation enthält die echte nginx-Konfiguration 9m; Weblogger V0.9.10 fehlerfrei erreichbar, anonymer Dashboardzugriff weiter 401. Authentifizierter echter Proxy-/Lasttest bleibt offen.
- Neuer isolierter Paralleltest: Diagramm, Statistik und CSV lesen denselben 100.000-Zeilen-Stand, während der Empfänger-Callback 70 zusätzliche Werte dauerhaft speichert. Laufende Antworten/Originalpräfix bytegenau, nächste Abfrage 100.070 Werte und vollständiger Export exakt. Alle 70 Speicherungen enden während aktiver CSV-Leser; kein Scanner oder echtes BLE. Keine neue Laufzeitversion oder Neustart erforderlich.

- Lokale Installationsnachbesserung: normale SSH-Sitzung muss keinen separaten `/etc`-Mount besitzen. Bereits beschreibbare Ziel-Mounts benötigen kein Remount; read-only Root-Mounts werden nicht automatisch verändert. Sechs simulierte Mount-Fälle geprüft, Systemdatei unverändert. V0.9.10 nach Nutzerneustart im Dienst bestätigt; nginx-Anpassung noch ausstehend.

- nginx-Beispiel erlaubt 9 MiB statt 16 KiB pro Anfrage, passend zur Einstellungsimport-Vorschau (8 MiB plus JSON-Hülle). Die Anwendung begrenzt andere Schreibendpunkte weiter auf 16 KiB.
- Verständliche Web-Zugangsfehler für HTML-Antworten bei Anmeldung, Upload-Limit, fehlendem Backend oder Timeout; konkrete JSON-Fehler der Anwendung bleiben erhalten. Unerwartete erfolgreiche HTML-Antworten erhalten ebenfalls einen verständlichen Hinweis.
- Zehn isolierte API-Antwortprüfungen bestanden. Eigener authentifizierter nginx samt temporärer App bestätigt: gültige 29.426-Byte-Importvorschau mit 16k abgewiesen (413), mit 9m erfolgreich (200); Login und Anwendungslimits bleiben wirksam, keine dauerhafte Änderung durch Vorschau.
- V0.9.9 im echten Dienst bestätigt, keine gemeldeten Ablagefehler. Echter Proxy verlangt ohne Anmeldung HTTP 401; authentifizierte Endgeräte-/Lastprüfung weiter offen. Bestehende Systemkonfiguration nutzt noch 16k; deren Korrektur ist lokal vorbereitet und noch nicht angewendet.

## 0.9.9-dev · 2026-11-30

- Verlauf zeigt beschriftete Luftfeuchtegrenzen und farbige Orientierungsbereiche. Ohne Messstellenfilter gelten Programm-Warn-/Kritikgrenze; mit Filter die aktuellen gespeicherten Luftfeuchte-/Hysteresekriterien der Messstelle. Keine historische Kriterienzuordnung und keine zeitlich bestätigte Warnphase aus Grafikpunkten.
- Kriterienrevision beim Verlaufsladen abgleichen, bei Bedarf aktualisieren; nicht passende/fehlende Kriterien ausblenden und benennen. Bereiche an manuelle Achsen begrenzen. Ein-/Ausblenden erhält Zoom und wird im Browser gespeichert; mobile Zeitbeschriftungen überlappen nicht mehr.
- Gezielter Headless-Browserablauf mit elf Bedien-/Integritätspunkten bestanden, mobile Diagrammansicht visuell geprüft und vorhandene Favicon-MIME-Typen bestätigt. Daten/CSV und manuelles Risikoformular bleiben unverändert. Aktivierung beim nächsten regulären Dienstneustart.

## 0.9.8-dev · 2026-11-30

- Temporäre CSV-Vorbereitung kodiert und prüft Daten blockweise mit zusätzlichem 64-KiB-Puffer. Vollständig flushen und Größe prüfen, bevor Downloadheader gesendet werden; bestehende Platzreserve, Limit und private Ablage bleiben erhalten.
- 50.000 künstliche Hostzeilen, je drei serielle Vergleichsläufe: CSV-Vorbereitung samt Prüfsumme im Median 1,3732 statt 1,4871 s (7,7 % kürzer), vollständige CSV-Signatur identisch. Kein neuer Million-Zeilen-/Gesamt-RAM-Nachweis für diese Änderung.
- Zehn gezielte Funktions-/API-Prüfungen bestanden, einschließlich mehrblockiger Unicode-CSV am Größenlimit und Fehler beim abschließenden Flush. Aktivierung beim nächsten regulären Dienstneustart.

## 0.9.7-dev · 2026-11-30

- Ergänzende HTTP-Abnahme mit einer Million künstlichen Hostzeilen: erstes Diagramm 43,967 s, Wiederholung etwa 1,2 s, vollständiger CSV-Transfer 39,768 s, Spitzen-RSS 67,64 MiB. Vollständige Diagramm-/CSV-Signaturen und CSV-Länge stimmen mit dem V0.9.5-Bericht überein.
- Messhelfer prüft Status jetzt über die gesamte Erstabfrage: 146 erfolgreiche Stichproben bis 43,781 s, maximal 432,469 ms Antwortzeit. Begrenzter Status-Timeout, kompakte Terminalausgabe; Kleinstmengenfall ebenfalls geprüft. Keine neue Programmversion oder Geräteänderung für diesen Prüfschritt.

- Gemeinsamer schlanker CSV-Leser für Host- und Simulationsdaten: Kopfzeile und Spaltenanzahl vor der Dictionary-Erzeugung prüfen, statt Zusatzverwaltung je Zeile. Streaming, Host-Lesestand, Fehlertexte und Originaldaten bleiben erhalten.
- Vergleich mit dem unveränderten V0.9.6-Leser, je drei Durchläufe mit 50.000 künstlichen Hostzeilen: Diagramm 14,2 %, Statistik 11,1 %, Feuchteauswertung 17,0 % und CSV-Vorbereitung 17,4 % kürzer. Vollständige Ergebnissignaturen identisch; kein neuer Million-Zeilen-/BLE-/Dauerlastnachweis.
- 41 betroffene Funktions-/API-Prüfungen bestanden, einschließlich zusätzlicher Integritätsfälle für gequotete mehrzeilige CSV-Texte, Leerzeilen sowie fehlende/falsche Kopfzeilen. Aktivierung gemeinsam mit V0.9.6 beim nächsten regulären Dienstneustart möglich.

## 0.9.6-dev · 2026-11-30

- CSV-Zeilenprüfung für Host- und Simulationsdaten vermeidet unnötige Generatoraufrufe. Gleiche Ablehnung fehlender/zusätzlicher Spalten, keine Änderung der Originale oder Ausgabeformate.
- Drei isolierte Vergleichsläufe je Ablauf mit 50.000 künstlichen Hostzeilen: Median für Diagramm, Statistik, Feuchteauswertung und CSV rund 3–7 % kürzer. Alle vier vollständigen Ergebnissignaturen identisch; kein neuer HTTP-/BLE-/Dauerlastnachweis. Reproduzierbarer Messhelfer und vier zusätzliche Integritätsprüfungen für beide Leser. 27 betroffene Prüfungen bestanden; der durch die Sandbox verdeckte Prozesstest wurde einzeln außerhalb der Sandbox bestätigt.
- V0.9.5 im laufenden Dienst bestätigt. V0.9.6 kann beim nächsten regulären Neustart aktiviert werden.

## 0.9.5-dev · 2026-11-28

- Host-CSV-Lesen hält die globale Schreibsperre nur noch zum Erfassen vollständiger Dateipräfixe. Lange Diagramm-/Statistik-/Exportleser lassen neue Hostwerte weiter speichern; diese erscheinen beim nächsten Abruf. Keine Kopie der gesamten CSV im RAM, keine Änderung von Originaldaten.
- Erfasste Größen und Dateiidentitäten begrenzen den Lesestand. Ersetzte/verkürzte Folgedateien und unvollständiger Dateischluss werden abgewiesen, keine automatische Reparatur. Gilt für den vorhandenen append-only-Schreiber, keine globale Dateisystemtransaktion gegenüber beliebigen externen Änderungen.
- Echter isolierter Loopback-HTTP-Lauf auf ext4 mit einer Million künstlichen Hostzeilen in 23 Monatsdateien: kalte Diagrammabfrage 53,055 s, identische Wiederholungen etwa 1,2 s. Zwei parallele identische Anfragen erzeugen nur einen Build. Acht frühe Statusstichproben während des laufenden Abrufs maximal 11,294 ms.
- Vollständiger nativer CSV-Download 153.888.554 Bytes in 49,004 s, erste Antwort nach 47,666 s Vorbereitung; SHA256/Länge stimmen mit den künstlichen Originalbytes überein. Worker-Spitzen-RSS über alle Phasen 67,6 MiB; warmer Cache, kein Proxy-/BLE-/Dauerlastnachweis.
- Vier neue Lesestand-/Parallelitätstests und 22 betroffene Empfangs-/Messstellen-/CSV-Prüfungen bestanden. Neuer HTTP-Messhelfer prüft echte Antworten und räumt nur seine eigenen temporären Dateien/Prozesse auf; Kleinstmengen-Zweig separat geprüft. V0.9.4 im echten Dienst bestätigt und nicht angehalten.

## 0.9.4-dev · 2026-11-28

- Begrenzter RAM-Cache für identische cachefähige Host-/Simulationsdiagramme: acht Antworten, höchstens 4 MiB fertige JSON-Bytes. Schlüssel enthält Quelle, exakte Abfrage, Messintervall und Messstellenrevision; Dateiliste, Metadaten und Inhalts-SHA256 werden abgeglichen. Kein Vertrauen allein in Dateizeitstempel.
- Neue/geänderte/gelöschte Dateien, Manifest- und Messstellenänderungen erzwingen Neuberechnung. Bei während der Berechnung verändertem/unprüfbarem Bestand keine Speicherung. Maximal 4.096 Dateien und 256 MiB Quellumfang für den Cacheabgleich, sonst reguläre ungecachte Berechnung. Keine Datenbank oder persistente Zweitablage.
- Cachefähige Aufbereitungen serialisiert; parallele identische stabile Abfragen nutzen dasselbe Ergebnis. Aktuelle gleitende Hostfenster umgehen den Cache, damit wechselnde Endzeiten keinen zusätzlichen Hashaufwand erzeugen. Gerätehistorien behalten die bisherige vollständige Archivprüfung pro Abruf. CSV/Statistik/Feuchteanalyse lesen weiter ihre Originalzeilen.
- Eine Million synthetische Zeilen: erste cachefähige Aufbereitung 39,739 s, drei unveränderte Wiederholungen etwa 0,758 s mit Inhaltsprüfung. 1.396 Punkte und identische normalisierte Ergebnis-Prüfsumme; ein Cacheeintrag 115,5 KiB. Isolierter Ein-Datei-Funktionsbenchmark, kein HTTP-/SSD-/Dauerlastnachweis.
- 19 gezielte Cache-/API-/Messstellenprüfungen bestanden; nach Nachschärfungen nur betroffene Prüfungen wiederholt. Keine Gesamt-/Browserstrecke bei unveränderter Oberfläche. V0.9.3 im echten Dienst bestätigt, keine Originaldaten-/Geräteänderung.

## 0.9.3-dev · 2026-11-28

- Unterbrochene Aufzeichnungsstarts werden wie Einstellungsaufträge in der Statusantwort ausdrücklich als unterbrochen gekennzeichnet, wenn kein Auftrag läuft. Hinweis zum erneuten Lesen statt automatischem Wiederholen; bestehende Journale bleiben unverändert. Kein neuer Gerätebefehl oder Recovery-Automatismus.
- Unerwarteten Prozessabbruch in temporärer Programmkopie geprüft: SIGKILL gibt die Instanzsperre frei, Neustart erhält bestätigte Einstellungen und Original-Historienbytes, startet keine unterbrochenen Geräteaktionen und baut keinen alten Warnzustand wieder auf.
- Abbruch einer atomaren Einstellungsdatei nach fsync vor rename geprüft: veröffentlichter Stand bleibt erhalten, nicht veröffentlichte Pending-Datei wird nicht übernommen. Versteckter unvollständiger Generatorstand bleibt außerhalb der angebotenen Testläufe; keine automatische Reparatur/Löschung.
- Sechs gezielte Prüfungen bestanden (zwei Status-, zwei Prozessabbruch- und zwei vorhandene Geräteablauf-Schutztests). V0.9.2 im echten Dienst bestätigt, für die Tests nicht angehalten. Stromausfall/Datenträgerfehler, echte abgebrochene BLE-Schreibvorgänge und längerer Dauerbetrieb weiterhin nicht abgenommen.

## 0.9.2-dev · 2026-11-27

- Portable Start-/Status-/Stop-Aufrufe unterstützen dasselbe separate Datenverzeichnis per --root; serve/generate akzeptieren die Option auch hinter dem Unterbefehl. Status-/Stop-Skripte reichen Argumente weiter. Tests verwenden eine temporäre Programmkopie und Pfade mit Leerzeichen.
- Private Prozesssperre mit PID, Linux-Startzeit, Programm-/Datenpfad und Betriebsart. Fehler beim Schreiben geben die Sperre sofort frei; symbolische Sperrdateien werden nicht verfolgt. Alte PID-only-Belege bleiben bei nachgewiesenem tatsächlichem Sperrbesitzer nutzbar.
- Status/Stop prüfen den tatsächlichen Kernel-Flock-Besitzer, den Skriptaufruf, Datenpfad und neuen Fingerabdruck. Stop nur für den nachgewiesenen Server per pidfd; gefälschte/stale Angaben, bloßes app.py in anderen Python-Argumenten und laufende Generator-CLI werden nicht signalisiert. Systemd-Hauptprozesse bleiben über systemctl zu verwalten; portable Kinder innerhalb einer anderen Service-Cgroup werden unterschieden.
- Bestehende Update-Vorprüfung erkennt sichtbare eigene Skriptinstanzen desselben Programmverzeichnisses auch mit anderen Datenverzeichnissen. Kein automatisches Update oder Stoppen des realen Dienstes; keine globale atomare Updatesperre.
- Sechs gezielte Betriebsprüfungen bestanden: geordnetes Stoppen/Wiederanlauf, Original-/Einstellungserhalt, doppelte Instanz, falsche PID/Startzeit/Pfade/Belegformate, zwei Datenwurzeln, Dienstzuordnung und Fehler-/Symlinkschutz. Nach den letzten Sperr-/Formatkorrekturen nur betroffene Prüfungen wiederholt. V0.9.1 im realen Dienst bestätigt; keine Logger-/Systemänderung.

## 0.9.1-dev · 2026-11-27

- CSV-Downloads werden vollständig in einer privaten, automatisch entfernten temporären Datei unter runtime vorbereitet und danach in 64-KiB-Blöcken übertragen. Original-/Auswahl-/Klima-/Zeitzuordnungs-/Messstellen- und Ereignis-CSV behalten ihre Bytes einschließlich UTF-8-BOM, Dateinamen, Schutzheader und genaue Content-Length.
- Kein HTTP-CSV-Erfolg vor abgeschlossener Vorbereitung. Bei Quelle-/Schreibfehler normale Fehlerantwort; nach Übertragungsbeginn keine angehängte Fehler-JSON, sondern Verbindungsabbruch mit unvollständiger angekündigter Länge. Quelldatenströme werden vor dem Transfer geschlossen, temporäre Daten auch bei Fehlern entfernt.
- Ein CSV-Download gleichzeitig, maximal 256 MiB je Datei, 64 MiB anfängliche Platzreserve mit laufender Nachprüfung, 30 Sekunden Socket-Inaktivitätslimit während der Übertragung. Größen-/Reservegrenzen schlagen vor dem Download fehl; vorhandene Daten bleiben unberührt. Kein zusätzlicher Dienst, keine persistente Exportablage.
- Eine Million Zeilen: Spitzen-RSS 294,9 → 19,8 MiB (93,3 % weniger), Vorbereitung/Lesetest 25,707 → 27,647 s. Dateilänge und CSV-Inhaltsprüfsumme identisch. Temporärer Benchmark auf tmpfs; kein SSD-/HTTP-Dauerlastnachweis und kein Nachweis entsprechend gesunkenen gesamten System-RAMs.
- Vier neue Vorbereitungstests und 20 gezielte Export-/API-Prüfungen sowie bestehender fokussierter Messstellen-Browserablauf bestanden. Nach Ergänzung von Transfer-Fehlergrenze/Timeout und Reserve-Nachführung jeweils betroffene Prüfungen wiederholt. V0.9.0 im Dienst bestätigt; keine System-/Geräteänderung.

## 0.9.0-dev · 2026-11-27

- Erste Ressourcen-/Performanceabnahme begonnen. Laufender V0.8.7-Dienst über zehn Sekunden ohne zusätzliche HTTP-Last beobachtet: etwa 33,2 MiB RSS, 0,9 % eines CPU-Kerns, drei Threads. Kein Dauerbetriebsnachweis.
- Diagramm intern auf kompakte Zahlenspalten umgestellt, globale Extrema in der ohnehin nötigen Verdichtung ermitteln. Originalwerte, Min/Max-Auswahl, abgeleitete Extremwerte, Daten-/Zuordnungsgrenzen und bisherige JSON-Darstellung der Modellgrenzen erhalten. Nicht endliche Rohwerte werden ausdrücklich abgewiesen.
- Eine Million synthetische CSV-Zeilen: Diagrammaufbereitung 41,237 → 36,923 s, Spitzen-RSS 309,6 → 57,2 MiB (81,5 % weniger RAM). Gleicher Eingabebestand und identische normalisierte Ergebnis-Prüfsumme mit 1.396 Grafikpunkten. Einzellauf mit warmem temporärem Dateibestand, keine HTTP-/BLE-/SMApi- oder Dauerlastmessung.
- Periodische Hauptaktualisierung im Browser serialisiert: keine zweite Runde bei noch laufender Antwort; Fehlerschutz gibt die Sperre wieder frei. Keine zusätzlichen Timer/Dienste.
- 33 betroffene bestehende Python-Prüfungen, zwölf Vergleiche mit der bisherigen Randfallausgabe und vier isolierte JS-Ablaufprüfungen bestanden; nach letzter Darstellungskorrektur die sechs Klimaprüfungen erneut bestanden. Keine Gesamt- oder Browserstrecke wiederholt. Details und verbleibende Engpässe unter docs/PERFORMANCE.md.

## 0.8.7-dev · 2026-11-27

- Manuelle Strukturdiagnose abgeschlossener synthetischer Testläufe: Manifest, CSV-Schema, Quellen-/Testkennzeichnung, Messstellen-/Datensatzkennung, UTC-Monatsablage, erwartetes Zeitraster einschließlich Szenario-Lücken und Zeilenanzahlen. Keine Neuerzeugung, Reparatur oder Geräteaktion.
- Grenze ausdrücklich sichtbar: Das bestehende Testdatenformat enthält keine Referenz-Prüfsummen. Die Strukturprüfung bestätigt keine unveränderten Klimawerte oder exakte Reproduktion privater Vorlagen.
- Neue Testlaufauswahl auf der Diagnoseseite; Prüfung nur auf Klick. Gemeinsame Auftragssperre, begrenzt auf 100 Dateien, 32 MiB, 250.000 Zeilen, 10.000 Verzeichniseinträge und etwa fünf Sekunden. Fehler, Teilprüfung und vollständige Strukturprüfung getrennt.
- Fünf Kerntests, ein API-Test und fokussierte mobile Browserprüfung bestanden. V0.8.6 im Dienst fehlerfrei bestätigt; keine echten Messdaten oder Geräteparameter verändert.

## 0.8.6-dev · 2026-11-27

- Manuelle Diagnose eines gespeicherten Loggerhistorienstands einschließlich benötigter Nachladebasis. Prüft CSV-/Rohbeleg-Prüfsummen, Sequenzen, Anzahlen, Inhaltskennungen und Kettentiefe über den vorhandenen Historienverifizierer. Keine Reparatur, Loggerverbindung, Uhrkorrektur oder Messdatenänderung.
- Begrenzter Vorabcheck: maximal 32 Kettenglieder, 100 Dateien, 32 MiB, 250.000 aufsummierte Zeilen-Prüfschritte und etwa fünf Sekunden. Symbolische Pfade und fehlerhafte Archive melden Fehler, belegte Ablage/erreichte Grenzen eine Teilprüfung. Gemeinsame Auftragssperre mit Empfangsdateidiagnose.
- Neue Auswahl und Ergebnisanzeige auf der Diagnoseseite, getrennt von der aktuellen Diagrammquelle. Prüfung nur auf Klick; kein zusätzlicher Hintergrundaufwand. Gerätezeit bleibt unabhängig vom Integritätsergebnis ungeprüft.
- Sechs neue Kerntests, ein API-Test und gezielte mobile Browserprüfung bestanden. Neuester gespeicherter DeskPi-Stand separat rein lesend ohne Befund geprüft. V0.8.5 im Dienst bestätigt; keine Geräteänderung. Batterieereignisse mangels belegter Warnschwelle weiterhin offen.

## 0.8.5-dev · 2026-11-27

- Automatische lokale Feuchteindikatoren für neu dauerhaft gespeicherte Host-Empfänge mit passender Messstellenzuordnung. Kriterien aus dem damaligen Zuordnungsstand: Luftfeuchte, optionale angenommene Oberflächenfeuchte/Kondensation, Mindestphasendauer und Hysterese. Keine Gerätealarme oder Schimmelwahrscheinlichkeit.
- Zustandswechsel aktiv/Freigabeschwelle unterschritten/unbekannt als Ereignis-CSV. Keine Wiederholung pro Paket; Warnereignisfehler blockieren die primäre Messwertspeicherung nicht und führen zu keinem automatischen Retry.
- Übersicht zeigt aktive, noch nicht qualifizierte und unbekannte Zustände sowie die Oberflächenannahme. Datenlücken, Pausen, Zuordnungs-/Intervalländerungen und rückwärts laufende Hostzeit unterbrechen die Beurteilung. Nach Neustart beginnt die Nachweisdauer neu; keine rückwirkenden Warnungen aus CSV/Simulation/Gerätezeit.
- 29 gezielte Python-Prüfungen (Warnlogik, Empfänger, Ereignisse, neue API-Antwort) und fokussierte Browserprüfung bestanden. Browser prüft synthetische Anzeigezustände; die Empfänger-/Speicherintegration ist separat mit Protokoll-Testvektoren geprüft. V0.8.4 im Dienst bestätigt, keine echten Zuordnungen oder Geräteänderungen.

## 0.8.4-dev · 2026-11-27

- Messstellenansicht über historische Loggerwechsel: Nach Messstellenwahl optional alle zugeordneten Logger zusammenführen. Diagramm, Statistik, Feuchteauswertung und CSV nutzen denselben zeitlich sortierten Originalbestand; Zuordnungsgrenzen bleiben Unterbrechungen. Keine Umzuordnung alter Zeilen oder Gerätehistorien.
- Zusammengeführter CSV ergänzt die verpflichtende Herkunftsspalte Logger, auch bei Spaltenauswahl. Bisherige einzelne Logger und deren Original-CSV bleiben unverändert. Konsistenter Messstellenstand pro Anfrage, laufende Zusammenführung mit höchstens 64 Quellen im Zeitraum und explizitem Freigeben der Leseströme.
- Sparsamere Prüfregel dauerhaft festgehalten. Acht betroffene Messstellen-/API-Tests, fünf Exporttests und gezielte Browserprüfung für Loggerwechsel, Statistik, Quellennachweis, gespeicherte Ansicht, mobile Breite und Filterwechsel bestanden. Kein erneuter Lauf der gesamten Python-Suite.
- V0.8.3 im Dienst fehlerfrei bestätigt; keine echten Zuordnungen oder Geräteänderungen.

## 0.8.3-dev · 2026-11-27

- Diagnose zeigt gemeinsame Konfigurationsablage, Revision und unbestätigte Schreibfehler sowie aktuelle/frühere Ereignis-Schreibfehler der Dienstsitzung.
- Neue manuelle, rein lesende Empfangs-CSV-Prüfung: Schema, Dateischluss, Zeilenstruktur, Hostzeitbasis/UTC-Monat, Zeitfolge, Datensatzkennungen und Temperatur-/Feuchtewerte. Kein Reparieren, Löschen oder BLE-Zugriff; Historienarchive und Simulation bleiben ausdrücklich außerhalb des Prüfumfangs.
- Aufwand begrenzt auf 100 Dateien, 32 MiB, 250.000 Zeilen, 10.000 Verzeichniseinträge und etwa fünf Sekunden. Gleichzeitige Aufträge blockieren; aktive Schreiber werden nicht abgewartet. Teilprüfungen, leere Bestände, Fehler und vollständig geprüfte Dateien getrennt anzeigen.
- 206 Tests und vollständige Chromium-Prüfung mit mobiler Diagnose bestanden. Bestehende Empfangsdatei auf dem DeskPi rein lesend ohne Befund geprüft. V0.8.2 im Dienst bestätigt; keine Geräteänderung.

## 0.8.2-dev · 2026-11-27

- Messstellenfilter im Klimaverlauf für echte Host-Empfänge innerhalb des gewählten Loggers. Dieselbe Auswahl gilt für Statistik, Feuchteauswertung, sichtbaren Ausschnitt und Original-/Auswahl-/Klima-CSV; Dateinamen tragen die stabile Messstellen-ID.
- Nur Originalzeilen mit gespeicherter Messstellen-ID und passendem damaligem Host-Zuordnungsintervall zählen. Keine rückwirkende Zuordnung alter Zeilen oder ungeprüfter Gerätezeit. Zuordnungsgrenzen bleiben auch bei Grafikverdichtung sichtbar und unterbrechen Zeitmittel/Feuchtephasen.
- Berichte zeigen stabile ID, Logger und ausdrücklich aktuellen Namen. Formular-Kriterien bleiben bewusst manuell; gespeicherte Ansichten unterscheiden Messstellen, überholte Berichte/Exporte werden bei Auswahlwechsel ungültig.
- Gesamtsuite 198 Tests und vollständige Chromium-Prüfung bestanden, einschließlich mobiler Messstellenwahl, Kurvenunterbrechung, Statistik, Original-CSV, Statistikexport und Filteraufhebung. V0.8.1 im Dienst fehlerfrei bestätigt. Keine reale Messstelle oder Geräteänderung.

## 0.8.1-dev · 2026-11-27

- Save Settings lädt Programmeinstellungen, Messstellen und Zuordnungshistorie als gemeinsame JSON-Datei herunter. Load Settings zeigt Änderungen vorab; erst Save Settings übernimmt sie. Alte Einstellungsdateien bleiben ladbar, Messstellen können beim Import abgewählt werden.
- Gemeinsame atomare Ablage unter config/application.json; vorhandene settings.json/sites.json werden beim ersten Speichern übernommen. Bestehende Zuordnungshistorie bleibt erhalten; importierte offene Intervalle enden am Dateistand und aktivieren keine Loggerbindung. Änderungen aktueller Messstellen gelten erst ab Übernahme.
- Vorschau mit einmaligem, zehn Minuten gültigem Token und Revisionsprüfung. Konflikte, ungültige Dateien und unbestätigte Schreibabschlüsse blockieren Änderungen; kein automatischer Wiederholungsversuch. Keine BLE-/Uhränderungen oder Aktivierung von Empfang/Autosync.
- Gesamtsuite 191 Tests bestanden; nach abschließenden Fehler-/Datenschutzkorrekturen alle 12 Konfigurations-Kerntests bestanden. Vollständige Chromium-Prüfung einschließlich Vorschau, Abbrechen, Einstellungen ohne Messstellen und bearbeitetem Import bestanden. V0.8.0 im Dienst bestätigt.

## 0.8.0-dev · 2026-11-27

- Messstellenverwaltung mit stabiler ID, Name, Raum, Beschreibung, individuellen Feuchte-/Dauerkriterien und optionaler Oberflächenannahme. Kriterien bewusst in die manuelle Auswertung übernehmbar; kein neuer automatischer Alarmdienst.
- Loggerzuordnung ab Hostzeit mit historisierten Intervallen und damaligen Angaben. Standort-/Loggerwechsel schließen alte Intervalle, Änderungen aktiver Messstellen versionieren Angaben/Kriterien ohne rückwirkende Umbenennung. Veraltete Entwürfe/Revisionen und rückwärts laufende Hostzeit blockieren Änderungen.
- Künftig gespeicherte Host-Empfänge tragen die stabile Messstellen-ID. Originalzeilen und ungeprüfte Gerätehistorien werden nicht rückwirkend geändert oder anhand ihres Datums geraten zugeordnet. Simulation bleibt getrennt.
- 179 Tests der Gesamtsuite sowie Browserprüfung bestanden. V0.7.2 im Dienst bestätigt. Gemeinsames Save/Load und messstellenbezogene Auswahl/Auswertung folgen; aktuelle Diagramme bleiben loggerbezogen.

## 0.7.2-dev · 2026-11-27

- Zusätzlicher Auswahl-CSV-Export mit Originalspalten und optional Taupunkt, absoluter Feuchte sowie Sättigungs-/Partialdruck. Originalauflösung; Standard-Originalexport bleibt bytegleich. Quellen-, Zeit-, Qualitäts- und Exportkennzeichnung sind Pflichtspalten.
- Berechnete Werte mit vier Nachkommastellen/Dezimalkomma und verpflichtendem Modell-/Statusfeld. Fehlende oder nicht vom Modell abgedeckte Ergebnisse bleiben leer; ungeprüfte Gerätezeit und getrennte zugeordnete Zeitfelder bleiben erhalten.
- Neue Exportseite für gewählten Zeitraum, sichtbaren Ausschnitt oder Statistikbericht. Vorbereitung bindet die Auswahl an Quelle/Logger/Zeitfenster; späte oder nicht passende Vorbereitungen werden verworfen. Downloadfehler bleiben in der Oberfläche, kein versehentlicher Wechsel zur Fehler-JSON.
- 5 Export- und 20 API-Tests sowie Browserprüfung bestanden. V0.7.1 läuft; erste echte Betriebsereignisse ohne Protokollfehler geprüft. Keine Geräteänderung.

## 0.7.1-dev · 2026-11-27

- Dauerhafte monatliche Ereignis-CSV unter data/events mit privater Ablage, Dateisperren und fsync. Dienststart/-ende, Hostempfang, aktuelle/veraltete Aussendungen, empfangener Aufzeichnungsstatus, Speichervollkennzeichnung, Empfangs-/CSV-Fehler und Auftragsergebnisse protokollieren. Keine nachträglich erfundenen Vorgänge.
- Neue Ereignisseite mit Hostzeit-, Logger-, Stufen- und Typfiltern. Begrenzte Anzeige bis 500 Einträge, vollständiger gefilterter CSV-Export. Echtbetrieb bleibt von der gewählten Messdaten-/Simulationsquelle getrennt.
- Wiederholte identische Empfangsfehler und unveränderte Advertising-Zustände nicht pro Paket protokollieren. Interne Empfangspausen erzeugen keinen falschen Verlust-/Gerätestoppnachweis. Unbestätigte Startaufträge bleiben Warnungen. Ereignisschreibfehler sind separat sichtbar und verhindern weder primäre Messwertspeicherung noch Auftragserholung; keine automatische Wiederholung von Aktionen.
- Gesamtsuite mit 163 Tests bestanden, zusätzlich neuer Test für unbestätigte Starts/fehlerhafte Ereignisablage und 11 Ereignistests separat bestanden; Browserprüfung einschließlich mobiler Ereignistabelle erfolgreich. V0.7.0 im Dienst bestätigt. Automatische Klima-/Batterieereignisse und erweiterte Exporte bleiben offen.

## 0.7.0-dev · 2026-11-27

- Grundstatistik aus Originalzeilen: Min/Max mit Zeitpunkt, Stichprobenmittel, zeitgewichtetes Mittel und Datenabdeckung für Temperatur, relative Feuchte, Taupunkt und absolute Feuchte. Fehlende Werte und Zeiten bleiben je Größe getrennt sichtbar. Keine Statistik aus verdichteten Grafikpunkten.
- Zeitmittel mit linearer Verbindung ausschließlich benachbarter gültiger Messpaare bis zum 1,5-fachen Messintervall; kein Brückenbau über Lücken und keine Extrapolation. Einzelwerte erhalten kein Zeitmittel. Laufende Aggregation ohne zusätzliche Messdatenkopie.
- Neue Statistikseite für gewählten Zeitraum oder sichtbaren Ausschnitt, Original-CSV exakt für den Bericht, mobile Tabelle und Schutz vor überholten Antworten. Kriterien und Gerätezeitwarnungen bleiben sichtbar.
- 7 Statistik- und 18 API-Tests sowie Browserprüfung bestanden. V0.6.1 im Dienst bestätigt. Ereignisprotokoll und erweiterte Exporte innerhalb V0.7 noch offen.

## 0.6.1-dev · 2026-11-27

- Zeitabhängige Feuchteindikatoren aus Originalzeilen: einstellbare Luft-/Oberflächenschwellen, Hysterese und Mindestphasendauer. Zeit ab Schwelle getrennt von Phasendauer einschließlich Hysterese. Lücken, ungültige Werte und unbelegte Bereichsränder zählen als unbekannt; keine Brücke über fehlende Zeit.
- Oberflächenmodell nur nach ausdrücklicher Auswahl: konstante Temperatur oder Differenz unter Lufttemperatur. Separater Bericht für Luft, angenommene Oberfläche und Kondensationsbedingung. Ohne Annahme keine Oberflächenbewertung. Keine Schimmelwahrscheinlichkeit oder pauschale Entwarnung.
- Gewählten Zeitraum oder sichtbaren Diagrammausschnitt auswerten; exakte Quellen-/Zeithinweise und Kennzeichnung veralteter Berichte. Kriterien gelten für die jeweilige Auswertung, kein automatischer Alarmdienst. Höchstens 100 Phasendetails je Kanal, Zähler berücksichtigen alle Phasen.
- 8 Algorithmus- und 17 API-Tests sowie Browserprüfung bestanden. Synthetische Laufzeitmessung dokumentiert; V0.6.0 im Dienst bestätigt. Keine Geräteänderungen oder neue Messdatenablage.

## 0.6.0-dev · 2026-11-27

- Taupunkt und absolute Feuchte aus gültigen Temperatur-/Feuchtepaaren berechnen. Dokumentiertes Magnus-Modell über Wasser mit Bereich −45 bis +60 °C; keine Extrapolation, fehlende Werte und 0 % rF ohne erfundenen Taupunkt. Originalmessdaten bleiben unverändert.
- Taupunktkurve im gemeinsamen °C-Diagramm, berechnete Werte in Live-/Testdatenkarten. Ableitung vor Verdichtung, Extrema sämtlicher Größen und Datenlücken erhalten; ursprüngliche dreispaltige Punktantwort bleibt kompatibel.
- Neue Seite Taupunkt/Feuchte mit Rechner für Sättigungs-/Partialdruck, absolute Feuchte, kritische Oberflächentemperaturen bei 70/80 % rF, angenommene Oberflächenfeuchte und Taupunktabstand. Herkunft übernommener Werte und manuelle Oberflächenannahme sichtbar; überholte Berechnungsantworten werden verworfen. Keine zeitabhängige Schimmelbewertung.
- 32 gezielte Python-Tests und Browserprüfung bestanden; Performance mit synthetischen Daten gemessen. V0.5.1 im Dienst bestätigt; keine Geräteänderungen.

## 0.5.1-dev · 2026-11-27

- Temperatur- und Feuchteachse unabhängig automatisch oder mit festen Grenzen darstellen. Fehlerhafte/unvollständige Grenzen verändern das Diagramm nicht; Standardachsen und Zoom lassen sich getrennt zurücksetzen.
- Diagrammansicht mit exaktem Zeitraum, Zoom, Achsen und Kurvenauswahl im Browser speichern/laden. Bis zu 20 Ansichten getrennt nach Quelle, Logger und Testlauf/Historienstand; keine Messdatenkopie. Laden stellt den gespeicherten Zeitraum wieder her und pausiert Live-Follow. Beschädigte Ansichten werden nicht angewendet, überholte Ladeaufträge übernehmen keinen Zoom.
- V0.5.0 im Dienst bestätigt. Keine Geräteänderungen und keine neue API.

## 0.5.0-dev · 2026-11-27

- Diagrammbedienung: Zeiträume 1/6/12/24/48 Stunden, 7/14/30/90/180/365 Tage und alles; Monatsnäherungen ausdrücklich als solche beschriftet. Vorherigen/nächsten sichtbaren Zeitraum laden, auch in Bereichen ohne Messwerte. Gerätezeit weiterhin als ungeprüften Kalender behandeln.
- Eigener CSV-Export des sichtbaren Zoomfensters in Originalauflösung. Export des gewählten Gesamtzeitraums bleibt separat verfügbar; keine Änderung an Originaldaten oder Zeitzuordnungen.
- Vollbild umfasst Diagramm und Bedienelemente; Zeitraum bleibt sichtbar. Exakte Zeitpunkte beim Blättern auch während der herbstlichen Zeitumstellung erhalten. Eingaben nach manueller Bearbeitung wieder als freie Ortszeit behandeln.
- V0.4.8 im Dienst bestätigt; keine Gerätewerte verändert. Weitere V0.5-Punkte wie manuelle Achsengrenzen und persistente Ansichten bleiben offen.

## 0.4.8-dev · 2026-11-27

- Unter-/Obergrenzen und Aktivierung für Temperatur- und Feuchtealarme als Entwurf, Vorschau und geschützte Geräteänderung ergänzt. Originale Alarmtypen und Verzögerungen bleiben bytegenau erhalten; unbekannte Formate blockieren. Grenzen in exakten 0,1-Schritten, untere Grenze kleiner als obere.
- Temperaturalarm vorerst ausschließlich bei unverändertem °C-Modus: keine ungeprüfte Umrechnung und kein gleichzeitiger Wechsel auf °F. Feuchtealarm unabhängig davon. Vollständige Historienprüfung, Bestätigung, Stopp, Save/Abschluss und striktes Rücklesen weiterhin erforderlich. Kein realer Alarmwert verändert.

## 0.4.7-dev · 2026-11-22

- Temperatureinheit °C/°F als Entwurf, Vorschau und geschützte Geräteänderung ergänzt. Einheit und Intervall teilen den belegten 15-Byte-Aufzeichnungsblock; unveränderte Felder bleiben erhalten, unbekannte Zusatzfelder sperren das Schreiben. Gemeinsame Änderungen erzeugen nur einen Setter.
- Bestehender Schutzablauf bleibt erhalten: vollständige Historie in bisheriger Einheit vor/nach Stopp prüfen und speichern, Bestätigung, Save/Abschluss, striktes Rücklesen. Kein automatischer Neustart. Keine reale Einheitenänderung ausgeführt; laufender Logger unverändert.

## 0.4.6-dev · 2026-11-22

- Ausdrückliche Ausnahme für den bestätigten Neustart bei unbekanntem Gerätebestand: nur Initialzustand, exakt belegte negative Umfangsantwort und geprüfte vollständige Alt-CSV. Zusatzbestätigung des möglichen Verlusts noch nicht ausgelesener Werte erforderlich. Bestand bleibt unbekannt; Status 3 wird weiterhin nicht als leer interpretiert. Genau ein Start, keine automatische Wiederholung. Real ausgeführt: genau ein Start mit positiver Antwort, unverändertes Intervall anschließend zurückgelesen, Aufzeichnung durch GATT-Status 16 bestätigt. Archivierte Originalhistorie erhalten.
- Rechnerische Speicherdauer aus Herstellerkapazität 32.000 Werte und ausgelesenem Intervall anzeigen: bei 25 Minuten etwa 556 Tage. Tatsächlich freie Restdauer bleibt unbekannt.
- Geräteuhr bleibt vorerst unverändert: Jahreskodierung des Schreibbefehls noch nicht für diese Firmware belegt.

## 0.4.5-dev · 2026-11-22

- Historienumfang jetzt wie im Hersteller-SDK unmittelbar nach einer Statusabfrage lesen. Geänderter Status blockiert Start. Ob dies die reale Ablehnung behebt, ist noch offen; Status 3 bleibt Fehler und kein Leerstandsbeleg.
- Abgewiesene/ungültige Umfangsantworten inklusive vorangehendem Status nun dauerhaft als separate Diagnose-CSV/JSON sichern. Kein zusätzlicher Messdatenbestand, keine Startfreigabe durch Diagnosebelege.
- 28 gezielte Tests bestanden (Aufzeichnungs- und Konfigurationsablauf); keine erneute vollständige Browserprüfung, da Oberfläche unverändert. Hardwareprüfung der neuen Reihenfolge steht aus.

## 0.4.4-dev · 2026-11-22

- Aufzeichnungsstart mit eigener lesender Vorbereitung, zwei Bestätigungen und einmaligem, gerätegebundenem Zehn-Minuten-Token. Vorhandene Historie vollständig sichern; leeren Speicher ausschließlich durch vollständige zehnbyteige Nullmetadaten belegen, keine erfundenen Messwert-CSV. Statusnullen allein genügen nicht.
- Vor Start Einstellungen, Identität, Zustand und Umfang erneut prüfen und Belege dauerhaft speichern. Genau ein belegter Startbefehl, keine Parameter-/Uhränderung, kein Save/Reset. Aktive Aufnahme nur durch Status 16 oder frischen Advertising-Übergang nach Start bestätigen; ACK allein bleibt unbestätigt. Bei unklarer Antwort ausschließlich lesend nachprüfen, keine Wiederholung.
- 119 Tests und Browserprüfung bestanden. Dienst aktiviert; erster Leseversuch Timeout, zweiter verbindet erfolgreich, erhält auf Historienumfang Status 3. Kein Leerstandsbeleg, keine Vorbereitung freigegeben, kein Startbefehl. Hostempfang wieder frisch; Interpretation von Status 3 offen.

## 0.4.3-dev · 2026-11-21

- Reale Parameteränderung nach erneuter vollständiger Historienprüfung: Setter, Save und Abschluss jeweils mit Status 1 bestätigt; anschließende neue Leseverbindung zeigt gewünschten Aufzeichnungswert bei unveränderten übrigen Parametern. Kein Reset oder Aufzeichnungsstart. Advertising meldet initialisiert; bisherige Original-CSV bleiben erhalten.
- Ursache der verbleibenden Fehlermeldung: nach Save liefert `4C01` acht Nullbytes statt des bisherigen 30-Byte-Status. Neues, eng begrenztes Antwortformat als „keine Aufzeichnungsdetails“ erkannt; weder Aufnahme, Stopp noch leere Historie daraus abgeleitet. Parameterprüfung separat vom Aufnahmezustand. Finale Originalantworten werden vor inhaltlicher Prüfung gespeichert.
- Rein lesende Nachprüfung unklarer Aufträge: vollständige positive Setter-/Save-/Abschlussbelege und geprüfte Historienreferenzen Pflicht, Zielwerte strikt prüfen, niemals Schreibbefehle wiederholen. Bereits vorhandener originaler Lesebeleg nach Abschluss kann ohne neue Bluetooth-Kommunikation verwendet werden; sonst neuer Leseauftrag. Ergebnis `parameters_verified` bei fehlenden Statusdetails ausdrücklich vom bestätigten Stopp unterschieden. Alte abgeleitete Statuszusammenfassungen werden nur nach Originalprüfung im Speicher aktualisiert, ohne Originaldateien umzuschreiben.
- 110 Python-Tests und Browserprüfung einschließlich alter Zusammenfassungen, unbekannter Statusvarianten, fehlender ACKs, beschädigter Belege, altem Zielwert und Nachprüfung ohne weitere BLE-Anfrage. V0.4.3 im Dienst aktiviert und Nachprüfung mit echten Originalbelegen bestätigt: keine weiteren BLE-Anfragen, Schreib-CSV unverändert, Liveempfang wieder frisch. Vollständige V0.4, Aufzeichnungsstart, Reset und zuverlässiger unbeaufsichtigter Zugriff bleiben offen.

## 0.4.2-dev · 2026-11-21

- Erste integrierte Gerätevorbereitung erfolgreich: vollständige Historie und alle acht unterstützten Einstellungsabfragen dauerhaft geprüft gespeichert, Hostempfang wieder aufgenommen. Nach konkreter Nutzerbestätigung bestätigte der BT06 App-Stopp und Aufzeichnungs-Setter. Zweite vollständige Historie nach Stopp ebenfalls gesichert. Zwischenprüfung brach anschließend vor Save/Abschluss ab. Erneutes reines Auslesen: bisheriger Intervallwert, App-Stopp, keine Historienlöschung.
- Die Vor-Save-Prüfung verlangte bereits den endgültigen Zielwert. Korrigiert: nur bei konkret geänderten Blöcken sind vor Commit exakt Ausgangs- oder Zielblock erlaubt; jeder dritte Wert und jede Abweichung ungeänderter Felder blockieren Save. Nach Commit bleibt ausschließlich der Zielwert zulässig. Getrennte Protokollierung der Sichtbarkeit vor Commit; Zwischenbeleg auch bei Abweichung dauerhaft erhalten, ebenso Stoppbeleg vor zweiter Vollauslesung.
- 103 Python-Tests einschließlich verzögert sichtbarer Setter, unverändertem Wert trotz Save-ACK, unzulässigem Zwischenwert und bereits gestopptem Gerät; Browserprüfung. Korrigierter Save-Ablauf noch nicht am realen Gerät abgenommen. Keine automatische Wiederholung, kein Start und kein Reset. Aktivierung der Korrektur erfordert Dienstneustart.

## 0.4.1-dev · 2026-11-21

- Kontrollierter, expliziter Schreibablauf für Name, gemeinsame Funkparameter und Aufzeichnungsintervall vorbereitet. Getrennte Geräte-/Historienvorbereitung und Bestätigung; einmalige, zehn Minuten gültige Vorbereitung an Identität/Firmware/Adapter und aktuellen Einstellungsbeleg gebunden. Keine generische Byte-, Reset-, Unlock-, Uhr- oder Start-Route.
- Vor jedem Schreibauftrag aktuelle Einstellungen vergleichen und gesamte Historie dauerhaft prüfen/speichern. Bei laufender Aufzeichnung erst danach explizit bestätigter Stopp; anschließend nochmals gesamte Historie sichern. Unbekannte Nichtnullfelder im Aufzeichnungsblock sperren Änderungen; keine SDK-Null-Defaults. Zwischenprüfung vor Commit, danach Rücklesen aller Einstellungen und Prüfung unveränderter Gegenwerte. Aufzeichnung bleibt gestoppt.
- Herstellerreferenz auf verketteten Abschluss nach Save geprüft; Stop-, Set-, Save- und Abschlusssequenzen unabhängig implementiert. Dauerhafter CSV-/JSON-Auftragsbeleg vor jedem möglicherweise wirksamen Befehl; unklare Ergebnisse ohne automatische Wiederholung oder Rollback. Vorbereitungen werden nach Neustart nicht wiederaufgenommen. Gemeinsame BLE-Sperre, bisheriger Hostempfang nach jedem Ausgang wiederhergestellt.
- 99 Python-Tests und Browserprüfung bestanden: simulierter vollständiger Ablauf, Fehler vor/nach Stopp, negative/unklare Antworten, Schreib-/Rücklesefehler, einmalige Bestätigung, Ablauf/Ersetzung/Neustart, CSRF/Sperre, zwei Bestätigungen und Entwurfsänderung. **Noch kein realer Geräteschreibtest**, Dienstaktivierung erforderlich. Vollständige V0.4-Konfiguration und unbeaufsichtigter Zugriff weiterhin offen.

## 0.4.0-dev · 2026-11-21

- Änderungsvorschau für Gerätename, Sendeintervall und Sendeleistung mit strengem Wertevergleich und Bezug auf den aktuellen Originalbeleg. Erhält ungespeicherte Eingaben bei neuer Auslesung; veraltete Entwürfe und unbekannte Funk-Gegenwerte blockiert. Keine Gerätebefehle, keine Schreibfreigabe; Warnung vor möglichem Historienverlust und notwendige Vollauslesung/Bestätigung/Rücklesen sichtbar. 88 Python-Tests bestanden.
- Fortschritt, Tastensignal und Fehler eines Einstellungs-Leseauftrags direkt bei den Geräteeinstellungen angezeigt. Fehlgeschlagene Aufträge ausdrücklich ohne neuen Stand; bisherige Werte bleiben sichtbar. Installierter Leseweg mit acht erfolgreichen Geräteabfragen und neuem dauerhaftem Stand geprüft.
- Erste lesende Geräteeinstellungsansicht: belegte Name-/Zeit-/Status-/Aufzeichnungs-/Funk-/Alarmabfragen, neue Anzeige, verifizierter CSV-Rohbeleg und JSON-Zusammenfassung. Kein Setter, Speichern am Logger, Start/Stop oder Uhränderung.
- Neue Abfragen am realen BT06 erfolgreich; unbekannter Funkmoduscode wird ausdrücklich nicht als Long-Range-Zustand interpretiert. Weitere SDK-Parameter bleiben unbekannt statt auf Standardwerte gesetzt.
- BlueZ-Cacheverlust nach Stop der Suche durch erneute Auswahl mit Adresse, Gerätekennung und Firmware abgedeckt. Automatisches Verbindungsfenster für vorhandene Einträge auf 35 Sekunden erweitert, um ein 30-Sekunden-Sendeintervall zu berücksichtigen; nach frischer Suche kurzes Fenster.
- Verbindung mit nur kurzem STOP erfolgreich. Längerer Versuch ganz ohne Tastenaktion weiterhin Timeout; Automatik bleibt aus und wird nicht als zuverlässig abgenommen dargestellt.
- 82 automatisierte Tests und synthetische Browserprüfung erfolgreich; gespeicherte Originale zusätzlich nur lesend geprüft. Lese-UI/API im installierten Dienst bestätigt; die verbesserte lokale Fehler-/Fortschrittsanzeige erfordert einen weiteren Dienstneustart. Kontrollierte Schreibfunktionen bleiben offen.

## 0.3.2-dev · 2026-11-21

- Optionale automatische Nachladeversuche innerhalb des bestehenden Prozesses: standardmäßig aus, explizite Gerätebindung, 15–1440 Minuten Intervall, frischer Liveempfang erforderlich, kein automatischer Vollabruf. Begrenzte Verbindungsdauer, längere Wartezeiten bei Fehlern und dauerhafter Versuchszustand.
- Neue Messungen platzsparend als CSV-Fortsetzung gespeichert, vollständiger Zwischenstand spätestens nach 32 Schritten. Manifestversion 2, vorhandene Version 1 weiter lesbar. Keine Änderung alter Originaldateien.
- Ausdrücklich bestätigte historische Zeitzone pro Datenstand; zusätzlicher CSV-Export mit abgeleiteten Kalenderzeiten und Offset, Originalzeitstempel unverändert. Datum bleibt ungeprüft, spätere Werte werden nicht ungefragt zugeordnet; problematische Zeitumstellungsstunden blockiert.
- Gesamte Automatik einschließlich Wiederaufnahme und Speicherschutz synthetisch geprüft. Hardwareversuch ohne Tastendruck im aktuellen BT06-Modus: Timeout, keine Historienänderung, Hostempfang wieder gestartet. Automatik bleibt aus; unbeaufsichtigtes Auslesen nicht als erfolgreich behauptet.
- Neue UI/API erfordert Dienstneustart. Der bestätigte historische Zeitbezug ist separat hinterlegt; tatsächliche Geräteuhrkorrelation und geeigneter Verbindungsmodus bleiben offen.

## 0.3.1-dev · 2026-11-21

- Zeitbereichsabfrage am realen BT06 mit bekannten Rohwerten verifiziert und als begrenzter, reiner Lesepfad implementiert. „Neue Werte nachladen“ prüft 16 gespeicherte Vergleichswerte sowie Zähler und Grenzen, bevor neue Messungen übernommen werden. Keine Loggeränderungen.
- Exakte Rohdatenfortsetzungen werden als gemeinsamer Verlauf angeboten; abweichende Reihen bleiben getrennt, frühere Einzelstände bleiben erreichbar. Regenerierbarer Index im Arbeitsspeicher, keine Datenbank und kein zusätzlicher Dienst.
- Herkunft unterscheidet Vollauslesung und aus Basis plus Bereich fortgesetzten Stand. Ein Nachladebereich gilt ausdrücklich nicht als frischer Vollständigkeitsnachweis des gesamten Gerätespeichers. Gerätezeit bleibt ungeprüft.
- Neuer Nachladepfad mit realem BT06 erfolgreich geprüft: Vergleichswerte stimmen, neue Messungen übernommen, frühere Werte unverändert und Liveempfang wieder gestartet. 56 automatisierte Tests und synthetische Browserprüfung bestanden; fortgesetzter Originalverlauf nur lesend geprüft.
- Aktivierung der neuen UI/API erfordert noch Dienstneustart. Automatischer Sync, tatsächlicher UTC-Offset und uneindeutige/verschobene Historien bleiben offen.

## 0.3.0-dev · 2026-11-21

- Auf DeskPi aktiviert und manuelle integrierte BLE-/API-Strecke am realen BT06 erfolgreich geprüft: erwartete und empfangene Anzahl gleich, CSV-Prüfsummen und Originalexport stimmen; bisherige Werte unverändert enthalten, zusätzliche Messungen im konfigurierten Intervall. Liveempfang anschließend wieder aktuell, kein Sync-/Wiederaufnahmefehler.

- Vollständige Historien als unveränderliche Monats-CSV-Stände; Veröffentlichung erst nach CSV-/Manifest-fsync und atomarer Umbenennung. Inhaltskennung verhindert identische Kopien auch nach Neustart. Veränderte/überlappende Stände bleiben ausdrücklich getrennt; keine geratenen stabilen Geräteindizes.
- Manuelles lesendes GATT-Sync mit Fortschritt, begrenztem Empfang, gemeinsamer Adaptersperre, Abbruch beim Beenden und Wiederaufnahme des vorher aktivierten Hostempfangs. Keine automatische Kopplung oder Loggeränderung.
- Datenquelle Loggerhistorie mit Gerätezeitachse, freier Kalenderauswahl, Historienstandwahl und Original-CSV. UTC-Zeitstempel bleiben bei ungeprüfter Zeitbasis leer; Original-Gerätesekunden bleiben erhalten. Rückwärts laufende Gerätezeit blockiert eine irreführende Kurve, Originalexport bleibt möglich.
- Offline-Capture-Import und reproduzierbarer Historien-Performancecheck. Original-Capture erfolgreich importiert und wiederholt ohne Kopie geprüft; echte Historienansicht nur lesend geprüft.
- 49 automatisierte Tests bestanden; synthetische Browserprüfung einschließlich Historie, Export und mobiler Ansicht erfolgreich. Die anschließende Geräteprüfung im installierten Dienst war erfolgreich (siehe oben). Automatischer Sync, inkrementelles Nachladen und UTC-Zuordnung noch offen.

### Vorangegangene Protokollprüfung

- Reale GATT-Verbindung ohne Pairing, reine Geräte-/Uhrzeit-/Statusabfragen und vollständiger Historientransfer geprüft. Private Roh- und dekodierte CSV bleiben außerhalb des Repositorys. Noch kein produktiver Historienimport oder automatischer Sync.
- Unabhängiger, begrenzter Historienparser für Rahmenfragmentierung, vollständige und kompakte Messwerte, Anzahl-/Ende-/Rahmenzählerprüfung. Fehler sperren die Vollständigkeitsbestätigung; Gerätezeiten erhalten keinen erfundenen UTC-Offset. Jahresbasis der Kalenderantwort muss ausdrücklich festgelegt werden.
- BlueZ-Scans fordern wiederholte identische Advertising-Meldungen an, damit unveränderte Messwerte nicht durch Bleaks Duplicate-Filter als ausgefallener Empfang erscheinen. CSV-Speicherabstand bleibt bestehen. Laufender V0.2-Dienst noch nicht aktualisiert.
- 37 automatisierte Tests bestanden, einschließlich abgeschnittener/fehlerhafter Historien, Zeitkontext, Überlauf, wiederholter Zeitstempel und abgewiesener Leseantworten.

## 0.2.0 · 2026-11-21

- Auf dem headless DeskPi aktiviert: realer BT06-Empfang und wiederholte CSV-Speicherung im Dienst, tatsächliche Browseransicht samt Verlauf/Export geprüft. 28 automatisierte Tests bestanden.

- Lesender BT06-Advertising-Decoder für das belegte Firmwareformat 2.05; Temperatur, Feuchte, Spannung, RSSI und Status. Keine Gerätebefehle oder Kopplung für den Liveempfang.
- Eigene Datenquelle für echte Empfänge, monatliche CSV-Dateien mit Host-Zeitbasis, wählbarer Speicherabstand, sichtbare Datenalter-/Schreibfehler, Start/Pause und Wiederaufnahme nach Neustart.
- Gemeinsame Adaptersperre verhindert parallelen Liveempfang und Diagnose. Unbekannte Firmware/Identitäten werden abgewiesen.
- Diagramme/Export wechseln zwischen echten Empfängen und Simulation; manueller Zoom pausiert die Liveaktualisierung. UI und API bleiben während Updates bis zum Prozessneustart zusammen.
- Taupunkt und Klimaberechnungen bleiben gemäß Benutzerkorrektur bei V0.6. Historienimport bleibt V0.3 und benötigt eine funktionierende GATT-Verbindung.

## 0.1.0 · 2026-11-21

- Headless-Betrieb: mehrere ausdrücklich freigegebene Proxy-Adressen und systemd-Beispiel. Auf dem DeskPi unter `/klima/` hinter dem vorhandenen Login mit Dashboard-Kachel eingerichtet; Start nach Neustart als normaler Benutzer. Host- und Sandbox-Mountansichten müssen bei der Installation unterschieden werden.

- Portable Linux-Grundversion, Standardbibliotheks-HTTP-Server, Prozesssperre, Start/Stop/Status/Install/Update.
- Lokale responsive Weboberfläche mit eigenem SVG-/ICO-Favicon, ECharts 6.0.0, optionalem `/klima`-Basispfad und Proxy-Origin.
- Validierte Programmeinstellungen mit Save Settings / Load Settings. Keine gesonderte Backupfunktion; Windows zurückgestellt.
- Getrennte synthetische Testdaten, Seed, Szenarien, Monats-CSV, Originalexport und Min/Max-erhaltende Grafikverdichtung.
- Private ioBroker-Vorlagen über bewusst gestartetes lesendes CLI-Werkzeug; keine Gerätekennungen oder echten Vorlagen im Git-Bestand.
- Explizite BLE-Suche und GATT-Inventar als CLI und Webauftrag. Optionale Betriebssystem-Kopplung; kein automatischer Verbindungsaufbau oder Logger-Schreibbefehl.
- Automatisierte Tests für Einstellungen, Dateifehler, CSV, Reproduzierbarkeit, Zeitumstellung, Lücken, Einzelinstanz, HTTP, CSRF und Datenisolation.
- Grenzen: echte BT06-Kommunikation und SMApi-Betrieb noch nicht geprüft; keine produktive Historie, Klimarisikobewertung oder Windows-Version.

Nächster fachlicher Schritt: konkretes BT06-Modell/Firmware identifizieren und Advertising-/GATT-Belege prüfen; daraus Messwertparser und Historienprotokoll ableiten.
