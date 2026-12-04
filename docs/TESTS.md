# Prüfprotokoll · aktueller Abschluss V0.9.22-dev · 04.12.2026

## Gebündelte Linux-Prüfung · 04.12.2026

Quellstand `41ce07f`: 333 Python-Tests in 26,382 Sekunden erfolgreich. Vorhandene isolierte Chromium-Abnahme: 45 Prüfpunkte, 16 Screenshots, keine JavaScript-Ausnahmen oder externen Anfragen. Die zusätzlichen Gerätefunktionen wurden dabei ausschließlich mit synthetischen Testdaten geprüft; daraus folgt keine neue Hardwarefreigabe. Echtes laufendes System danach rein lesend geprüft: Empfang frisch, Aufzeichnung aktiv, Automatik ohne aktuellen Fehler. Kein Dienstneustart.

Die Gesamtprüfung erfolgt hier einmal zum gebündelten Abnahmeschritt. Nach folgenden begrenzten Änderungen wieder nur betroffene Tests ausführen. Private Protokolle: `test-results/linux-acceptance-unit.log`, `test-results/linux-acceptance-browser.log`, `private/linux-software-acceptance.json`. Anforderungen und offene Lücken stehen in [LINUX-P0-MATRIX.md](LINUX-P0-MATRIX.md). Die nachfolgenden Abschnitte dokumentieren frühere Versionsstände.

## Automatisiert

```sh
python3 -m unittest discover -s tests -v
node --check web/js/app.js
node tools/browser_smoke.mjs
python3 tools/benchmark.py
```

V0.1-Basis (17 Tests, in der V0.2-Suite enthalten): atomare Settings einschließlich simulierter Schreibfehler, Ablehnung ungültiger Einstellungen, Schutz bestehender Dateien, eindeutige Testläufe, reproduzierbare CSV, Monatsgrenzen, wiederholte DST-Stunde, Offsetpflicht, beschädigte Zeilen, Min/Max/Grafiklücken, vollständiger CSV-Export, exklusive Instanz, API-Routen, Favicon-MIME, Basispfad, mehrere explizite Proxy-Origins, Origin/Host/CSRF und Datenisolation. BLE-Unit-Tests verwenden ausschließlich künstliche Geräte: explizites Pairing, Trennung und serialisierte Aufträge, keine Characteristic-Zugriffe.

Chromium-Prüfung unter `/klima/` bestanden: leere Übersicht, Testgenerator, drei Kacheln, ECharts-Canvas, Zoom bei Größenänderung/Neuzeichnen, Save Settings, Load-Settings-Vorschau ohne sofortige Speicherung, bewusstes Speichern, 390-Pixel-Ansicht ohne Seitenüberlauf, fehlende optionale BLE-Abhängigkeit. Keine JavaScript-Ausnahmen oder externen Netzwerkabrufe. Screenshots und JSON-Bericht liegen lokal in `test-results/`, nicht im Git-Bestand. Das Browserwerkzeug verwendet isolierte temporäre Laufzeitdaten und beendet seine Testprozesse.

## Synthetischer Performancecheck auf dem DeskPi

Linux aarch64, Python 3.13.5. Ein Lauf, lokale Dateien, drei Testprofile, 30 Tage bei einer Minute Abstand:

| Vorgang | Ergebnis |
|---|---|
| 129.603 CSV-Zeilen erzeugen | 8,482 s |
| 43.201 Zeilen einer Messstelle abfragen/verdichten | 1,328 s |
| Ergebnis fürs Diagramm | 1.559 Grafikpunkte |
| Roh-CSV derselben Messstelle erzeugen | 1,492 s, ca. 4,15 MB |
| Maximales RSS des Benchmarkprozesses | 30.096 KiB, ca. 29,4 MiB |

Dies misst weder die RAM-Grundlast des Webservers noch gleichzeitige Browserabfragen, BLE oder SMApi. Zeitwerte sind Einzelmessungen und keine garantierten Latenzen. Der Test ist mit `tools/benchmark.py` reproduzierbar.

## Reale Geräteprüfung / Grenzen

- Gerätefotos gelesen und QR-Code lokal dekodiert. Modellaufschrift BT06; QR verweist auf TZONE-BTLogger.
- Bleak 3.1.0 und dbus-fast 5.2.0 ausschließlich in der lokalen `.venv` installiert. Keine Systempakete oder Bluetooth-Konfiguration geändert.
- Realer BLE-Scan auf dem DeskPi erfolgreich: `TempHumLogger` mit einer zum fotografierten Aufkleber passenden Kennungsfolge im Manufacturer-Payload gefunden. Adressen und Rohdaten bleiben unter `private/`.
- Zwei GATT-Inventarversuche am zugeordneten Gerät: Timeout, auch nach Umstellung auf sofortigen Verbindungsaufbau beim nächsten Advertising. Keine Kopplung versucht, keine Loggerparameter, Uhrzeit, Start/Stop, Notifications oder Speicherbefehle gesendet. Kein erfolgreicher Hardware-Verbindungstest behauptet.
- Private Zigbee-Vorlagen lesend erfasst. Bei zwei Vorlagen dient die siebentägige Historie als Basis; bei einer mangels Historie der aktuelle Zustand. Herkunft/Zustandszeitpunkt lokal dokumentiert. Erzeugte Szenarien bleiben synthetisch.
- Noch offen: GATT-Verbindung, Kopplungsbedarf, Historienprotokoll, SMApi, ARM32 und weitere Linux-Systeme. Keine Tests mit realem Historienimport oder destruktiven Einstellungen ausgeführt.

## Headless-Installation auf dem DeskPi

Unter `/klima/` hinter dem bestehenden nginx-Login eingerichtet; Dashboard-Kachel meldet den Dienst als erreichbar. Backend-Antworten für die ausdrücklich konfigurierten Host-/IP-Aliase: HTTP 200. Ohne Login liefern nginx-Seite, API und Favicon jeweils HTTP 401 mit dem vorhandenen Dashboard-Realm. Der Benutzer-Dienst ist aktiv und für den Start nach einem Neustart aktiviert. Ein echter Neustart wurde nicht durchgeführt. Der bestehende Dashboard-Dienst und nginx sind ebenfalls aktiv. Ein authentifizierter Zugriff vom anderen Endgerät wurde noch nicht geprüft.

Die Mountansichten der Ausführungsumgebung sind von der normalen SSH-/Hostansicht zu unterscheiden. Ein separat angezeigtes `/usr` oder `/etc` in der Sandbox beweist keinen entsprechenden Host-Mount.

## V0.2 – Liveempfang im installierten Dienst

28 Python-Tests bestanden, auch mit der lokal installierten Bleak-Umgebung außerhalb der Sandbox. Neu geprüft: Sign-Magnitude, Celsius/Fahrenheit, unbekannte Firmware, ungültige Sensorwerte, Geräteidentität, Host-Zeitbasis, CSV-Speicherabstand, Schreibfehler, unvollständige Endzeilen, Uhr-Rücksprung, Aufgabensperre und ausdrückliche Empfangsaktivierung/-pause. Der reale Bleak-Callback verlangt exakt zwei Parameter; die anfangs falsche Signatur wurde korrigiert und der korrigierte Pfad am Gerät erfolgreich geprüft.

Chromium-Test erweitert und bestanden: Wechsel zwischen Simulation und Echtdaten mit ausdrücklich künstlichen Protokoll-Testvektoren im temporären Testordner, Schema-2-CSV-Export, manueller Zoom pausiert Liveaktualisierung. Keine JS-Ausnahmen oder externen Requests.

Ein realer Advertising-Empfang mit angekündigter Firmware 2.05 wurde dekodiert und mit fsync in einer privaten Prüfdatei gespeichert. Dies ist kein GATT-/Historientest und kein Kalibrierungsnachweis. Die installierte Dashboard-Anwendung läuft mit V0.2.0. Der Benutzer hat den vorbereiteten Hostinstaller in seiner normalen SSH-Sitzung erfolgreich ausgeführt; dabei wurden keine Mounts verändert.

Der tatsächliche Dienst empfing mehrere reale Pakete und bestätigte mindestens zwei CSV-Stichproben mit 60 Sekunden Abstand. Der API-Verlauf lieferte dieselben gespeicherten Zeilen unter Quelle BLE-Advertising. Chromium prüfte die echte installierte Oberfläche ausschließlich mit GET-Abfragen: aktuelle Livekachel, reales Diagramm, CSV mit Host-Zeitbasis, Zoom-Pause, 390-Pixel-Ansicht ohne Überlauf, keine JavaScript-Ausnahmen oder externen Abrufe. Die Screenshots bleiben privat.

Korrektur der Mountdiagnose: In der normalen Benutzer-/SSH-Ansicht ist `/` schreibbar; dort sind `/usr` und `/etc` keine eigenen Mounts und sudo funktioniert. Die sichtbaren separaten `ro,nosuid,nodev`-Mounts gehören zum Ausführungskontext der Werkzeuge. Die frühere Aussage, sudo auf dem Host sei beschädigt, war falsch. Ein Mount-Reparaturversuch oder Host-Neustart ist nicht nötig. Der vorbereitete V0.2-Hostinstaller verwendet die normale sudo-Berechtigung und führt keinerlei Mountoperation aus.


## V0.3-Entwicklungsprüfung

37 automatisierte Tests bestanden. Neue synthetische Fälle: ausschließlich freigegebene Leseopcodes, negative/falsche Antworten, explizite Kalenderjahresbasis, fragmentierte und zusammengefasste Historienrahmen, jede mögliche Trunkierung eines Teststreams, widersprüchliche Anzahl/Endezähler, fehlender Zeitkontext, Nullintervall, Überlauf, unbekannte Typen, wiederholte Zeitstempel und Fahrenheit. Diagnose- und Receiver-Tests prüfen DuplicateData=True am Scanner-Aufruf.

Reale Hardwareprüfung separat erfolgreich: GATT-Inventar, Notifications und belegte Leseabfragen ohne Pairing; vollständige Historie nach expliziter temporärer Tastenaktion übertragen und privat dekodiert. Anzahl, Enderahmenzähler, Anfang/Ende und Zeitabstände passen. Ein anderer Leseopcode wurde abgewiesen, nicht als Erfolg gewertet. Negative Verbindungsversuche haben Hostempfang jeweils wieder aktiviert. Produktionsintegration, Gerätezeit/UTC-Zuordnung, Dedupe und unbeaufsichtigter Sync sind damit nicht getestet oder freigegeben. Laufender Dienst unverändert V0.2.


## V0.3.0-dev: Import und Oberfläche

49 automatisierte Tests bestanden außerhalb der Socket-beschränkten Sandbox. Zusätzlich geprüft: atomare Veröffentlichung und unveränderte Bestände bei simuliertem Schreibfehler, Wiederimport nach Neustart ohne Kopie, abweichende Stände getrennt, Monatswechsel, wiederholte Gerätezeiten, rückwärts laufende Uhr, Dateikorruption, Pfad-/Quellenprüfung, unveränderte Originalexportfelder, gemeinsame BLE-Steuerungssperre, simulierte BLE-Lesesequenz ohne Pairing, Fehler/Timeout beim Auftrag sowie Wiederaufnahme des vorherigen Empfangswunsches. Geordnetes Beenden bricht wartende BLE-Aufträge ab.

Synthetische Chromium-Prüfung: Quellenwechsel, Gerätezeitwarnung/-achse, Auswahl eines Historienstands, freie Geräte-Kalenderbereiche, Originalexport, Rückwechsel zur Simulation sowie bestehende Funktionen. 390 Pixel ohne Seitenüberlauf, keine JS-Ausnahmen oder externen Requests. Browserprozesse werden vor Entfernen der temporären Dateien abgewartet.

Die private Original-Capture wurde mit dem neuen Importer vollständig übernommen; wiederholter Import liefert denselben Stand ohne Kopie. Neue Ansicht und Originalexport der realen Historie wurden über einen nur lesenden Vorschauprozess geprüft; kein Start des zweiten BLE-Empfängers oder Änderung am laufenden Dienst. Die neue integrierte BLE-/API-Strecke ist damit noch nicht auf Hardware abgenommen. Keine zusätzliche Geräteaktion für diese Prüfung erforderlich.

Synthetischer `python3 tools/benchmark_history.py`-Einzellauf auf DeskPi: 32.000 Werte, Erzeugen/Dekodieren/Speichern 1,937 s; erneuter Import 1,891 s; Prüfsummen/Lesen/Diagramm 1,312 s; 401 Grafikpunkte; 7.542.480 CSV-Bytes; maximales RSS des gesamten Testprozesses 67.156 KiB (ca. 65,6 MiB). Keine garantierte Latenz, keine isolierte Server-Grundlast und keine SMApi-Messung.


## Installierte manuelle Historienstrecke: Geräteprüfung erfolgreich

Nach Dienstneustart startete der Nutzer das manuelle Historienlesen in der Oberfläche. Der Dienst bestätigte vollständige Übertragung und dauerhafte Speicherung. Anschließend unabhängig lesend geprüft: empfangene und erwartete Anzahl gleich, alle Datei-Prüfsummen gültig, Original-CSV-Export exakt gleich dem gespeicherten Stand. Der frühere Historienstand ist unverändert erhalten; seine komplette Folge aus Geräte-Sekunden und Rohwerten entspricht dem Anfang des neuen Standes. Zusätzliche Messungen folgen unverändert dem Zehn-Minuten-Intervall. Aktivierter Hostempfang nach dem Auftrag wieder `receiving` mit frischen Werten; keine Sync-, Wiederaufnahme- oder Livefehler. Privater Prüfbericht: `private/installed-v03-hardware-report.json`.

Damit ist die integrierte manuelle BLE-/API-/CSV-Strecke auf dem realen BT06 geprüft. Dies ersetzt keine Prüfung von automatischem Sync, inkrementeller Zusammenführung, längerem Dauerbetrieb oder tatsächlicher UTC-Zuordnung.


## V0.3.1-dev: Nachladebereich und Präfixverlauf

56 automatisierte Tests bestanden. Neue Fälle: feste begrenzte Lesebereichsrahmen, ungültige Grenzwerte/Reservierungsbytes, Wiederholung ohne neue Daten, identisches Ergebnis aus Vollimport und aus Basis plus Bereich, geänderte Vergleichswerte/Zähler/Anfangsgrenzen, fehlende Basis, getrennte abweichende Reihen, wiederholte Zeitstempel, beschädigte CSV nach warmem Indexcache und simulierter BLE-Bereichspfad einschließlich Vollauslesung bei ungeeigneter Basis.

Chromium: exakt fortgesetzte synthetische Stände erscheinen als ein Verlauf mit korrekter Rohanzahl; frühere Einzelstände bleiben auswählbar. Nachlade-Button ohne Gerät gesperrt. Bestehende Quellen-, Kalender-, Export-, Zoom- und Mobilprüfungen weiterhin erfolgreich; keine JS-Fehler oder externen Requests.

Hardware getrennt geprüft: kleine Bereichsabfrage gegen bekannte Originalwerte; danach neuer Treiber mit Basis und 16 Vergleichswerten. Bereichsanzahl, Endemarkierung und Rohwertüberlappung stimmen; neue Messungen wurden ergänzt und vorherige Daten erhalten. Fortgesetzter Originalverlauf anschließend nur lesend in der Browser-Vorschau geprüft. Private Berichte unter `private/gatt-range-verification.json` und `private/incremental-driver-report.json`. Die neue UI/API benötigt noch Dienstneustart. Kein Nachweis für automatischen Sync oder korrekte UTC-Zeitbasis.


## V0.3.2-dev: Automatik, Speicher und bestätigte Zeitzone

74 automatisierte Tests bestanden. Automatik: standardmäßig aus, ausdrückliche Aktivierung, Bindung an Logger/Adresse/Adapter/Firmware, Start erst nach Frist, Pausen bei unfrischem/pausiertem Empfang oder belegtem Bluetooth, Abschalten während eines Auftrags, Wiederaufnahme des Empfangs, Fehlerwartezeiten nach Neustart, monotone Fristen bei Host-Uhrsprung und Blockade bei Persistenzfehler. Integration mit echtem HistoryJobs-Ablauf wird mit simuliertem BLE geprüft; automatische Aufträge dürfen nicht auf Vollabruf wechseln.

Speicher: nur zusätzliche Messwertzeilen, unveränderte IDs vorhandener Werte, rekonstruiertes Ergebnis nach Neustart, vollständiger Zwischenstand nach spätestens 32 Schritten, beschädigte Basis und alte Manifestversion 1. Zeitzonen: ausdrückliche Bestätigung, unveränderte Originale, begrenzter Rohpräfix, spätere Werte unbestätigt, abweichende Reihe abgewiesen, Winter-/Sommerzeitoffsets und Ablehnung mehrdeutiger/nicht existierender Stunden.

Chromium-Prüfung erfolgreich: Auto-Sync bleibt beim Speichern eines Intervalls aus, zusätzliche Zeitzonenbestätigung und abgeleiteter Export, spätere Werte unbestätigt sowie bestehende Quellen-/Verlaufs-/Zoom-/Mobilprüfungen. Originalverlauf und bestätigte historische Zeitzone zusätzlich nur lesend geprüft. Keine JS-Ausnahmen oder externen Requests. Die neue UI/API ist bis zum Dienstneustart noch nicht produktiv aktiviert.

Realer automatischer Verbindungsversuch ohne Tastendruck endete nach etwa acht Sekunden im Timeout; keine Historienänderung, Hostempfang wieder gestartet. Damit ist unbeaufsichtigtes Auslesen im aktuellen Gerätemodus ausdrücklich nicht erfolgreich abgenommen. Privater Bericht: `private/unattended-sync-report.json`. Automatik bleibt aus; geeigneter Gerätemodus und tatsächliches Gerätedatum müssen weiter geklärt werden.

Aktualisierter synthetischer Historienbenchmark (Einzellauf auf DeskPi, 32.000 Ausgangswerte): Vollimport 1,931 s, Wiederimport mit Inhaltsprüfung 2,726 s, Lesen/Diagramm 1,380 s. Drei neue Werte aus 19 übertragenen Vergleichs-/Neuwerten ergänzen: 1,263 s einschließlich synthetischem Capture-Aufbau, zusätzlich 823 Byte Messwert-CSV. Rekonstruktion und Verlaufsindex anschließend 1,784 s. Maximales RSS des gesamten Benchmarkprozesses einschließlich Datengenerator 107.260 KiB (ca. 104,7 MiB); keine Server-Grundlast oder SMApi-Messung. Test enthält zusätzlich zum Ausgangsbestand den vollständigen synthetischen Nachladefixture-Aufbau im selben Prozess.


## V0.4.0-dev: lesende Geräteeinstellungen

82 automatisierte Tests bestanden. Neue Fälle: BlueZ-Cache und erneute Suche mit passendem Adapter, Adresse, Kennung und Firmware; Zeitlimits für vorhandene/frisch gefundene Geräte; feste Getter einschließlich benötigter Leseparameter; keine Setter/Paarung; verifizierte Felddekodierung; unbekannte Formate ohne Defaultwerte; negative Antworten; Rohbeleg und Zusammenfassung widerspruchsfrei; Erfassungszeit aus Original; Dateifehler erhalten früheren Stand; gemeinsamer Einstellungsauftrag stellt Empfang wieder her und erzeugt keine Historienmessungen; API/CSRF/Sperre und keine Geräte-Schreibroute.

Chromium-Prüfung: neue lesende Feldanzeige einschließlich unbekannter Funkmodusbedeutung und gesperrter Leseaktion ohne Geräteauswahl. Bestehende Quellen-/Historien-/Zeitzonen-/Automatik-/Export-/Mobilprüfungen erfolgreich, keine JS-Ausnahmen oder externen Requests. Die gespeicherten Originalbelege zusätzlich nur lesend in der neuen Ansicht geprüft. Keine lokale Desktop-Anzeige oder Chat-Visualisierung vorausgesetzt.

Reale Getter-Sequenz erfolgreich (Name, Zeit, Status, Aufzeichnung, Funk, Alarmgrenzen), sauber getrennt und Hostempfang wieder gestartet. Zusätzlich gelang ein nur lesender Verbindungsversuch nach ausschließlich kurzem STOP. Anschließender Versuch ohne Tastenaktion und mit korrigierter längerer Wartezeit: weiterhin Timeout, Historien unverändert, Hostempfang wieder gestartet. Private Belege: `private/gatt-config-read-report.json`, `private/gatt-config-stop-only-report.json`, `private/unattended-sync-interval-report.json`. Integrierter Leseweg anschließend im installierten Dienst mit acht erfolgreichen Abfragen, neuem prüfsummenverifiziertem Stand und frischem Liveempfang bestätigt (`private/v04-installed-settings-read.json`). Kein Geräteschreibtest; V0.4 ist noch nicht vollständig.

### Änderungsvorschau

88 Python-Tests bestanden: Alt-/Neuwerte, unveränderte Gegenwerte im gemeinsamen Funkblock, keine Dateiänderung durch Vorschau, unveränderte Werte ohne Änderungsschritte, UTF-8-Bytelimit ohne Kürzung, Steuerzeichen, falsche Typen/NaN/Inf und unbekannte Felder, exakte Intervallschritte, ersetzter Beleg und andere Geräte/Firmware, fehlende/ungültige Gegenwerte, API-Auswahl/CSRF/Sperre und weiterhin keine Write-/Apply-/Save-Route. Vorschau startet keinen BLE-Auftrag und pausiert keinen Empfänger. Browserprüfung umfasst zusätzlich erhaltenen Entwurf bei neuem Stand, Sperre bis expliziter Übernahme, ungültig gewordenes Prüfergebnis nach Eingabeänderung, Datenverlusthinweis, Verwerfen verspäteter Antworten nach neuer Eingabe und mobile Darstellung. Aktueller realer Einstellungsbeleg zusätzlich ohne Geräteaktion als unveränderte Vorschau geprüft (`private/v04-settings-preview-local.json`). Vorschau noch nicht im installierten Dienst aktiviert; keine Hardware-Schreibprüfung behauptet.

## V0.4.1-dev: kontrollierter Schreibpfad

99 Python-Tests: echter Parser/CSV-Speicher und gemeinsamer Jobpfad mit simuliertem GATT-Gerät, eine Verbindung pro Vorbereitung/Ausführung, keine Setter in Vorbereitung; erster Vollstand vor Stop und zweiter Vollstand vor Set dauerhaft verifiziert, 25-Minuten-Ziel und erhaltene Einheit/andere Felder, identische Stände ohne Kopie, expliziter Stopp ohne Start, Zwischen-/Endprüfung, feste Save-/Abschlussreihenfolge. Diskfehler vor Stop verhindern jeden verändernden Befehl; Diskfehler nach Stop verhindern Set/Save; Ausfall bei Stop/Set/Save/Abschluss sowie abweichendes Rücklesen führen zu unklarem Zustand ohne erneuten Befehl und mit dauerhaftem Auftragsbeleg. Hostempfang nach jedem Ausgang wiederhergestellt.

Weitere Schutzfälle: aktuelle Advertising-Identität erforderlich, veränderte Einstellungen/Identität/Adapter, Ablauf/Abbruch/ersetzter Beleg, falsche boolesche Bestätigung, verbrauchter Token und Prozessneustart, unbekannte Nichtnullfelder im Aufzeichnungsblock, Wertebereiche/Antwortopcode/Status/Länge, CSRF/Steuersperre und kein Umgehen über `/api/sync`. API bleibt ohne generische Byte-, Reset- oder Start-Schnittstelle.

Browserprüfung mit synthetischer Vorbereitung: Aufzeichnungsintervall in Minuten wird korrekt als Sekunden übertragen; Alt-/Neuwert, geprüfter Vollstand und Folgen sichtbar; Schreiben erst mit beiden Bestätigungen möglich; neue Entwurfseingabe löscht Bestätigungen und sperrt abweichenden Auftrag. Unklarer Schreibzustand wird nicht als Erfolg ausgegeben. Bestehende UI-/Export-/Favicon-/Mobilprüfungen weiterhin bestanden. **Keine reale Geräteänderung ausgeführt.** Aktivierung und erster realer, bewusst bestätigter Hardwaretest stehen aus. Ein erfolgreicher simulierter Save ist kein Nachweis von Firmware-Nebenwirkungen oder Reset-/Restore-Fähigkeit.

## V0.4.2: Hardwareversuch und Zwischenprüfung

Reale integrierte Vorbereitung und bestätigter Schreibversuch in V0.4.1: vollständige Historie/Original-CSV vor Stop und danach geprüft, App-Stopp und Parameterbefehl mit Status 1 beantwortet. Vor-Save-Vergleich abgebrochen; kein Save/Abschluss gesendet. Originalbelege und private Vergleichsberichte belegen anschließenden Zustand App-Stopp, alten Intervallwert und unveränderte übrige Konfiguration. Hostempfang wieder aktuell. Keine erfolgreiche Intervalländerung behauptet. Private Belege: `private/v041-preparation-verified.json`, `private/v041-first-write-journal.json`, `private/v041-postwrite-comparison.json`.

103 Python-Tests: zusätzlicher simuliert verzögerter Setter (Getter bleibt bis Save alt), finales Zurücklesen muss dennoch den neuen Wert liefern; dritter Zwischenwert sperrt Save und bleibt als Originalbeleg erhalten; alter Wert trotz positivem Save-ACK bleibt Fehler; bereits gestopptes Gerät erhält keinen Stop, jedoch weiterhin zwingend Vollauslesung. Vor- und Nach-Commit-Prüfung sind getrennt. Korrigierter Save-/Abschlussweg noch ohne realen Erfolgstest, Dienstaktualisierung erforderlich. Browserprüfung unverändert einschließlich expliziter Bestätigungen und unklarem Ausgang.

## V0.4.3: Parameter gespeichert, Status ohne Details

Realer V0.4.2-Folgetest: vollständige Historie nochmals gesichert, kein erneuter Stop beim bereits gestoppten Gerät; Setter, Save und Abschluss positiv beantwortet. Zwischenbeleg zeigt den alten Wert bis Save. Neue lesende Verbindung nach Abschluss bestätigt den gewünschten Parameter und unveränderte übrige Konfiguration. Statuspayload exakt acht Nullbytes, daher alte Dekodierung noch fehlerhaft; frisches Advertising meldet Initialzustand. Kein automatischer Start, kein Reset. Die gesamten Originalmessdaten bleiben auf dem DeskPi erhalten. Private Belege: `private/v042-write-journal.json`, `private/v042-postsave-comparison.json`, `private/v042-postsave-live.json`.

110 Python-Tests einschließlich Nullstatus ohne erfundenen Aufnahmezustand/Historienspeicher, Ablehnung anderer Varianten, Legacy-Zusammenfassung ohne Dateiänderung, beschädigter Zusammenfassung, konsequenter Trennung von Parametern und Status, rein lesender Nachprüfung vollständiger ACK-/Historienbelege, fehlender ACKs ohne Verbindungsaufbau, beschädigtem Original und weiterhin falschem Zielwert. Nachprüfung eines belegten post-Commit-Originals sendet keine zusätzliche Bluetooth-Anfrage. Browserprüfung zeigt Parametererfolg ohne falsche Stoppaussage und behält ausdrücklich lesende Nachprüfung bei. V0.4.3 anschließend im installierten Dienst geprüft: Auftrag `parameters_verified`, Zielwert stimmt, keine neue Bluetooth-Anfrage, ursprüngliche Schreib-CSV unverändert, keine Lese-/Wiederaufnahmefehler und wieder frischer Advertising-Empfang. Geladene UI-Dateien entsprechen dem aktivierten Quellstand, SVG-/ICO-MIME korrekt. Private Berichte: `private/v043-installed-reconciliation.json`, `private/v043-final-hardware-report.json`.


## V0.4.4: Aufzeichnungsstart

119 Tests und Browserprüfung bestanden. Neue Fälle: nichtleere Historie vollständig vor Start gesichert; Leerstand nur durch eigene zehnbyteige Nullmetadaten, keine leere Messwertserie; laufender Logger, falsche Bestätigungen, Ablauf/Neustart/Abbruch, geänderte Einstellungen/Umfang, beschädigte Belege und Speicherfehler ohne Start. Genau ein Start ohne Stop/Save/Reset; verlorener ACK ohne Wiederholung, anschließend lesende Statusbestätigung. ACK mit Status ohne Details bleibt pending; erst frischer Advertising-Übergang oder Aufnahmestatus 16 bestätigt. API-CSRF/Sperre, kein Umgehen über Sync; Oberfläche verlangt beide Bestätigungen. Realer Dienst aktiviert: nach Timeout gelang die zweite Verbindung samt Einstellungslesen. Historienumfangsantwort Status 3 blockiert Vorbereitung. Keine Auslegung als leerer Speicher, kein Startbefehl. Hostempfang wieder frisch. Privater Bericht `private/v044-recording-status.json`. Hardwarestart weiterhin nicht ausgeführt.


V0.4.5: 9 Aufzeichnungs- und 19 Konfigurationstests bestanden. Zusätzliche Prüfung: unmittelbare Folge Status/Umfang; negativer Status 3 trotz Null-Nutzdaten erzeugt ausschließlich einen Diagnosebeleg und niemals Leerstandsbeweis oder Startfreigabe. Keine erneute Gesamt-/Browserprüfung bei unveränderter Oberfläche.

## V0.4.6

11 Aufzeichnungs- und 9 Einstellungstests bestanden; zusätzlich 15 API-Tests und Chromium-Browserprüfung. Prüft: unbekannter Bestand bleibt unbekannt, explizite Zusatzbestätigung, vorhandene vollständige Alt-CSV erforderlich, andere negative Antwort bleibt gesperrt, genau ein Start, rein lesende Nachprüfung, Speicherzeit bei 25 Minuten und Darstellung der Zusatzbestätigung. Hardwarestart bestätigt: genau ein START-TX mit positiver Antwort, finales Rücklesen bestätigt Aufzeichnungsstatus 16 und unverändertes Intervall. Die vollständige Alt-CSV wurde vor Start erneut geprüft. Keine Uhr-/Resetbefehle.

## V0.4.7

6 Vorschau-, 20 Konfigurations- und 15 API-Tests sowie Chromium-Browserprüfung bestanden. Neue Prüfungen: nur C/F zulässig, fehlender Intervall-Gegenwert blockiert, gemeinsamer Setter ohne Fremdfeldänderung, unbekannte Rohfelder blockiert, vollständiger Schutzablauf archiviert die bisherige Einheit und liest die neue strikt zurück. UI übermittelt die Einheit als Text und erhält das Intervall; Übernehmen setzt den Entwurf korrekt zurück. Keine reale Einheitenänderung ausgeführt.

## V0.4.8

7 Vorschau-, 22 Konfigurations- und 15 API-Tests sowie Chromium-Browserprüfung bestanden. Neue Prüfungen: Temperatur-/Feuchtegrenzen und strikte Bool-Aktivierung, Wertebereich und 0,1-Präzision, vollständiger Gegenblock und Unter-/Obergrenzenrelation; unveränderter °C-Modus für Temperaturalarm. Integrierter Schreibtest prüft beide festen Alarmsetter, Vorab-Historie, unveränderte Typ-/Verzögerungsbytes, unveränderten Aufzeichnungsblock, Save/Abschluss und finales Rücklesen. Fehler am Alarmsetter verhindert Save und Wiederholung; unbekannte Typcodes blockieren. Browser prüft Alarm-Entwurf, Checkbox-Bool, Rücksetzen und Fahrenheit-Sperre. Keine reale Alarmänderung ausgeführt.

## V0.5.0

Chromium-Browserprüfung mit synthetischen Daten bestanden: alle Zeitvorgaben, Zoom-Erhalt, Vor-/Zurücknavigation mit exakter Fensterbreite, CSV-Export ausschließlich der sichtbaren Originalwerte, unveränderte Gesamtabfrage. Zusätzlicher Test mit Europe/Berlin und doppelter Ortszeit am 25.10.2026 bestätigt exakte Navigation; manuelle Eingabe entfernt die interne exakte Zuordnung. Vollbild enthält Export-/Navigationsbedienung und lässt sich verlassen. Bestehende mobile Breitenprüfung, Gerätezeitwarnungen, originale Historienexporte, Live-Follow-Verhalten und Einstellungsabläufe weiterhin bestanden; keine JavaScript-Fehler oder externen Anfragen. Backend-Tests nicht erneut ausgeführt, da API/CSV/BLE unverändert. Keine realen Gerätebefehle.

## V0.5.1

Erweiterte Chromium-Browserprüfung bestanden: Temperatur-/Feuchteachsen mit unabhängigen festen Grenzen, ungültige Grenzreihenfolge ohne Änderung der aktiven Achsen, getrenntes Zurücksetzen, Speicher-/Ladeansicht mit exaktem Zeitbereich, Zoom und ausgeblendeter Kurve. Nach echtem Seitenneuladen bleibt die browserlokale Ansicht verfügbar und stellt Grenzen, Zoom und Kurvenauswahl wieder her. Ungültiger gespeicherter Zoombereich wird abgewiesen. Bestehende Export-, Zeitumstellungs-, Vollbild-, Mobil- und Geräteeinstellungsprüfungen weiterhin bestanden; keine JavaScript-Fehler oder externen Anfragen. Backend-Tests bei unveränderter API/CSV/BLE nicht wiederholt. Keine Geräteänderung.

## V0.6.0

6 Klimatests, 10 Kerntests und 16 API-Tests bestanden. Prüft Referenzwerte, Sättigung an Modellgrenzen, 70-/80-%-Schwellen, fehlende Oberflächenannahme, Kondensationsbedingung, 0 % rF, Ausreißer, Bool-/Text-/NaN-/Riesenwerte und fehlende Felder. Ableitung vor Verdichtung erhält ein Taupunktmaximum, das weder Temperatur- noch Feuchtemaximum ist; ursprüngliches Punktformat, gemeinsame Zeitkoordinaten und Lücken bleiben erhalten. Browserprüfung bestätigt Taupunktkurve, Rechnerwerte, Herkunft, Oberflächenannahme, Verwerfen überholter Antworten und mobile Breite; bestehende Diagramm-/CSV-/Einstellungsprüfungen weiterhin bestanden. Keine Geräteaktion. Synthetische Laufzeitmessung in KLIMA.md dokumentiert.

## V0.6.1

8 Algorithmus- und 17 API-Tests sowie Chromium-Browserprüfung bestanden. Prüft Dauerqualifikation, getrennte Hysterese-/Schwellenzeit, größere Lücken, fehlende Werte, unbelegte Bereichsränder, leere/Einzelwertreihen, strikte Zeitordnung und Offsetnormalisierung. Luftfeuchte bleibt bei ungültigem Temperaturmodell separat auswertbar; Oberfläche nur mit gültiger expliziter Annahme, Kondensationsbedingung wird nicht durch Begrenzen auf 100 % verborgen. Mehr als 100 Phasen behalten vollständige Zähler bei begrenztem Detailumfang. API erhält originale Gerätezeitwarnung und weist ungültige/mehrfache Kriterien zurück. Browser prüft Originalzeitraum, sichtbaren Ausschnitt, Annahme und das Verwerfen überholter Antworten. Bestehende Klima-/Diagramm-/CSV-/Mobil-/Einstellungsprüfungen weiterhin bestanden; keine JavaScript-Fehler oder externen Anfragen. Keine Geräteaktion.

## V0.7.0

7 Statistik- und 18 API-Tests sowie Chromium-Browserprüfung bestanden. Referenzfälle für Min/Max, unterschiedliche Stichproben-/Zeitmittel bei unregelmäßiger Abtastung, Lücken, fehlende Kanäle, Modellgrenzen, 0 % rF, leere/Einzelwertbereiche und nicht abgedeckte Ränder. Zeitordnung, UTC-Offsetnormalisierung und endliche laufende Mittelwerte auch bei großen Eingaben geprüft. API behält ungeprüfte Gerätezeit bei, Original-CSV ist vor/nach Auswertung bytegleich. Browser prüft vier Größen, sichtbaren Ausschnitt, zeilengleichen Originalexport, veraltete Antworten und mobile Tabellenbreite. Bestehende Klima-/Phasen-/Diagramm-/Einstellungsprüfungen weiterhin bestanden; keine JavaScript-Fehler oder externen Anfragen. Screenshotanzahl nun aus tatsächlich erstellten Dateien gezählt. Keine Geräteaktion.

## V0.7.1

Gesamtsuite mit 163 Tests bestanden. Anschließend zusätzlicher Test für unbestätigten Startstatus als Warnung und Ereignisschreibfehler ohne blockierten Auftrag/Scheduler-Callback; alle 11 Ereignistests separat bestanden. Keine erneute Gesamtsuite nach dieser reinen Testergänzung.

Geprüft: persistente Monatsdateien/UTC-Grenzen, Filter, private Rechte, parallele unabhängige Storeinstanzen, eindeutige IDs/ein Header, beschädigte Header/Zeilen/unvollständige Enden ohne Reparatur, unbestätigtes fsync ohne automatische Wiederholung. Receiver-Hooks deduplizieren Fehler, melden Erholung und Frische/Veraltung ohne falschen Verlust bei interner Pause. Speicherkennzeichnung nicht als Leerstand interpretiert; fehlerhafte Ereignisablage lässt primäre Messwerte und Empfangswiederaufnahme weiter zu.

API-Filter/Limit, vollständiger gefilterter Export und unveränderte Originaldatei bestätigt. Chromium prüft Ereignisseite, Filter, Export ohne Anzeige-Limit, Verwerfen veralteter Antworten, Trennung von Messdaten-/Simulationsquelle und mobile Breite. Gesamte bestehende Browserprüfung bestanden; keine JavaScript-Fehler oder externen Anfragen. Alle Ereignis-/BLE-Tests synthetisch, keine neuen Gerätebefehle oder realen Verbindungsversuche.

## V0.7.2

5 Export- und 20 API-Tests sowie Chromium-Browserprüfung bestanden. Prüft Rohwert-/Originalerhalt, Dezimalkomma, Referenz-Taupunkt, Modell-/Statuspflicht, leere Ergebnisse, gültige Nullfeuchte, Modellgrenzen und unzulässige/doppelte Spalten. Gerätezeit/Qualität und zusätzliche bestätigte Zeitzuordnungsfelder können nicht aus dem Auswahl-Export entfernt werden; ungeprüftes Datum bleibt gekennzeichnet. Standard-CSV vor/nach Klimakopie bytegleich.

Browser prüft Originalspaltenauswahl, verpflichtende Zeitspalten, Blob-CSV mit berechneten Feldern, fehlende-Größenauswahl-Sperre, Kontextwechsel und verworfene überholte Vorbereitungen. Zeitfenster des sichtbaren Ausschnitts und Statistikberichts werden exakt übernommen. Mobile Exportseite und bisherige Diagramm-/Statistik-/Ereignis-/Geräteeinstellungsprüfungen bestanden; keine JavaScript-Fehler oder externen Anfragen. Blob-Inhalt direkt gelesen statt durch die unveränderte CSP gesperrten Blob-Fetch zu erzwingen. Keine erneute Gesamtsuite bei unveränderter Empfangs-/Schreibsteuerung.

## V0.8.0

Gesamtsuite mit 179 Tests bestanden, einschließlich 8 neuer Messstellen-Kerntests und geschützter API-Strecke. Geprüft: stabile ID, persistente/private JSON-Datei, Standort-/Loggerwechsel mit geschlossenen kollidierenden Intervallen, exklusive Endgrenze, damalige Namen/Kriterien nach Bearbeitung, Zuordnungsende, unveränderte alte Hostzeilen und korrekte IDs neuer Zeilen. Veraltete Revisionen, doppelte aktive Zuordnung, rückwärts laufende Uhr, fehlerhafter atomarer Schreibabschluss und überlappende/beschädigte Historie werden abgewiesen. API erlaubt keine unbekannten Logger oder Rückdatierung und ruft keine Bluetooth-Steuerung auf.

Chromium bestätigt Anlage/Bearbeitung/Zuordnung, alte Namen in der Historie, Beenden einer Zuordnung, Kriterienübernahme, Erhalt veralteter ungespeicherter Entwürfe und mobile Breite. Gesamte bisherige Browserprüfung bestanden; keine JavaScript-Fehler oder externen Anfragen. Nach Prüfung nur Auswahlbeschriftung um Raum/kurze ID zur Unterscheidung gleichnamiger Messstellen ergänzt; kein erneuter Testlauf für diese reine Beschriftung. Keine reale Messstelle oder Loggerzuordnung angelegt.


## V0.8.1

Gesamtsuite 191 Tests bestanden. Nach den abschließenden Fehler-/Datenschutzkorrekturen alle 12 Konfigurations-Kerntests bestanden. Geprüft: atomare gemeinsame Ablage, private Dateirechte, unveränderte Altdateien/Migration, kein Fallback bei beschädigtem gemeinsamen Stand, alte Einstellungsdateien, Vorschau ohne Schreibzugriff, Tokenablauf/-verbrauch und Revision, Erhalt späterer Loggerwechsel, Metadatenänderung erst bei Übernahme, geschlossene importierte Historie ohne aktive Bindung, Konflikte und reine Einstellungsübernahme. Schreibfehler vor und nach Rename halten den Gesamtstand kohärent und sperren weitere Änderungen; Neustart liest den gültigen sichtbaren Stand. Ereignisdetails enthalten nur Importzähler, keine kopierten Beschreibungen. API prüft CSRF, Dateiformat und fehlende Empfängeraktivierung.

Vollständige Chromium-Prüfung bestanden, 14 lokale Screenshots: kombinierte Datei, Vorschau ohne Speicherung, Abbrechen, Übernahme ohne Messstellen, bearbeitete Formularwerte mit erneuter Vorschau und Übernahme der Messstellen. Bestehende Diagramm-/Statistik-/Export-/Geräteprüfungen einschließlich mobiler Breite weiter erfolgreich; keine JavaScript-Ausnahmen oder externen Anfragen. Alle Tests verwenden temporäre Konfigurationen, keine echten Loggeränderungen oder neuen Messstellen.


## V0.8.2

Gesamtsuite 198 Tests bestanden (6 neue Messstellenfiltertests). Prüft Original-ID plus exklusive Host-Intervallgrenzen, falschen Logger, fehlende/ungültige Messstellen, leere Daten und konsistenten Registrierungssnapshot vor verzögerter Zeileniteration. Metadatenwechsel unterbrechen Grafik, Taupunktkurve, Zeitmittel und Feuchtephasen auch unterhalb der normalen Lückenschwelle; Verdichtung erhält sämtliche Zuordnungsgrenzen. Original-CSV ist bytegleich zur passenden Originalzeilenauswahl, keine interne Segmentspalte oder Änderung der Ausgangsdaten. API prüft denselben Filter für Grafik, Statistik, Feuchtebericht, Original-/Klima-Export und Exportoptionen sowie unveränderten ungefilterten Export und abgewiesene andere Datenquellen.

Vollständige Chromium-Prüfung mit 15 lokalen Screenshots bestanden: Messstellenwahl in mobiler Hostansicht, sichtbare Zuordnungslücke, beschriftete Statistik, unveränderter Original-CSV-Inhalt, korrekt gebundener Statistikexport und Aufheben des Filters mit ungültig gewordener Exportvorbereitung. Bestehende Save/Load-, Diagramm-, Feuchte-, Zeit-, Geräte- und Schutzprüfungen erfolgreich; keine JavaScript-Ausnahmen oder externen Anfragen. Ausschließlich isolierte synthetische Daten, keine echte Zuordnung/BLE-Aktion.


## V0.8.3

206 Tests der Gesamtsuite und vollständige Chromium-Prüfung bestanden. Sieben neue Speicherdiagnose-Kerntests prüfen leeren/gültigen Bestand, unveränderte Originalbytes und Änderungszeit, defekte Kopfzeile, Dateischluss/UTF-8, doppelte Kennungen, falschen Monat, Zeitfolge, nicht endliche Messwerte/ungültige Feuchte, falsches Schema, aktive Schreibsperre, Byte-/Zeilen-/Datei-/Zeitgrenzen, Quellenabgrenzung, symbolische Links und unlesbare Verzeichnisse. Fehler enthalten keine rohen Dateiinhalte. API-Test bestätigt parameterlose Strecke, Hostschutz, Auftragssperre und keine Empfängeraktivierung.

Browser bestätigt sichtbaren Konfigurations-/Ereignisstatus sowie explizite Empfangsdateiprüfung mit vier synthetischen Zeilen ohne Befund in der mobilen Ansicht. Insgesamt 16 lokale Screenshots; bisherige Messstellen-, Einstellungs-, Diagramm-, Statistik-, Export- und Geräteabläufe weiter bestanden, keine JavaScript-Ausnahmen oder externen Anfragen. Tatsächlicher Empfangsbestand anschließend separat rein lesend geprüft, keine Reparatur oder Geräteaktion. Keine neue Dauerlastmessung oder allgemeine Integritätszusage für nicht geprüfte Datenquellen.


## V0.8.4 · gezielte Prüfung

Auf Benutzerwunsch Prüfungen künftig nach Änderungsumfang wählen: bestehende Tests behalten, aber Gesamtsuite und vollständige Browserstrecke nicht bei jedem Versionsschritt ausführen. Notwendige Datenintegritäts- und Sicherheitsprüfungen bleiben verbindlich.

Acht Messstellen-/API-Tests und fünf Exporttests bestanden. Neue Abdeckung: zwei historische Logger gemeinsam chronologisch auswählen, exklusive Wechselgrenze, vollständige Logger-Herkunft ohne Änderung der Ausgangszeilen, keine Verbindung von Kurven/Phasen/Zeitmitteln über Wechsel, Zeitraumeingrenzung/leer vor erster Zuordnung, konsistente Revision, Quellenlimit und Freigabe vorzeitig abgebrochener Leseströme. Gemeinsame API-Strecke prüft Diagramm/Statistik, Original-/Spaltenexport mit verpflichtendem Logger, Exportoptionen und ungültiges `all` ohne Messstelle; bisheriger Einzel-CSV bleibt unverändert.

Gezielter Browserlauf mit zwei synthetischen Loggern bestätigt Standort-/Loggerwechsel, gemeinsamen Verlauf mit Unterbrechung, Statistik, CSV-Provenienz, getrennte gespeicherte Ansicht, mobile Breite und ungültig gewordene Exportvorbereitung nach Filteraufhebung. Wechsel zur Gerätehistorie entfernt den Messstellenfilter. Keine JavaScript-Ausnahmen oder externen Anfragen; ein Screenshot, separater Bericht `test-results/browser-site-continuity.json`. Keine echten Geräte oder Zuordnungen. Python-Gesamtsuite nicht erneut ausgeführt.

```sh
python3 -m unittest discover -s tests -p test_site_selection.py -q
python3 -m unittest discover -s tests -p test_export.py -q
node tools/browser_smoke.mjs --site-continuity
```

Der Browserparameter wählt ausschließlich dieses Szenario im vorhandenen temporären Testaufbau; ohne Parameter bleibt die vollständige Browserstrecke verfügbar.


## V0.8.5 · gezielte Prüfung

29 Python-Prüfungen bestanden: acht neue Warnlogik-/Integrationsprüfungen, neun vorhandene Empfangsprüfungen, elf Ereignisprüfungen und eine neue API-Prüfung. Mindestdauer, Hysterese, einmalige Warnung/Freigabe, unbekannt nach Lücke ohne vorherigen Statusabruf, Timeout ohne Entwarnung, fehlende Messwerte, Pause/Neustart/Hostzeit/Speicherabstand, Zuordnungswechsel, Original-ID und Quellenabgrenzung geprüft. Oberflächen-/Kondensationskanäle verlangen die ausdrückliche Annahme und bleiben unabhängig vom Luftkanal. Fehlgeschlagene Ereignisablage führt nicht zu Wiederholung oder falscher Bestätigung.

Empfängerintegration mit synthetischen Protokollvektoren: nur erfolgreich gespeicherte Zeilen zählen, unterdrückte Zwischenpakete und fehlgeschlagene primäre CSV-Anhänge qualifizieren keine Warnung. Bestehende CSV-Zeilen bleiben erhalten. API liefert Sitzungsstatus ohne Empfängerstart. Keine Gesamtsuite oder vollständige Browserstrecke wiederholt.

Fokussierter Browserlauf prüft echte leere API-Antwort und danach ausschließlich synthetische Anzeigezustände (ausstehende Mindestdauer, Warnung, fehlende Ereignisbestätigung, Oberflächenannahme, unbekannte Lücke und Auswertungsfehler), mobile Breite sowie Trennung von Simulation/Gerätehistorie. Die Anzeigevektoren verändern den Backendzustand nicht und sind kein Hardwaretest. Bericht `test-results/browser-climate-warnings.json`, ein Screenshot.

```sh
python3 -m unittest discover -s tests -p test_climate_warnings.py -q
python3 -m unittest discover -s tests -p test_live.py -q
python3 -m unittest discover -s tests -p test_events.py -q
PYTHONPATH=tests python3 -m unittest test_api.ApiTests.test_live_exposes_session_warning_status_without_starting_receiver -q
node tools/browser_smoke.mjs --climate-warnings
```


## V0.8.6 · gezielte Prüfung

Sechs neue Historien-Diagnosetests und ein API-Test bestanden. Voll-/Deltakette samt Basis, Datei-/Zeilen-/Prüfaufwand, byte- und mtime-unveränderte Originale, manipulierte/fehlende Basisdatei, defektes Manifest, inkonsistente Kettentiefe, Datei-/Byte-/Zeit-/Zeilenlimits, symbolische Pfade, ungültige Kennungen, belegte Ablage und logische Verifizierungsfehler geprüft. Ungeprüfte Gerätezeit bleibt ausdrücklich ungeprüft, rohe Fehlermeldungen werden nicht ausgegeben. API prüft passende Auswahl, Abweisung zusätzlicher/mehrfacher Parameter, gemeinsame Auftragssperre und keine Empfängeraktivierung.

Gezielter Browserlauf gegen echte synthetische Archive: explizit gewählten Stand prüfen, drei Messwerte und unverifizierte Gerätezeit anzeigen, mobile Breite, beschädigten Rohbeleg ohne automatische Reparatur melden, nach Wiederherstellen des Testoriginals erneut erfolgreich prüfen und Aktion ohne Archiv deaktivieren. Ein Screenshot, Bericht `test-results/browser-history-diagnostics.json`; keine JavaScript-Ausnahmen oder externen Anfragen. Keine Gesamt-Test-/Browserstrecke wiederholt. Neuester tatsächlicher DeskPi-Archivstand anschließend separat rein lesend ohne Befund geprüft; kein Hardware-/Uhrtest.

```sh
python3 -m unittest discover -s tests -p test_history_diagnostics.py -q
PYTHONPATH=tests python3 -m unittest test_api.ApiTests.test_history_diagnostics_validates_scope_lock_and_corruption_without_bluetooth -q
node tools/browser_smoke.mjs --history-diagnostics
```


## V0.8.7 · gezielte Prüfung

Fünf neue Strukturdiagnose-Kerntests und ein API-Test bestanden. Geprüft: unveränderte Originalbytes/mtime, normale und absichtlich lückenhafte Testläufe über die Herbst-Zeitumstellung, Quellen-/Datensatzkennung, falsches Zeitraster, nicht endliche Temperatur/ungültige Feuchte, fehlende Zeilen, kaputter Dateischluss, ungültige Manifest-Zeit/JSON, Datei-/Byte-/Zeit-/Zeilengrenzen, symbolische Pfade, unerwarteter Laufinhalt und Pfadmanipulation. Referenz-Prüfsummen bleiben ausdrücklich nicht verfügbar. API prüft Auswahl, Parameterabwehr, gemeinsame Auftragssperre, beschädigte Originale ohne Reparatur und fehlende Empfängeraktivierung.

Fokussierter Browserlauf erzeugt im temporären Testaufbau einen Lückentestlauf und prüft Auswahl, drei vollständig geprüfte Testmessstellen, sichtbare Prüfsummengrenze, mobile Breite und Fehleranzeige bei künstlich beschädigter Test-CSV. Die App repariert nichts; erst das Browserwerkzeug stellt sein Testoriginal wieder her und prüft erneut erfolgreich. Ohne Testlauf ist die Aktion deaktiviert. Ein Screenshot, Bericht `test-results/browser-simulation-diagnostics.json`, keine JavaScript-Ausnahmen oder externen Anfragen. Keine Gesamt-Test-/Browserstrecke wiederholt, keine echten Messdaten berührt.

```sh
python3 -m unittest discover -s tests -p test_simulation_diagnostics.py -q
PYTHONPATH=tests python3 -m unittest test_api.ApiTests.test_simulation_diagnostics_validates_run_scope_lock_and_damage -q
node tools/browser_smoke.mjs --simulation-diagnostics
```


## V0.9.0 · gezielte Performanceprüfung

33 bestehende Prüfungen aus `test_core`, `test_climate`, `test_live` und `test_site_selection` bestanden. Kompakte Spalten erhalten Originalextrema, abgeleitete Kurven, fehlende Werte und Daten-/Messstellenunterbrechungen. Zwölf zusätzliche direkte Vergleiche mit der bisherigen Funktion prüfen verschiedene Grafikbudgets, leere/einzelne Reihen, Nullfeuchte, Modellgrenzen, negative Zeitstempel, Lücken und Zuordnungswechsel; normalisierte JSON-Ausgaben identisch. Nach der abschließenden Erhaltung der JSON-Zahlendarstellung an Modellgrenzen alle sechs Klimaprüfungen erneut bestanden.

`tools/check_background_refresh.mjs` führt den vorhandenen JS-Code ohne DOM-Start, HTTP oder Browser in einer isolierten Node-VM aus: keine Überlappung trotz abgelaufenem Intervall, Sperrfreigabe nach Fehler, unveränderte Zeitsteuerung und Pause bei verborgenem Tab. Vier Ablaufprüfungen bestanden. Keine erneute vollständige Browser-/Python-Suite bei unveränderter Oberfläche.

Million-Zeilen-Benchmark vor/nach Änderung: gleiche künstliche CSV-Prüfsumme und identische normalisierte Diagrammantwort. Nur die tatsächlich geänderte Diagrammfunktion erneut gemessen; Ergebnisse, Methode und verbleibende Engpässe in [PERFORMANCE.md](PERFORMANCE.md). Kein Dauerlast-, HTTP-, BLE- oder SMApi-Nachweis.

```sh
PYTHONPATH=tests python3 -m unittest test_core test_climate test_live test_site_selection -q
node tools/check_background_refresh.mjs
```


## V0.9.1 · gezielte Exportprüfung

Vier neue Vorbereitungstests und 20 gezielte Export-/API-Prüfungen bestanden: bytegleiche CSV einschließlich BOM, Unicode, Anführungszeichen, Semikolon, Zeilenumbruch und Leerwert; exakte Länge, private temporäre Datei, einmaliges Schließen der Quelle vor Übergabe, Bereinigung bei Vorbereitungs-/Verbraucherfehlern sowie Größen-/Platzreserve.

HTTP-Prüfungen bestätigen: Quellenfehler nach erster vorbereiteter Zeile liefert 503/JSON ohne Downloadheader, paralleler CSV-Auftrag 409, anschließender Erfolg mit passender Länge. Künstlicher Übertragungsfehler nach fünf Bytes führt beim Client zu `IncompleteRead`, ohne angehängte Fehler-JSON; Sperre wird wieder frei. Nach Ergänzung der allgemeinen Transfer-Fehlergrenze und des Socket-Timeouts nur diesen Abbruchtest erneut geprüft. Nach Nachführung der Platzreserve nur die vier Vorbereitungstests erneut geprüft.

Bestehende Original-/Klima-/Ereignis-/Zeitzuordnungs-/Statistik-/Live-/Messstellen-Exporte sowie verpflichtende Logger-Herkunft weiter bestanden. Der vorhandene fokussierte Browserablauf `--site-continuity` prüft echte CSV-Antworten im Browser einschließlich Statistikexport und mobiler Auswahl; bestanden, keine JavaScript-Ausnahmen oder externen Anfragen. Danach nur ein erläuternder Hinweis zur 256-MiB-Grenze ergänzt. Keine Gesamt-Test-/Browserstrecke wiederholt.

Million-Zeilen-Vergleich prüft gleiche CSV-Inhaltskennung und Dateilänge bei erheblich geringerem Worker-RSS; Methodik und Grenzen in [PERFORMANCE.md](PERFORMANCE.md). Keine echten Messdaten, System- oder Geräteparameter verändert.

```sh
python3 -m unittest discover -s tests -p test_csv_download.py -q
PYTHONPATH=tests python3 -m unittest test_api.ApiTests.test_csv_preparation_failure_and_concurrency_never_return_partial_success test_api.ApiTests.test_csv_transport_failure_closes_connection_without_appended_error_json test_api.ApiTests.test_selection_and_climate_export_preserve_original_and_unverified_time test_api.ApiTests.test_events_filters_limits_export_and_private_storage test_api.ApiTests.test_time_assignment_export_is_explicit_and_preserves_originals test_api.ApiTests.test_statistics_retains_original_device_time_and_export_bytes test_api.ApiTests.test_real_source_export_is_separate_and_requires_known_logger test_site_selection test_export -q
node tools/browser_smoke.mjs --site-continuity
```


## V0.9.2 · gezielte Betriebsprüfung

Sechs neue Betriebsprüfungen bestanden (6,7 s im ersten Lauf). Tests kopieren nur öffentlichen Code/Webassets und Wrapper in eine temporäre Programmkopie mit Leerzeichen und starten dort isolierte Server mit separaten Datenverzeichnissen. Tatsächliche HTTP-Bereitschaft, CSRF-Einstellungsspeicherung, geordnetes Stoppen/Wiederanlauf, unveränderte Originaldatei und Konfiguration, Status nach Ende, doppelte Instanz und zwei Datenwurzeln geprüft. Der Update-Guard blockiert auch bei einer unbenutzten ausgewählten Datenwurzel, solange eine andere dokumentierte Skriptinstanz derselben Codekopie läuft. Kein git pull/Installer ausgeführt.

Manipulierte PID, Startzeit, Datenpfad, Belegform/-version und ungültiger Fingerabdruck werden ohne Signal abgewiesen. Alte PID-only-Belege bleiben bei verifizierter tatsächlicher Flock-/Skriptzuordnung nutzbar. Ein fremder Python-c-Aufruf mit bloßem app.py-Argument wird nicht als Server akzeptiert. Systemd-MainPID-Zuordnung wird rein simuliert unterschieden; ein normaler portabler Kindprozess im vorhandenen Service-Cgroup bleibt kontrollierbar.

Fehlgeschlagenes Sperrbelegschreiben gibt den Flock sofort frei; private Dateirechte und Symlinkschutz erhalten synthetische Originalbytes. Nach diesen Ergänzungen nur zwei zugehörige Tests wiederholt, nach strikterer Belegformatprüfung nur den betroffenen Identitätstest. Python-/Shellsyntax geprüft. Keine Gesamt-/Browserstrecke wiederholt. Kein tatsächlicher Dienst-/Loggerstopp oder Geräteeingriff. Unerwartete Beendigung/Stromausfall und laufende Hardwareaufträge sind damit nicht abgenommen.

```sh
python3 -m unittest discover -s tests -p test_lifecycle.py -q
bash -n start.sh stop.sh status.sh update.sh
```


## V0.9.3 · gezielte Abbruchprüfung

Sechs gezielte Prüfungen bestanden: zwei neue rein lesende Statusprüfungen, zwei neue isolierte Prozessabbruch-/Wiederanlauftests und zwei vorhandene Schutzprüfungen für unsichere Geräteänderungen bzw. verfallene Aufzeichnungsstart-Freigaben. Kein erneuter Gesamt-/Browserlauf; bestehende Oberfläche zeigt bereits die vom Backend gelieferte Notice.

SIGKILL ausschließlich für eigene Popen-Kinder mit verifiziertem Arbeitsverzeichnis der temporären Programmkopie. Gespeicherte Einstellungen und sämtliche synthetischen Historienarchivdateien bleiben bytegleich, Instanzsperre wird frei, nach Neustart ist der Hostempfang weiterhin deaktiviert, Auftragskanal idle, Warnliste leer und Originalhistorie exportierbar. Gespeicherte Testjournale `writing` werden sichtbar als unterbrochen bewertet, ohne Vorbereitung, Wiederholung oder Änderung ihrer Originalbytes.

Der zweite Prozess stirbt nach fsync der Pending-Einstellungsdatei und vor rename: veröffentlichte Konfiguration bleibt unverändert, Pending-Datei wird nicht übernommen/gelöscht. Versteckter beschädigter Generator-Zwischenstand erscheint nicht in `/api/runs`. Die Fehlergrenze ist absichtlich gesetzt; kein Stromausfall-/physischer Datenträger- oder echter BLE-Abbruchtest. Echter DeskPi-Dienst nur lesend geprüft und für die Tests nicht beendet.

```sh
python3 -m unittest discover -s tests -p test_recovery_status.py -q
PYTHONPATH=tests python3 -m unittest test_lifecycle.LifecycleTests.test_sigkill_restart_keeps_committed_data_and_does_not_retry_device_actions test_lifecycle.LifecycleTests.test_killed_atomic_writer_does_not_publish_pending_settings_or_partial_run test_configuration.ConfigurationTests.test_uncertain_write_is_durable_single_use_and_never_retried_or_restarted test_recording.RecordingTests.test_missing_confirmation_expiry_replaced_capture_restart_and_cancel_are_safe -q
```


## V0.9.4 · gezielte Cacheprüfung

19 gezielte Prüfungen bestanden: sechs neue Cache-/Versionsprüfungen, drei neue API-Prüfungen, zwei vorhandene Simulations-/Gerätehistorien-API-Prüfungen und acht Messstellenprüfungen. Nach inhaltlichem Versionsabgleich und Verzeichnis-/Quellgrenzen nur die jeweiligen Cache-/API-Prüfungen erneut ausgeführt; nach Umgehung aktueller Hostfenster nur diese und die feste Simulationsabfrage geprüft. Keine Gesamt-/Browserstrecke bei unveränderter Oberfläche.

Abdeckung: unveränderliche Antwortwiederverwendung, LRU-/Bytegrenze, Änderung während der Berechnung, unprüfbare Quelle, Fehler ohne vergifteten Cache/Sperrverlust, parallele identische Anfragen mit einmaligem Build und unabhängiger Statusabfrage. Dateiersetzung, gleicher Dateiumfang bei zurückgesetzter Mtime, neue/gelöschte Datei, Monatsfilter, Manifeständerung, symbolische Pfade, fehlende erforderliche Testmessstelle sowie Datei-/Quellbytegrenzen geprüft. Eine frühe Metadaten-only-Variante scheiterte an identischer Ctime; die endgültige Fassung verwendet zusätzlich vollständigen Inhaltsabgleich.

API bestätigt: zweite identische Antwort ohne erneute Diagrammberechnung, Dateiveränderung erzwingt Neubau, korrupter CSV-Kopf liefert weiterhin Fehler statt alter Daten, repariertes Testoriginal wieder korrekt. Gerätehistorie wird auch bei identischen Abfragen erneut verifiziert und meldet nach Manipulation ihres Testrohbelegs einen Fehler. Messstellenänderung aktualisiert Kontext/Revision trotz gleicher CSV; aktuelle Hostfenster erzeugen keine zusätzlichen Hashdurchläufe. Export-/Statistik-/Feuchtepfade bleiben auf Originalzeilen.

Million-Zeilen-Funktionsvergleich mit drei Wiederholungen bestätigt identische Eingabe-/Ergebnisprüfsummen; Messwerte und Grenzen in [PERFORMANCE.md](PERFORMANCE.md). Keine echten Messdaten verändert und kein zusätzlicher BLE-Zugriff.

```sh
python3 -m unittest discover -s tests -p test_chart_cache.py -q
PYTHONPATH=tests python3 -m unittest test_api.ApiTests.test_chart_cache_reuses_identical_query_and_invalidates_changed_or_broken_csv test_api.ApiTests.test_current_host_window_keeps_single_pass_without_cache_hashing test_api.ApiTests.test_device_history_chart_still_verifies_originals_on_each_request test_api.ApiTests.test_generate_history_export_and_isolation test_api.ApiTests.test_device_history_chart_export_and_snapshot_access test_site_selection -q
```


## V0.9.5 · gezielte Leser-/HTTP-Prüfung

Vier neue Lesestandstests und 22 bestehende Empfangs-/Messstellen-/CSV-Prüfungen bestanden. Der angehaltene Leser blockiert einen parallelen Schreiber nicht mehr, verarbeitet aber nur seine ursprünglich erfassten Zeilen. Neue Monatsdateien erst im nächsten Abruf; ersetzte/verkürzte spätere Dateien und fehlender Dateischluss führen zu Fehlern ohne Reparatur. Zeit-/Monatsfilter bleiben exakt. Bestehende native Original-/Auswahl-/Logger-Herkunftsexporte und CSV-Vorbereitung weiter bestanden. Keine Gesamt-/Browserstrecke bei unverändertem Protokoll/Layout.

Zusätzlich tatsächlicher isolierter HTTP-Lauf auf ext4 mit 1.000.000 künstlichen Hostzeilen, 23 Monatsdateien und zwei überlappenden identischen Diagrammanfragen: nur ein Build, anschließend drei Treffer, Antworten bytegleich. Acht frühe Statusstichproben und vollständiger CSV-Transfer gemessen, Content-Length und SHA256 gegen die synthetischen Originalbytes geprüft. Reale produktive Daten/Hardware unberührt. Nach Korrektur der Kleinstmengen-Erkennung nur Ein-Zeilen-Smoke-Lauf des Werkzeugs wiederholt, keine erneute Million-Zeilen-Messung. Methode und Grenzen in [PERFORMANCE.md](PERFORMANCE.md).

```sh
python3 -m unittest discover -s tests -p test_live_snapshot.py -q
PYTHONPATH=tests python3 -m unittest test_live test_site_selection test_csv_download test_api.ApiTests.test_real_source_export_is_separate_and_requires_known_logger -q
```

### Feuchtegrenzen und Orientierungsbereiche

`node tools/browser_smoke.mjs --chart-thresholds` prüft gezielt Programmgrenzen, gespeicherte aktuelle Messstellenkriterien, Revisionswechsel und veraltete Kriterien, Aus-/Einblenden samt Zoom und Browserneuladen, manuelle Achsen, unveränderte Diagrammdaten, Quellenwechsel und mobile 390-Pixel-Ansicht. Temporärer eigener Server und synthetische Daten; kein BLE-Zugriff. Mobile Aufnahme und JSON-Bericht bleiben unter `test-results/`. Vorhandene SVG-/ICO-Favicons werden einschließlich MIME-Typ geprüft. Kein vollständiger Browsergesamtlauf für diese begrenzte Ergänzung.

### Proxy und Web-Zugangsfehler

`node tools/check_api_errors.mjs`: zehn Fälle ohne Browser/Netzwerk, darunter HTML-Fehler 401/413/502/503/504, unbekannter Status, Erhalt konkreter Anwendungsfehler und erfolgreiche JSON-/unerwartete HTML-Antworten.

`python3 tools/check_proxy.py`: eigener nginx und eigene App mit temporären Dateien und synthetischen Zugangsdaten. Gültige Einstellungsimport-Vorschau mit 25 synthetischen Messstellen und 29.426 Bytes: 16k ergibt 413, 9m ergibt 200. In beiden Fällen bleiben anonymer Zugriff bei 401, das Anwendungs-Schreiblimit anderer Routen bei 413 und gespeicherte Einstellungen unverändert. Nur eigene Popen-Prozesse werden beendet; keine Systemkonfiguration, echter Dienst oder BLE-Zugriff. Benötigt vorhandenes nginx und openssl, installiert keine Pakete. Die Prüfung ersetzt keinen authentifizierten echten Dashboardzugriff oder Dauerlasttest.

### Gleichzeitige HTTP-Leser und Empfänger-Speicherung

`python3 tools/check_concurrent_storage.py --output test-results/concurrent-storage.json` startet eine temporäre eigene Anwendung mit 100.000 künstlichen Hostzeilen und drei parallelen Loopback-Anfragen für Diagramm, Statistik und CSV. Eine einmalige Startbarriere stellt sicher, dass alle drei CSV-Leser ihren Präfix erfasst haben. Danach laufen die Leser frei; synthetische Empfänger-Callbacks speichern über den tatsächlichen CSV-/fsync-Pfad weiter. Die Barriere hält keine Speichersperre und wird bei Fehlern abgebrochen.

Prüfpunkte: Speicherungen enden bereits während aktiver CSV-Leser, genau eine Zeile je akzeptiertem Callback, unverändertes ursprüngliches Dateipräfix, bytegenauer ursprünglicher Download, konsistente ursprüngliche Diagramm-/Statistikanzahl, vollständiger späterer Stand und bytegenauer vollständiger Folgeexport. Datensätze und Server werden entfernt; nur der lokale JSON-Bericht bleibt erhalten. Kein Aufruf von Start/Resume, kein Scanner und kein Bluetooth-Zugriff. Die Empfängerauswahl wird ausschließlich im Speicher der Test-App gesetzt. Optional `--rows` von 10.000 bis 200.000; keine reale Konfigurationsdatei wird geladen.

### Lesende Dienstbeobachtung

`tools/observe_service.py` wurde mit künstlichen erfolgreichen JSON- und unerwarteten HTML-Antworten ohne Netzwerk geprüft: korrektes Erfolgs-/Fehlerergebnis und Exitcode, Bericht bleibt verfügbar. Ein weiterer Fehlerfall bestätigt, dass freie Anwendungsmeldungen nur als Kennzeichen und ohne ihren Inhalt gespeichert werden. Anschließend 120 Sekunden lesende Beobachtung des echten V0.9.10-Dienstes mit 25 HTTP-/Prozessstichproben erfolgreich. Konkrete Messwerte und Grenzen stehen in `docs/PERFORMANCE.md`. Keine erneute gesamte Testsuite oder Hardwaresteuerung für diesen zusätzlichen Diagnosehelfer.

### Begrenzte Abfragen auf vorhandenen echten Hostdaten

`python3 tools/check_live_queries.py --url http://127.0.0.1:8766/klima/ --seconds 90 --interval 10 --output test-results/live-queries.json` liest ausschließlich einen eindeutig vorhandenen Hostlogger. Optional `--host` für den konfigurierten Dashboard-Host. Loopback-only, höchstens 4 MiB Quelle/16 MiB Antwort, maximal 300 Sekunden und mindestens drei Sekunden Pause; größere oder mehrdeutige Bestände werden abgewiesen. Kein zusätzlicher Scanner, keine künstlichen Messwerte oder Änderungen an Dateien/Diensten.

Der Helfer prüft Verlauf-/Statistik-/Exportanzahlen unter natürlichen Appends und vergleicht jeden vollständigen Export mit dem entsprechenden Originalpräfix im gleichen CSV-Format. Empfangs-/Speicherzähler und Frische werden je Runde gesondert erfasst; ein erfolgreicher Exportvergleich behauptet keinen frischen Empfang. Reale Abnahme am 30.11.2026: 19 Runden über 90 Sekunden plus eine gezielte Ergänzungsrunde, alle Exportvergleiche erfolgreich. Ressourcenmessung und Grenzen siehe `docs/PERFORMANCE.md`; unvollständige Begleitmessung ausdrücklich nicht gewertet.

### Zugriff ohne Anmeldung und ungeprüfte Gerätezeit

Nutzerentscheidung vom 30.11.2026 ersetzt die frühere Pflicht zur authentifizierten Weblogger-Abnahme. Der aktualisierte `tools/check_proxy.py` bestätigt im eigenen temporären nginx: `/klima/` anonym 200, geschützter Nachbarpfad anonym 401 und mit synthetischer Anmeldung 200, CSRF-Verstoß 403, unveränderte Anwendungslimits und gültiger großer Einstellungsimport mit 9m. Keine echte Systemdatei wird durch den Test geändert.

`node tools/check_device_clock_display.mjs` prüft vier Aspekte ohne Gerät/Browser: beide Jahresvarianten, Kennzeichnung als ungeprüft, unveränderte Eingabe und fehlende Kandidaten. Alle Datumsbeispiele sind synthetisch. Zusätzlich echte acht rein lesende Abfragen nach Tastensignal erfolgreich; ein einziger Versuch ohne neue Taste nach 66 Sekunden endet im Timeout, ohne gemeldeten Wiederaufnahmefehler. Vollständige reale Belege bleiben privat; keine Uhr-/Funkänderung und kein Historienverlust.

### Offline-Auswertung und begrenzte passive Funkaufnahme

`PYTHONPATH=tests python3 -m unittest test_radio_trace -q` prüft zwölf gezielte Fälle: Legacy-Verbindbarkeit/Scan Response, Extended-PHY und Controllerfilter, fremde Adresse/Identität/Firmware, unvollständige/verlorene Daten, unbekannte Flags, irrelevante LE-Ereignisse, strikte Längen und Phasenvergleich. Zwei synthetische Spuren werden auch durch `btmon --read` ohne Bluetoothzugriff geprüft. Ein vollständig simulierter Aufnahmeablauf bestätigt zwei eigene passive Monitorprozesse, deren geordnetes Beenden, private Dateirechte und Bericht ohne Gerätekennung. Unprivilegierter Aufnahmestart wird abgewiesen; Hilfe ist ohne Root verfügbar. Keine echte Hardwareaufnahme als bestanden behauptet.

Für die echte Aufnahme `tools/capture_radio.py` gemäß Betriebshinweisen in der normalen SSH-Sitzung ausführen. Kein neuer Dienstneustart und keine Gesamtsuite für diesen ausschließlich zusätzlichen Diagnoseweg; Parser und Aufnahmeablauf gezielt geprüft.

### Erfasste Funkdaten und gezielter Verbindungsablauf

Die erste echte 45-/25-Sekunden-Aufnahme wurde anhand der Originaldateien erneut geprüft: ein beziehungsweise 37 ausgewählte verbindbare Legacy-Berichte, keine Drops/Fragmente; keine Verbindungsbefehle in diesen Aufnahmen. Das ist kein Nachweis eines ausschließlich tastenabhängigen Advertising-Modus oder eines erfolgreichen GATT-Aufbaus.

Zwei zusätzliche gezielte Ablaufprüfungen für `capture_connection.py` bestehen (Erfolg und Verbindungsfehler als Teilfälle): ausschließlich ein POST zum vorhandenen `device-settings/read`, eigener passiver Monitor, geordnetes Beenden, Fehlerzustand bleibt als solcher im privaten Bericht, keine Gerätekennung/CSRF-Tokens darin. Ein vorhandener Geräteauftrag verhindert Monitor- und Lesestart. Alle Prozesse und API-Antworten dieser Ablaufprüfungen sind simuliert; noch keine echte Verbindungsaufnahme behauptet. Die zwölf bestehenden Funkparser-/Aufnahmeprüfungen bleiben erhalten und wurden ohne neue Änderung dort nicht erneut ausgeführt.


## V0.9.12 · begrenzter Host-Verbindungsversuch

Zehn isolierte Prüfungen für Management-Antwortzuordnung, TLV-Grenzen, ausschließlich freigegebene Befehle, Rückstellung bei Erfolg/Fehler/Abbruch/verlorener Bestätigung, fremde Änderungen und explizite Wiederherstellung bestanden. Simulierte Aufnahme prüft jeweils Erfolg/Fehler mit und ohne Hostoption, genau einen Leseauftrag, privaten Bericht und Originalwert nach Abschluss. Einstellungsleser mit 90-Sekunden-Budget geprüft; bestehender Abbruchtest des Auftragsmanagers außerhalb der Sandbox bestanden. Keine vollständige Testsuite oder Browserprüfung für diese begrenzte Änderung erforderlich. Echte Controller-Änderung und erfolgreicher GATT-Zugriff mit neuem Budget noch nicht geprüft.


### Echte Folgeprüfung · 30.11.2026

Beide vorhandenen Host-Fristversuche: Leseauftrag fehlgeschlagen, null Parameterantworten; Originalfrist jeweils gelesen 20.000 ms, temporär 60.000 ms, abschließend geprüft 20.000 ms. Empfang wieder aktiv, kein Wiederaufnahmefehler. Das längere Budget hat die Verbindung nicht verlässlich hergestellt.

Gezielter Leseauftrag mit Tastensignal: acht von acht Getterantworten, keine Lese-/Dekodierfehler, Originalbeleg dauerhaft gespeichert. Anschließend vollständige Historie mit neuem Tastensignal: 462/462 Werte, 10 Frames, 1500-Sekunden-Raster, vollständiger monotoner Transfer. Unabhängige vorhandene Archivdiagnose: drei Dateien, 462 Zeilen, Prüfsummen/Sequenzen/Umfänge/Inhaltskennung ohne Befund. Frühere Archivstände weiterhin vorhanden. Keine Setter/Starts/Stops über BLE, keine Uhr-/Funkänderung.

Die heutigen Kalenderantworten zeigen zwischen ihren jeweiligen RX-Zeitstempeln 5609,857 Sekunden Hostfortschritt und 5610 Sekunden Gerätefortschritt. Dies ist eine kurze Laufkontrolle, keine Driftkalibrierung oder Verifikation der Jahresbasis/Zeitzone. Rohbelege und private Auswertungen bleiben lokal. Kein Laufzeitcode geändert; keine Wiederholung bestandener synthetischer Tests.


### Freigegebene Umstellung auf 1-Sekunden-Advertising · 30.11.2026

Geschützter Vorbereitungsablauf erfolgreich: alle Einstellungen und 464 Historienwerte gelesen. Anschließender freigegebener Schreibablauf liest nochmals vollständig vor und nach dem Stopp; beide Historienreferenzen enthalten denselben geprüften Vollbestand. Parameterblock für ausschließlich Sendeintervall 30 → 1 Sekunde, 4 dBm erhalten. Zwischenprüfung, Save, Finish und finale acht Getter erfolgreich; Journalstatus verified, Geräteaufzeichnung App-Stopp, Aufzeichnungsintervall 1500 Sekunden. Separate Archivprüfung des gesicherten Bestands: drei Dateien/464 Zeilen ohne Befund. Kein BLE-Neustart der Aufzeichnung, keine Uhränderung.

Nach Abschluss 30 Sekunden ohne neues Tastensignal gewartet, anschließend genau ein normaler Einstellungsabruf: 8/8 Antworten, gelesenes Sendeintervall 1 Sekunde, Aufzeichnung weiterhin App-Stopp. Hostfrist wurde für diesen Auftrag nicht geändert. Empfang jeweils ohne Wiederaufnahmefehler fortgesetzt. Dies ist ein erster erfolgreicher unbeaufsichtigter Einstellungsabruf, kein Beleg für zuverlässige automatische Historienabfragen bei laufender Aufzeichnung. Kein neuer Laufzeitcode und keine Wiederholung bestandener synthetischer Tests.


## V0.9.13 · geschützte Uhrkorrektur vorbereitet

13 isolierte Uhrtests: unabhängige Jahreszuordnung beider Kandidaten, Ablehnung unvollständiger/alter/gestoppter/doppelter und manipulierter Belege, fester Kalenderrahmen/Schaltjahr/Berliner Ortszeit, DST-Grenzen und Jahresbereich, Quittungs-/Rücklesefehler ohne Wiederholung, dauerhafter unsicherer Ausgang, Einmaltoken/Ablauf/Gerätebindung, laufender Logger, voller Historienschutz/Änderungserkennung, exakt begrenzte Umfangsverweigerung, wörtliche Bestätigungsflags und Hostzeitsynchronisierung. Ausschließlich künstliche Identitäten und Kommunikationsobjekte.

Zwei gezielte API-Prüfungen bestätigen neue Routen, CSRF/Origin/Host und Auftragssperre, drei bestehende Auftragsprüfungen bestätigen Betrieb/Abbruch/Wiederaufnahme. JavaScript-Syntax bestanden; UI lediglich um Auftragsbezeichnungen ergänzt, keine vollständige Browserwiederholung. Keine Gesamtsuite erforderlich für diesen begrenzten Pfad.

Realer, rein lesender Abgleich des archivierten Originalmitschnitts: 464 vollständig dekodierte Werte, aktiver Status, 1500-Sekunden-Raster; Getterbasis 2000 passt mit 962 Sekunden zum letzten unabhängigen Geräte-Sekundenzähler. Basis 1980 widerspricht diesem Zeitkontext um rund 20 Jahre. NTP-Synchronisierung des Hosts rein lesend bestätigt. Noch kein echter Uhrsetter ausgeführt; kein Erfolg am Gerät behauptet.


## V0.9.14 · Initialstatus nach Batteriewechsel

15 gezielte Uhrtests bestanden. Zwei neue Fälle prüfen den exakten Initialstatus mit passendem frischem inaktivem Advertising und sperren andere Codes, veränderte Detailbytes, Nullzusammenfassung, aktive/veraltete oder fremde Pakete. Bestehender kompletter Schreibablauftest um Initialstatus erweitert: genau ein fest definierter Uhrsetter, erfolgreiches Rücklesen, Initialstatus separat gekennzeichnet und kein verifizierter GATT-Stopp behauptet. Originale vor und nach dem Schreiben im Journal nachgewiesen; Fehlprüfung bewahrt den Rücklesebeleg und bleibt uncertain. Gesperrte laufende Aufzeichnung bleibt gesperrt, ihr Einstellungsbeleg wird jetzt dennoch gespeichert. Zwei betroffene Tests nach zusätzlichen Belegassertionen nochmals bestanden, keine Gesamtsuite oder Browserwiederholung.

Realer Beleg: nach Batterietausch acht Getter erfolgreich dauerhaft gespeichert, GATT-Detailstatus 0 mit sonst leeren Details; Advertising meldet gestoppt. Der neue Wächter akzeptiert diesen gesicherten Originalbeleg mit zusätzlich rein lesend abgefragtem frischem Livezustand. Das ist keine echte Ausführung des neuen Uhrpfads oder Setters. Die bisherigen Uhrvorbereitungen wurden vor jedem Schreibbefehl gesperrt; keine Uhr geändert.


## V0.9.15 · Uhr mit Save/Finish

17 gezielte Uhrtests bestanden. Bestehende Abläufe prüfen nun genau Uhrsetter → Save → Finish mit Zwischenbeleg und finaler Zielzeit. Vier vollständige Szenarien: regulärer Stopp, abweichender Endkalender (uncertain), Initialstatus mit passendem Advertising und bekannte Nullzusammenfassung nach Commit ohne GATT-Stoppbehauptung. Zusätzliche Fälle bestätigen fortlaufende alte Uhr bis Save, sichtbaren Zielwert, Ablehnung dritter Kalender/zu später Prüfung sowie Abbruch ohne Fortsetzung/Wiederholung bei Setter-, Save- und Finish-Fehlern und geänderten Fremdparametern. Nach Korrektur eines im Test erkannten Initialstatuszweigs nur den betroffenen Test wiederholt; zusätzliche Zwischenstandassertion gezielt geprüft. JavaScript-Syntax bestanden. Keine API-Routen oder Anfrageformen geändert, keine Browser-Gesamtwiederholung.

Echte V0.9.14-Prüfung: Uhrvorbereitung nach frischem Empfang erfolgreich, dokumentierte Umfangsverweigerung mit akzeptiertem Datenverlust; eine positive Setterquittung, acht endgültige Getter, Kalender blieb beim alten laufenden Wert. Ablauf korrekt error/uncertain, Wiederaufnahme ohne gemeldeten Fehler, Rohbelege vor/nach erhalten. Dies ist kein erfolgreicher Uhrtest. Vollständige neue Folge mit Save/Finish noch nicht am Gerät ausgeführt; alter Auftrag wird nicht automatisch fortgesetzt.


## V0.9.16 · unabhängige Setter-/Getterjahre

Alle 17 gezielten Uhrtests bestanden. Encoder verweigert Getterbasis 2000; Hersteller-Schreibbasis 1980 ist separat. Fester synthetischer Schaltjahrsfall erwartet Schreibjahr 44 und unabhängig vorgegebenes Getterjahr 24 für 2024. Eine Getterantwort mit um 20 Jahren versetztem Kalender muss scheitern. Vollständige simulierte Abläufe verwenden fest vorgegebene Getterkalender statt Sendepayload als Rückleseantwort; prüfen getrennte Plan-/Journalbasen, Save/Finish, Initialzustand, Nullzusammenfassung und sämtliche vorherigen Fehlersperren. Keine weitere Gesamt-/Browserprüfung für die eng begrenzte Encoderänderung.

Echte V0.9.15-Ausführung: frische Vorbereitung, akzeptierte bekannte Umfangsverweigerung, Uhrsetter/Save/Finish jeweils einmal quittiert, vollständige Zwischen-/Endbelege. Vor Save alter Kalender sichtbar; danach Zielmonat/-tag/-uhrzeit, Jahresbyte jedoch um 20 kleiner als gesendet. Endprüfung korrekt error/uncertain, kein automatisches Wiederholen und keine Start-/Stop-Befehle. Neuer korrigierter vollständiger Geräteversuch noch ausstehend; Erfolg wird nicht behauptet.


### Erfolgreicher echter Uhrablauf · V0.9.16

Neue gerätegebundene Vorbereitung erfolgreich, bestehende ausdrückliche Verlustzustimmung und geprüfter Vollarchivbeleg weiter gültig. Setterbasis 1980 separat geprüft, Getterbasis 2000 aus Originalbeleg. Genau ein Uhrsetter, Save und Finish laut dauerhafter TX-/RX-Aufzeichnung mit jeweils erfolgreicher Quittung. Vollständiger Zwischenbeleg zulässiger Altwert bis Save; endgültige acht Getter bestätigen aktuellen deutschen Zielkalender und unveränderte Fremdparameter. Journal verified, Initialstatus separat ausgewiesen, kein GATT-Stoppnachweis behauptet. Keine Lese-/Wiederaufnahmefehler; anschließender rein lesender Livecheck frisch und Advertising gestoppt. Kein Start-/Stop-Befehl, keine Wiederholung. Frühere Archive und Zeitzuordnungen erhalten.

Keine erneute synthetische Testsuite: ausschließlich echte Prüfung des bereits gezielt getesteten unveränderten Codes und Dokumentation. Keine Dauerbetriebs-, automatische Historien- oder neue Aufnahmeabnahme aus diesem Uhrtest ableiten. Die bisherige Webanzeige beider Kalenderlesarten wird separat an den bestätigten Uhrbericht angepasst.


## V0.9.17 · Uhranzeige und Initialstatus-Startvorbereitung

32 betroffene Python-Prüfungen (17 Uhr, 15 Aufnahme) bestanden. Gemeinsamen Wächter für exakten Initialstatus, aktuelle ausgewählte Identität/Firmware und frisches inaktives Advertising extrahiert; bestehende Uhrsperren unverändert geprüft. Neue Aufnahmetests: belegter leerer Bestand/Einmalstart, Umfangsverweigerung nur mit Archiv plus zusätzlicher expliziter Bestätigung, Sperre für veralteten/veränderten Initialstatus und weiter pending bei Initialstatus nach ACK. Letzter Fall auch ohne neuen Start rein lesend nachgeprüft; unvollständige Rückabfrage bleibt gesperrt. Kein echter START gesendet.

JavaScript-Syntax und gezieltes VM-Anzeigewerkzeug bestanden: ungeprüfte Kandidaten ohne passenden Bericht erhalten; passender verifizierter Bericht zeigt Abfragezeitstand und historische Bestätigung. Fremde/uncertain/zeitlich unpassende Berichte sperren die vereinfachte Darstellung, Eingangsdaten bleiben unverändert. Den tatsächlich gespeicherten erfolgreichen Uhrbericht zusätzlich ohne Gerätezugriff in dieselbe Darstellung eingespeist, passend erkannt. Keine vollständige Browser-/Gesamtsuite für diese begrenzte Änderung. Echte neue Startvorbereitung und Aufnahmeprüfung stehen nach Dienstneustart noch aus.


### Echter Aufzeichnungsstart · V0.9.17

Ausdrücklicher Nutzerauftrag „Aufzeichnung starten“. Neue technische Vorbereitung: Detailstatus exakt 0, passendes frisches Advertising gestoppt, 1500-Sekunden-Intervall. Bekannte Umfangsverweigerung mit unbekanntem aktuellem Bestand und bestehender Verlustfreigabe behandelt; verifiziertes Altarchiv über Originaldaten geprüft. Neuer Einmaltoken und alle erforderlichen Start-/Verlustbestätigungen verwendet.

Genau ein START laut dauerhafter TX-/RX-Aufzeichnung, positive Quittung. Vollständiges anschließendes Rücklesen: GATT-Status 16, Intervall unverändert 1500 Sekunden, übrige Parameter unverändert; Journal recording, verification_source gatt_status. Kein Lese-/Wiederaufnahmefehler. Nach Wiederaufnahme zusätzlich rein lesender Livecheck: frische Pakete, Advertising zeichnet auf. Keine wiederholten Startbefehle, keine zusätzlichen Uhr-/Save-/Stop-Befehle. Neue vollständige Historienbasis oder automatisches Nachladen durch diesen Starttest noch nicht nachgewiesen. Unveränderten Code geprüft, keine Wiederholung der synthetischen Suite.


## V0.9.18 · neue Basis und ausdrückliche Zyklusauswahl

Echte neue Vollauslesung ohne Tastenaktion: 20/20 Werte, 1500-Sekunden-Raster, vollständiger Transfer, keine Lese-/Wiederaufnahmefehler. Vorhandene separate Archivdiagnose ohne Befund. Kalendergetter-/Historienkorrelation eindeutig Basis 2000; erster neuer Messzeitpunkt bei Interpretation gemäß zuvor programmierter Europe/Berlin-Uhr etwa 3,24 Sekunden vor der gespeicherten Startquittung. Dies ist eine neue Zykluskorrelation, keine rückwirkende Änderung oder pauschale UTC-Freigabe.

30 gezielte Python-Prüfungen für Basiswahl, Historienfortsetzungen, unveränderte Archive, atomare Auswahl/Persistenz, Ablehnung fehlender/zu kurzer/ungültiger Stände, Verzweigungen, beschädigte Auswahl, Schreibfehler, bisherige Überlappungs-/Exportintegrität, Automatik und Auftragsverwaltung bestanden. Neue API-Prüfung bestätigt CSRF, gültige Auswahl, ungültige Inhaltskennung, Auftragssperre und einmaligen automatischen Leser ohne dauerhafte Aktivierung. JavaScript-Syntax und gezieltes VM-Bedienwerkzeug für bestehende Auswahl, ungespeicherten Entwurf, eindeutige Fortsetzung sowie verfügbare/belegte Steuerung bestanden. Keine vollständige Browserprüfung für dieses kleine Formular.

Noch keine reale Auswahl gespeichert und kein neuer automatischer Lesetest ausgeführt. Nach Dienstneustart: neue geprüfte Basis ausdrücklich wählen, automatischen Lesepfad einmal prüfen; tatsächliches neues Anhängen und späteren Zeitplan separat nachweisen. Laufende Geräteaufzeichnung unverändert.


### Echter automatischer Lesepfad und Zeitplanfreigabe · V0.9.18

Neue geprüfte 20-Werte-Basis ausdrücklich über API ausgewählt. Einmaliger automatischer inkrementeller Lesepfad ohne Tastensignal erfolgreich: 40 empfangene Werte, davon 16 überprüfte Überlappungswerte und 24 neue; Gesamtstand 44, range. Ursprüngliches Präfix bezüglich Geräte-Sekunden, Rohwerten, Sequenz, Temperatur/Feuchte und Gerätekalender identisch; unabhängige Archivdiagnose vollständig ohne Befund. Gespeicherte Wahl bleibt am ursprünglichen Stand verankert und löst eindeutig zur Fortsetzung auf. Keine Lese-/Wiederaufnahmefehler; anschließender passiver Empfang frisch, Advertising zeichnet auf.

Anschließend ausdrückliche Nutzerfreigabe für Nachladen alle 30 Minuten. API-Konfiguration erfolgreich, aktivierter Zustand/Intervall/Zielbindung und gespeicherter nächster Termin auch auf Datenträger geprüft. Keine automatische Geräteänderung und kein weiterer Aufzeichnungsstart. Erster tatsächlicher Zeitplanlauf steht noch aus; keine Dauerbetriebsabnahme behauptet. Kein veränderter Laufzeitcode, keine wiederholte synthetische Suite für diese echte Prüfung/Dokumentation.


### Tatsächliche Zeitplanläufe und beobachteter Wiederanlauf · V0.9.18

Sieben geplante inkrementelle Aufträge seit Aktivierung als task.completed mit trigger automatic protokolliert, ohne Wiederaufnahmefehler. Gesamtstände 45, 46, 47, 48, 50, 51, 52; damit acht weitere Werte seit dem manuellen automatischen Lesetest mit 44 Werten. Sämtliche ursprünglichen 44 Werte bezüglich Geräte-Sekunden, Rohwerten, Sequenz, Temperatur/Feuchte und Gerätekalender identisch erhalten. Aktuelle Archivkette mit vorhandener separater Diagnose vollständig ohne Befund geprüft; gewählte Basis bleibt eindeutig.

Im selben Beobachtungsfenster ein application.started mit V0.9.18. Dienstjournal und Systemstartzeit bestätigen einen tatsächlichen Neustart des Hosts; drei danach geplante Abrufe selbstständig erfolgreich. Kein automatischer systemd-Neustart gezählt, Dienst aktiv/running mit ExecMainStatus 0. Ereignisablage enthält im geprüften Fenster keine error-Ereignisse oder receiver.stale; aktueller Livecheck frisch und zeichnet auf. Ursache/Art des Systemneustarts nicht kontrolliert; keine Stromausfallprüfung oder durchgehend unterbrechungsfreie Langzeitabnahme daraus ableiten.

Ausschließlich bestehende Logs/Archive/Status gelesen, keine neuen Gerätebefehle, keine Softwareänderung, kein zusätzlicher Neustart und keine wiederholte synthetische Suite. Rohbelege und genaue Zeitstempel privat gespeichert.


## V0.9.19 · Speicheranzeige aus gesichertem Stand

Elf gezielte Einstellungs-/API-Prüfungen bestanden: bestehende Decoder-/Ablaufregeln sowie historischer Umfang, gültiger Abfragezeitpunkt, rechnerische Differenz und weiterhin unbekannte freie Restdauer. Ungültige/negative/zu große Zähler, abweichendes Intervall und ungültiger Zeitstempel liefern keine Belegungsfelder. Optionaler Archivfehler blockiert die übrige Einstellungsanzeige nicht. JavaScript-Syntax und gezieltes VM-Anzeigewerkzeug bestätigen Zähler/Zeitpunkt, nominale Rechnung, Unsicherheitskennzeichnung, unbekannte/fehlerhafte Zustände und unveränderte Eingangsdaten. Keine Wiederholung kompletter Browser-/Gesamtsuiten.

Bestehenden Loggerdienst ausschließlich bei freiem Auftrag und mehr als einer Minute Abstand zum nächsten Termin neu geladen. Tatsächlich V0.9.19, frischer Empfang, Advertising zeichnet auf, 30-Minuten-Automatik und exakter nächster Termin erhalten. Neue Speicherantwort zeigt den gesicherten Umfang und remaining_seconds null. Zusätzliche strukturelle Metadaten-/Lesefehler im optionalen Teil gezielt geprüft; fälligen automatischen Auftrag vor abschließendem Laden beenden lassen, anschließend 53 Werte und unveränderten nächsten Termin bestätigt. Keine zusätzlichen Geräte-Schreibbefehle, keine geänderte Aufzeichnung und kein Hostneustart. Ursprüngliche Rohdaten bleiben unverändert.


## V0.9.23 · gespeicherte Ereignis-Messstellen

34 betroffene Python-Prüfungen bestanden: Ereignis-/Messstellen-/Klimaereignistests plus API-Filter. Neue Fälle prüfen Loggerwechsel, erhaltene explizite Altzuordnung, unveränderte Originaldateien, keine rückwirkende Legacy-Zuordnung, Filter vor Limit, vollständige passende CSV und ungültige/doppelte Parameter. Nach korrigiertem Testimport wurde nur der betroffene API-Test erneut ausgeführt.

Gezielte isolierte Browserprüfung `node tools/browser_smoke.mjs --event-sites`: sechs Prüfpunkte, echter gefilterter CSV-Download, Wiederherstellen aller Ereignisse und 390-Pixel-Ansicht bestanden; keine JavaScript-Ausnahmen oder externen Anfragen. Ein Fehler im Testausdruck wurde korrigiert und nur diese gezielte Browserprüfung wiederholt. Protokoll/Screenshot privat unter `test-results/browser-event-sites.json` und `test-results/event-sites-mobile.png`. Echter Dienst danach rein lesend auf Filter/CSV/Verlauf und erhaltenen Betrieb geprüft; kein echtes Testereignis angelegt.


## V0.9.24 · gemeinsame Statistik und Ereignisanzahl

63 betroffene Python-Prüfungen bestanden (`test_statistics`, `test_risk`, `test_site_selection`, `test_api`). Neue Fälle vergleichen Phasen exakt mit bestehender Auswertung, erzwingen einen einmalig konsumierbaren Datenstrom, erhalten Zuordnungsgrenzen und Originalwerte und prüfen passende Hostereignisfilter sowie fehlende/korrupte Zeitbasis. Gerätebericht bekommt ausdrücklich keine Hostereignisse; Originalexport bleibt bytegleich.

Gezielte isolierte Browserprüfung `node tools/browser_smoke.mjs --combined-statistics`: sieben Prüfpunkte, eine schmale Ansicht als Screenshot, keine JavaScript-Ausnahmen oder externen Anfragen. Gemeinsame Anzeige, Oberflächenannahme, Quellenabgrenzung, unveränderte Exportabfrage, verspätete Antwort nach Kriterienänderung und Hostereigniszahl geprüft. Ein Promise-Wartefehler im Test wurde korrigiert und nur diese Browserprüfung wiederholt. Private Protokolle: `test-results/statistics-combined-unit.log`, `test-results/browser-combined-statistics.json`, `private/combined-statistics-deployment.json`.


## Portabler Quellpaketbau

Drei gezielte Prüfungen `python3 -m unittest discover -s tests -p test_release.py -q` bestanden: ausschließlich committed öffentliche Dateien, kein unversionierter privater Inhalt, vollständige Datei-Prüfsummen, identische Pakete bei gleichem Commit/Werkzeugstand, kein Überschreiben und Abbruch bei erzwungener echter Konfiguration, lokalen Änderungen oder versioniertem Symlink. Synthetische Git-Repositories in temporären Verzeichnissen; kein Gerätezugriff oder Dienstneustart. Quellpaketbau hebt offene Hardware-/Plattformgrenzen nicht auf.


## Reale Namensänderung · 04.12.2026

Nach ausdrücklicher Nutzerbestätigung einmaliger geschützter Namenswechsel. Acht unterstützte Einstellungsblöcke frisch gesichert; vollständige Historie vor und nach bestätigtem Stopp erneut gesichert (je 140 Werte), beide Archive unabhängig ohne Befund geprüft. Originaljournal zeigt genau je einen TX/RX für Stop, Parameter, Save und Finish; keine automatische Wiederholung und kein START gesendet. Endgültiges Rücklesen bestätigt Namen und gestoppten Zustand, andere Parameter unverändert; frischer Hostempfang meldet ebenfalls gestoppt. Aufzeichnungsintervall weiterhin 1500 Sekunden.

Private Nachweise: `private/name-hardware-check-authorized-preparation.json`, `private/name-hardware-check-applied.json`, `private/name-hardware-check-verified.json` und originale Konfigurations-/Einstellungsbelege unter `data/device-settings`. Diese Dateien enthalten echte Gerätebelege und werden nicht veröffentlicht. Keine Softwareänderung, deshalb keine erneute Python-/Browser-Testserie. Ein späterer Aufnahmestart ist dadurch nicht autorisiert.


## V0.9.25 · Automatik nach inaktiver Leseablehnung

57 betroffene Python-Prüfungen (`test_auto_sync`, `test_history_jobs`, `test_gatt_protocol`, `test_api`) bestanden, einschließlich Statusweitergabe aus echter Antwortstruktur, Wartezustand ohne neue Versuche/Zähleränderung, Rückkehr zur aktiven Aufnahme, normale Behandlung anderer Fehler, weiterhin lesbarer gestoppter Logger ohne Ablehnung und Übernahme alter Zustandsdateien ohne Schemamigration. Der neue Auftragstest wurde nach Korrektur seines Leseauftrags separat erneut ausgeführt.

`node tools/check_auto_sync_wait_display.mjs` prüft Wartegrund, erhaltenen früheren Fehler und unterdrückten Countdown sowie Rückkehr zur normalen Terminanzeige. Kein Browsergesamtlauf für die einzelne Statuszeile. Laufenden Dienst geladen und Wartezustand mit frischem inaktivem Advertising ohne neuen Leseauftrag bestätigt; Termin und Fehlversuchszähler erhalten. Private Nachweise: `private/autosync-inactive-deployment.json`, ursprünglicher Prüflauf unter `test-results/autosync-inactive-unit.log` mit separat korrigiertem Auftragstest. Keine Geräte-Schreibbefehle und keine Änderung des Aufnahmestatus.


## V0.9.26 · Oberflächenüberarbeitung

Bestehende vollständige isolierte Browserprüfung: 45 Prüfpunkte/16 Screenshots erfolgreich. Gezielt `node tools/browser_smoke.mjs --redesign`: zwölf Prüfpunkte/fünf Screenshots für gruppierte Navigation, entlastete Übersicht, sichtbare Quellenkennzeichnung, passende Seitenkontexte, geschlossene seltene Aktionen, sichtbaren Automatikstatus, zugängliche aufklappbare Bedienung, sichtbare unbestätigte Geräteaktion, Hell/Dunkel, mobiles Menü/Escape/Fokus und 390 Pixel ohne Seitenüberlauf. Screenshots visuell geprüft; Farbwechsel und Reihenfolge der Kerninformationen nachgebessert. Nach Ergänzung der Warnsichtbarkeit final vollständig und gezielt geprüft; finaler alleiniger Gestaltungsdurchlauf regulär mit Exitcode 0 abgeschlossen.

Vorhandener API-Test `test_paths_assets_and_mime_types` bestanden. Bestehende HTML-IDs vollständig erhalten, keine Duplikate. API-/Geräteschreibpfade unverändert; keine Python-Gesamtsuite nötig. Neue Seite und SVG-/ICO-MIME über nginx geprüft; nach Dienstaktualisierung Empfang frisch, Aufnahme unverändert gestoppt, Automatikbindung/Termin und Wartezustand erhalten, kein neuer Geräteauftrag. Private Nachweise: `test-results/redesign-full-browser.log`, `test-results/browser-redesign.json`, Screenshots `test-results/redesign-*.png`, `private/redesign-deployment.json`.


## V0.9.27 · gemeinsame Auswahl für Auswertungen

Zehn gezielte Bedienprüfpunkte erfolgreich: direkt auf Statistik verfügbare Auswahl, keine versteckten Diagrammabfragen, passende Logger-/Presetbereiche, alte Berichte als veraltet, freie Zeiträume ohne vorherige Verlaufsnavigation, gleiche Auswahl für Feuchte/Export, kompakte Übersicht, funktionierende Verlauf-Schnellaktion, 390 Pixel ohne Überlauf und ausgeblendete Auswahl auf Einrichtungsseiten. Zwei Screenshots visuell geprüft. Vorhandener Webasset-/Favicon-MIME-Test bestanden; alte HTML-IDs vollständig und eindeutig erhalten.

Prüfgrenze: Die native Chromium-HTTP-Navigation zum isolierten lokalen Testserver blieb bereits bei `Page.navigate` hängen, auch ohne Seiten-JavaScript; der Server antwortete normalen HTTP-Clients gleichzeitig mit 200. Der geplante Browser-Gesamtlauf ist daher nicht bestanden/abgeschlossen. Keine Aussage über die genaue Umgebungsursache. Für die gezielte Prüfung wurden die echten lokalen HTML/CSS/JS-Assets eingebettet und die Browser-API-Aufrufe an einen isolierten temporären Anwendungsserver angebunden. Dabei wurden Testdaten statt echter Gerätedaten verwendet; Browser-HTTP-Transport, echte LocalStorage-Persistenz und kompletter Gesamtablauf sind damit nicht erneut abgenommen.

Die Teststartbedingung wartet nun auf vollständig beendete Initialisierung, damit Startabfragen der Übersicht nicht als Auswahlwechsel-Abfragen gezählt werden. Normaler Wiederholungsbefehl bei verfügbarem lokalem Browserzugriff: `node tools/browser_smoke.mjs --shared-selection`. Private Nachweise: `test-results/browser-shared-selection-offline.json`, `test-results/shared-selection-*.png`, `private/browser-shared-selection-offline.mjs`, `private/shared-selection-deployment.json`. Nach Laden des echten Dienstes HTML/JS und eindeutig einmalige Auswahlfelder geprüft; Empfang frisch, Aufnahme unverändert gestoppt und Automatikplanung erhalten.
