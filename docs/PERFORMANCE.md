# Performanceabnahme · erster Schritt V0.9.0

Messung am DeskPi am 27.11.2026, aarch64, Python 3.13.5. Kein Paket installiert, keine Logger-/Systemkonfiguration geändert. Alle Lastdaten sind synthetisch und entstehen ausschließlich in einem automatisch entfernten temporären Verzeichnis. Lokale JSON-Berichte unter `test-results/` bleiben außerhalb des Repositorys.

## Laufender Dienst

V0.8.7, zehn Sekunden Beobachtung ohne zusätzlich erzeugte HTTP-Last: 33,19 MiB RSS/Spitzen-RSS, 0,9 % eines CPU-Kerns und drei Threads. Momentaufnahme des realen Dienstes, keine Aussage über Tageslast, andere Rechner oder V0.9 nach Aktivierung. Beim anfänglichen Statusabruf keine Konfigurations-/Ereignisfehler.

## Eine Million Originalzeilen im isolierten Funktionsbenchmark

Deterministischer CSV-Bestand: 1.000.000 Zeilen, 96.888.482 Bytes, eine Minute Abstand, fehlende Temperaturwerte und eine Zeitlücke. Frische Prozesse seriell, warmer Dateibestand im temporären Speicher; höchstens 768 MiB virtueller Speicher und 120 CPU-Sekunden je Prozess. Gemessen werden CSV-Lesen, Verarbeitung und Ergebnisaufbereitung, keine tatsächlichen HTTP-Transfers oder Browserzeichnungen. Spitzen-RSS umfasst jeweils den gesamten Worker einschließlich Python.

| Vorgang | Laufzeit | Spitzen-RSS | Ergebnis |
|---|---:|---:|---|
| Diagramm vorher, V0.8.7 | 41,237 s | 309,6 MiB | 1.396 Grafikpunkte |
| Diagramm V0.9.0 | 36,923 s | 57,2 MiB | dieselben 1.396 Grafikpunkte |
| Statistik, unveränderter Algorithmus | 51,115 s | 19,9 MiB | 1.000.000 Originalzeilen |
| Feuchteauswertung, unveränderter Algorithmus | 28,422 s | 19,9 MiB | 1.000.000 Originalzeilen |
| Original-CSV aufbereiten, V0.9.0 | 25,707 s | 294,9 MiB | 96.888.485 Bytes mit BOM |

Diagramm: etwa 10,5 % kürzere Laufzeit und 81,5 % geringeres Spitzen-RSS. Jeder Wert ist ein einzelner Lauf, keine statistisch abgesicherte Verteilung. Nebenlast, Cache und Taktregelung können Laufzeiten beeinflussen. Eingabedatei und normalisierte vollständige Diagrammantwort haben vor/nach Änderung identische SHA256-Prüfsummen. Die Verdichtung erhält dieselben Extrempunkte, fehlenden Werte und Lücken; Original-CSV wird nicht verändert. Modellgrenzen behalten auch ihre bisherige JSON-Zahlendarstellung.

Der Speichergewinn entsteht durch kompakte Zeit-/Wertspalten statt einer Python-Liste pro Messpunkt. Min/Max werden aus den vorhandenen Verdichtungsblöcken übernommen, ohne zusätzliche vollständige Datenkopie. Das Verfahren hält weiterhin Spalten für den gesamten abgefragten Bestand; es ist keine unbegrenzt speicherkonstante Diagrammverarbeitung.

## Begrenzung zusätzlicher Last

Die vorhandene periodische Hauptaktualisierung im Browser startet erst eine neue Runde, wenn die vorige beendet ist. Das verhindert eine Auftragskette bei langsamer Antwort. Nach einem Fehler wird die Laufzeitsperre freigegeben; Aktualisierungsintervall und Pause in unsichtbaren Tabs bleiben erhalten. Manuelle Benutzerabfragen und separate Auftragsanzeigen sind dadurch nicht generell serialisiert.

## Noch offen

- 37 Sekunden für eine Million Zeilen sind für interaktives Nachladen weiterhin zu lang. Monats-/Zeitbereichsauswahl begrenzt kleinere Abfragen, ersetzt aber keine weitere Optimierung großer Zeiträume.
- Statistik und Feuchteanalyse laufen mit geringem RAM, benötigen für große Bereiche jedoch erhebliche CPU-Zeit. Unveränderte Bereiche wurden nach der Diagrammänderung nicht erneut gemessen.
- Der V0.9.0-CSV-Download puffert die fertige Ausgabe. V0.9.1 ersetzt diesen Weg wie unten beschrieben; reale Datenträger-/HTTP-Last und Speicherbedarf der jeweiligen Quelldaten bleiben zu prüfen.
- HTTP-Gleichzeitigkeit, Browserreaktion, kalte Datenträgerzugriffe, große reale Historienketten, Wiederanlauf und längerfristiger Betrieb stehen noch aus.
- Keine Messung oder Installation auf SMApi; dessen CPU/RAM und gemeinsamer Bluetooth-Adapter brauchen eine eigene Prüfung.
- V1.0 ist damit nicht abgenommen.

## Reproduzieren

```sh
python3 tools/benchmark_large.py --rows 1000000 --output test-results/benchmark-large.json
python3 tools/benchmark_large.py --rows 1000000 --modes chart --output test-results/benchmark-chart.json
node tools/check_background_refresh.mjs
```

Der Benchmark erzeugt ungefähr 93 MiB temporäre CSV und prüft vorher den freien Platz. Seine Berichte enthalten nur künstliche Daten/technische Aggregate. Der Vorher-Lauf entstand gegen den damaligen V0.8.7-Code; die obigen Befehle messen jeweils den aktuell vorliegenden Quellstand. Keine Notwendigkeit, den laufenden Dienst für den isolierten Werkzeuglauf anzuhalten.


## CSV-Vorbereitung V0.9.1

Derselbe Million-Zeilen-Bestand und dieselbe Dateilänge einschließlich BOM (96.888.485 Bytes):

| Verfahren | Laufzeit | Spitzen-RSS |
|---|---:|---:|
| Bisheriger String-/Bytepuffer | 25,707 s | 294,9 MiB |
| Private temporäre Datei und blockweises Lesen | 27,647 s | 19,8 MiB |

93,3 % weniger Spitzen-RSS, dafür in diesem Einzellauf rund 7,5 % bzw. 1,94 Sekunden längere Vorbereitung/Weiterverarbeitung. Gleicher Eingabebestand und identische CSV-Inhaltsprüfsumme; UTF-8-BOM und Länge zusätzlich geprüft. Kein schnellerer Export behauptet. Eine Million Zeilen bleiben eine merkliche Wartezeit.

Der Vergleich verwendet den temporären Speicher unter `/tmp` (tmpfs). Der tatsächliche Dienst verwendet eine automatisch entfernte Datei unter `runtime` auf der vorhandenen ext4-Ablage; diese Schreibfreigabe ist bereits vorhanden. Reale SSD-Schreib-/Lesekosten und HTTP-Transfer wurden nicht gemessen. Dateisystemcache und tmpfs-Dateiinhalte belegen zusätzlich Speicher außerhalb des Worker-RSS. Die Verbesserung bezieht sich daher auf Prozess-RAM und vermeidbare vollständige String-/Bytekopien, nicht auf entsprechend gesunkenen gesamten System-RAM.

Maximal 256 MiB pro CSV und ein CSV-Auftrag gleichzeitig begrenzen die zusätzliche temporäre Last. Die 64-MiB-Reserve wird beim Start und ungefähr je MiB nachgeführt, ist aber keine Reservierung gegenüber anderen Anwendungen. Größere Datenbereiche müssen aufgeteilt werden. Quellendatenströme schließen vor der Übertragung; die temporäre Datei schließt auch bei Abbruch.

```sh
python3 tools/benchmark_large.py --rows 1000000 --modes spooled_export --output test-results/benchmark-spooled-export.json
```

Der unveränderte Modus `export` bleibt als Vergleich des früheren Ausgabeverfahrens verfügbar. Im API-Dienst wird er für CSV-Downloads nicht mehr verwendet.


## Identische Diagrammabfragen V0.9.4

Derselbe isolierte Million-Zeilen-Bestand: erste Aufbereitung mit Quellenprüfung 39,739 Sekunden, drei unveränderte Wiederholungen 758,912 / 757,479 / 757,479 ms. Normalisierte vollständige Diagrammantwort weiterhin identisch zum vorherigen Vergleich, 1.396 Grafikpunkte. Ein Eintrag umfasst 118.264 Bytes (115,5 KiB); gemessenes Worker-Spitzen-RSS etwa 56,9 MiB.

Der erste Abruf wird dadurch nicht schneller und kostet zusätzlich Quellenabgleich. Die Wiederholung erspart Parsing, Klimaberechnung und Verdichtung, liest aber weiterhin alle relevanten Quellbytes für SHA256. Reine Dateizeitstempel erwiesen sich bei schnellen Änderungen als unzureichend und werden deshalb nicht alleine als Gültigkeitsnachweis verwendet.

Diese Einzellaufmessung betrifft eine synthetische CSV im temporären warmen Dateibestand mit anschließend drei Wiederholungen, nicht Proxy-/HTTP-Latenz, native Monatsablagen oder SSD-/Dauerlast. Sie belegt keinen allgemeinen Faktor für andere Geräte und Datenmengen. Die früheren Ausgaben und die Eingabedatei besitzen dieselben Vergleichs-Prüfsummen.

Wichtig für die Bedienung: Nur identische cachefähige Zeiträume profitieren. Gleitende aktuelle Hostfenster sowie neue/geänderte Daten benötigen weiterhin Berechnung; aktuelle Fenster umgehen den Cache, um unnützen Hashaufwand bei ständig wechselnder Endzeit zu vermeiden. Gerätehistorien behalten ihre reguläre Verifikation. Kalte große Abfragen und große Statistik bleiben offen.

Der Cache speichert höchstens acht fertige JSON-Antworten mit insgesamt 4 MiB und kleinen Schlüssel-/Hashmetadaten. Quellenabgleich höchstens 4.096 Dateien/256 MiB, sonst bisheriger ungecachter Weg. Cachefähige Aufbereitungen werden seriell behandelt; die Statusabfrage kann den Cachezustand dabei unabhängig lesen. Kein zusätzlicher Dienst oder Datenbankcache.

```sh
python3 tools/benchmark_large.py --rows 1000000 --modes cached_chart --output test-results/benchmark-cached-chart.json
```

`/api/status.chart_cache` zeigt Sitzungstreffer, Fehlschläge der Wiederverwendung und belegten Antwortspeicher. Die JSON-Antworten des eigentlichen Diagrammendpunkts erhalten keine zusätzlichen Cachefelder.


## Loopback-HTTP mit Monatsdateien auf ext4 · V0.9.5

Ein separater Testserver mit leerer, eigener Konfiguration verarbeitet 1.000.000 künstliche Hostzeilen im nativen Schema 2, verteilt auf 23 Monatsdateien. Ablage und temporärer CSV-Export liegen unter einem automatisch entfernten Verzeichnis auf dem vorhandenen `/home/mac`-ext4-Dateisystem. Eingaben werden vor dem Serverstart geschrieben/fsync und zur Referenzprüfung gelesen: warmer Dateibestand, kein Cold-Disk-Test. Keine BLE-Verbindung, kein Zugriff auf echte Messdateien und kein Eingriff in den produktiven Dienst.

| Messung | Ergebnis |
|---|---:|
| Erste HTTP-Diagrammabfrage | 53,055 s |
| Gleichzeitig gestartete identische Anfrage, wartend | 54,199 s |
| Drei weitere identische HTTP-Abfragen | 1,207 / 1,231 / 1,223 s |
| Cachezähler nach diesen Anfragen | 1 Miss, 4 Hits |
| Punkte je Antwort | 1.396 |
| Acht frühe HTTP-Statusstichproben während der ersten Anfrage | 2,560–11,294 ms |
| Vollständiger CSV-Download über HTTP | 49,004 s |
| Davon Vorbereitung bis Antwortheader | 47,666 s |
| CSV-Länge einschließlich BOM | 153.888.554 Bytes, ca. 146,8 MiB |
| Worker-RSS nach Diagramm / CSV | jeweils ca. 33,7 MiB |
| Worker-Spitzen-RSS über den gesamten Ablauf | ca. 67,6 MiB |

Parallele und wiederholte Diagrammantworten stimmen bytegleich überein. Der CSV-Client liest blockweise und prüft Länge/SHA256 gegen die vorher zusammengeführten künstlichen Original-Monatsbytes einschließlich BOM/einmaligem Kopf. Somit keine vollständige Downloadkopie im Client-RAM. Der HWM-Wert über alle Phasen erlaubt keine separate isolierte CSV-Peak-Aussage.

Diese Zahlen sind nicht direkt mit dem früheren Funktionsbenchmark einer einzigen 96-MB-CSV vergleichbar: hier native Zusatzspalten, Monatsdateien, tatsächliche HTTP-Verbindungen und die reguläre Hostzeitprüfung. Die acht Statusstichproben stammen aus dem frühen Teil der noch laufenden kalten Anfrage, nicht aus einer lückenlosen Überwachung der gesamten Laufzeit. Kein Nachweis für LAN-/Proxy-/Browserlatenz, laufende BLE-Aufnahme, NTP-/Datenträgerfehler oder mehrstündige Last. Erste große Abfragen bleiben deutlich zu langsam für eine allgemeine Performanceabnahme.

### Behobene Schreibblockade

Vor der Änderung hielt ein geöffnet bleibender Host-Leser den LiveStore-Lock über die gesamte Iteration: eine parallel gestartete Speicherung wartete bis zum Schließen des Lesers. Jetzt werden kurz Dateiliste, Identität und vollständige Präfixgrößen erfasst; danach darf der Schreiber weiterarbeiten. Der Leser verarbeitet nur diesen Stand. Speicherbedarf wächst nicht um eine zweite vollständige CSV-Kopie.

Eine gezielte Parallelitätsprüfung hält den Leser absichtlich nach seiner ersten Zeile an und bestätigt, dass eine neue Speicherung trotzdem abschließt; diese Zeile erscheint erst im nächsten Abruf. Monatswechsel, Dateiersetzung/-verkürzung und beschädigter Dateischluss sind separat geprüft. Das belegt die lokale Schreib-/Lesekonkurrenz, nicht echte Funkaufnahme während des Million-Zeilen-HTTP-Laufs.

### Werkzeug

```sh
python3 tools/benchmark_http.py --rows 1000000 --output test-results/benchmark-http-million.json
```

Der Helfer erzeugt ausschließlich künstliche Daten in einem eigenen Verzeichnis unter `test-results/`, startet einen eigenen Server auf einem freien Loopback-Port, begrenzt dessen virtuellen Speicher auf 768 MiB und CPU auf 180 Sekunden und beendet nur diesen eigenen Prozess. Vorheriger Platzcheck, keine Pakete/Systemkonfiguration. Bei ausbleibendem geordnetem Ende beendet er ausschließlich sein selbst erzeugtes Kind zwangsweise. Die temporären Testdaten werden entfernt, der gewählte JSON-Bericht bleibt lokal.

Bei sehr kleinen Datensätzen kann die erste Anfrage vor dem zweiten Start bereits fertig sein; `parallel_overlap_observed` kennzeichnet, ob eine laufende Aufbereitung beobachtet wurde. Der Kleinstmengen-Zweig wurde mit einer Zeile separat erfolgreich geprüft. Die größte Messung wurde nicht wegen dieser reinen Werkzeugkorrektur wiederholt.

## CSV-Zeilenprüfung V0.9.6

Profil einer nativen Host-Diagrammabfrage mit 30.000 künstlichen Zeilen: Die Prüfung auf fehlende Spalten erzeugte 480.000 Generatoraufrufe. Der direkte Mitgliedschaftstest auf `None` in den CSV-Werten vermeidet diese Aufrufe. Zusätzliche Spalten, fehlende Spalten und ungültige Zeitstempel werden weiterhin abgewiesen; leere Messwertfelder bleiben zulässig. Originaldateien und Ausgabeformate bleiben unverändert. Die Zeitstempelverarbeitung wurde nicht umgebaut.

Vergleich am DeskPi am 30.11.2026: je drei serielle Durchläufe mit 50.000 künstlichen nativen Hostzeilen in einer Monatsdatei, warmer Dateibestand, Median einschließlich CSV-Lesen und Ergebnisaufbereitung. Kein HTTP-/BLE-/Proxy- oder Dauerlasttest. Messhelfer: `python3 tools/benchmark_csv_validation.py --output test-results/validation.json` (Vorherlauf mit V0.9.5, Nachherlauf mit V0.9.6).

| Vorgang | Vorher | Nachher | Verkürzung |
|---|---:|---:|---:|
| Diagramm | 2,3465 s | 2,2525 s | 4,0 % |
| Statistik | 3,0628 s | 2,9646 s | 3,2 % |
| Feuchteauswertung | 1,8500 s | 1,7203 s | 7,0 % |
| CSV-Vorbereitung samt Prüfsumme | 1,8994 s | 1,8265 s | 3,8 % |

Die SHA256-Signaturen aller vier vollständigen Ergebnisse stimmen vorher/nachher überein. Die kleine Stichprobe belegt keine allgemeine Laufzeitgarantie und ersetzt nicht die noch offene Optimierung großer kalter Abfragen. Kein zusätzlicher Zeitstempelcache oder RAM-Gesamtbestand eingeführt. Vier zusätzliche Integritätsprüfungen decken beide CSV-Leser ab.

## Schlankeres CSV-Einlesen V0.9.7

Host- und Simulationsleser nutzen einen gemeinsamen validierenden `csv.reader` statt `csv.DictReader`. Der Leser prüft die vollständige Kopfzeile und jede Spaltenanzahl, bevor er das bisherige Zeilendictionary erzeugt. So entfallen die pro Zeile wiederholte Kopfzeilenverwaltung und die nachträgliche Suche nach fehlenden Spalten. CSV-Quoting, mehrzeilige Textfelder, Leerzeilen, Zeitvalidierung und die vorhandenen Fehlermeldungen bleiben erhalten. Originaldaten werden nicht verändert; das Streaming und die begrenzten Host-Lesestände bleiben bestehen.

Vergleich am DeskPi am 30.11.2026 mit denselben 50.000 künstlichen Hostzeilen und drei seriellen Durchläufen je Variante/Vorgang, Median einschließlich Einlesen und Ergebnisaufbereitung. Die Referenz nutzt den unveränderten V0.9.6-Leser im selben Prozess. Der vorhandene Helfer `tools/benchmark_csv_validation.py` kann auf beiden Versionsständen für getrennte Vergleichsläufe verwendet werden.

| Vorgang | V0.9.6-Leser | V0.9.7-Leser | Verkürzung |
|---|---:|---:|---:|
| Diagramm | 2,2658 s | 1,9443 s | 14,2 % |
| Statistik | 2,9790 s | 2,6470 s | 11,1 % |
| Feuchteauswertung | 1,7298 s | 1,4361 s | 17,0 % |
| CSV-Vorbereitung samt Prüfsumme | 1,8510 s | 1,5286 s | 17,4 % |

Alle vier vollständigen Ergebnissignaturen stimmen überein. Warmer Dateibestand und kleine Stichprobe; keine neue Million-Zeilen-/HTTP-Lastmessung und keine Aussage über BLE, SMApi oder Dauerbetrieb. Ein versuchsweiser Umbau der Diagramm-Extremsuche wurde wegen geringen Vorteils nicht übernommen. Die Diagrammberechnung bleibt unverändert.

## Erneute HTTP-Millionenprüfung V0.9.7 · 30.11.2026

Erneuter isolierter Lauf auf dem DeskPi mit einer Million künstlichen nativen Hostzeilen in 23 Monatsdateien. Der Messhelfer prüft den Status nun über die gesamte Erstabfrage: 0,25 Sekunden Pause zwischen abgeschlossenen Stichproben, jeweils maximal fünf Sekunden Socket-Inaktivität für Statusantworten. Startzeit und Latenz jeder Stichprobe stehen im lokalen JSON-Bericht. Bei sehr kurzen Abfragen sind null Stichproben zulässig; das bedeutet keinen Nachweis der Erreichbarkeit unter Last. Die vollständigen Stichproben werden nicht mehr ins SSH-Terminal ausgegeben.

| Vorgang / Messgröße | Ergebnis |
|---|---:|
| Diagramm, erste HTTP-Anfrage | 43,967 s |
| Gleichzeitig angefragtes identisches Diagramm | 45,106 s |
| Drei identische Wiederholungen | 1.200,157 / 1.210,660 / 1.201,445 ms |
| Statusstichproben während der Erstabfrage | 146 |
| Erste / letzte Statusstichprobe ab Anfragestart | 0,064 / 43,781 s |
| Statuslatenz Median / 95. Perzentil / Maximum | 38,295 / 110,051 / 432,469 ms |
| Vollständiger CSV-Transfer samt Client-Prüfsumme | 39,768 s |
| CSV-Antwortbeginn nach vollständiger Vorbereitung | 38,436 s |
| CSV-Länge einschließlich BOM | 153.888.554 Bytes |
| Prozess-Spitzen-RSS über sämtliche Phasen | 67,64 MiB |

Das 95. Perzentil verwendet den aufgerundeten Rang. Die 146 Statusantworten waren erfolgreich und decken auch die CPU-intensive Diagrammphase ab; dies ist eine Stichprobenmessung, keine garantierte maximale Latenz im Dauerbetrieb. Ein Cache-Build, vier Treffer, keine instabilen Eingaben; 1.396 Grafikpunkte. Die vollständigen SHA256-Signaturen von Diagrammantwort und CSV stimmen sowohl mit den synthetischen Originalen (CSV) als auch mit dem gespeicherten V0.9.5-Millionenbericht überein. Beide CSV-Längen sind gleich. Allein die Mess- und Dokumentationswerkzeuge wurden in diesem Schritt geändert, keine neue Laufzeitversion.

V0.9.5 lag im früheren Lauf bei rund 53 Sekunden für das erste Diagramm und 49 Sekunden für den CSV-Transfer. Die neuen Werte sind eine weitere Einzelmessung mit verändertem Status-Abtastverfahren und möglicher Nebenlast; daraus folgt keine allgemeine Geschwindigkeitsgarantie. Große Erstabfragen bleiben für interaktive Nutzung langsam.

Zusätzlich wurde der Ein-Zeilen-Zweig erfolgreich geprüft: kein künstlich erzwungener Parallelitätsnachweis, keine Statusstichprobe, bytegenauer 313-Byte-CSV-Download. Temporäre Datensätze und eigene Testprozesse sind beendet/entfernt; Berichte bleiben lokal unter `test-results/`. Echter Logger und laufender Dienst wurden nicht verändert. Weiter offen: Proxy, reale BLE-Last, kalte Datenträgerzugriffe, Stromausfall und Dauerbetrieb; keine SMApi-Abnahme.

## Blockweise CSV-Kodierung V0.9.8 · 30.11.2026

Die temporäre CSV-Vorbereitung verwendet einen zusätzlichen, auf 64 KiB begrenzten Binärpuffer und den UTF-8-Textencoder der Standardbibliothek. Damit erfolgen Kodierung und Budgetprüfung blockweise statt über Python-Aufrufe für jede einzelne Zeile. Der Rohdatenbestand wird weiterhin zeilenweise verarbeitet. Eine einzelne außergewöhnlich große CSV-Zeile kann wie bisher größer als der Puffer sein.

Vergleich mit dem unveränderten V0.9.7-Export im selben Prozess: 50.000 künstliche native Hostzeilen, je drei serielle Durchläufe, warmer Dateibestand. Median einschließlich CSV-Lesen, temporärer Vorbereitung und anschließender vollständiger Prüfsumme: vorher 1,4871 s, nachher 1,3732 s (7,7 % kürzer). Vollständige CSV-SHA256-Signaturen identisch. Keine neue Million-Zeilen- oder HTTP-Lastmessung für diesen Schritt; die vorherigen V0.9.7-Messwerte oben bleiben diesem Versionsstand zugeordnet. Reproduzierbar über den Exportteil von `tools/benchmark_csv_validation.py` auf den beiden Versionsständen.

Vollständiges Flushen einschließlich Größen-/Platzprüfung erfolgt vor erfolgreichen Downloadheadern. Das 256-MiB-Limit, die 64-MiB-Platzreserve, private temporäre Datei, genau einmaliges Schließen der Datenquelle und Fehlerbereinigung bleiben erhalten. Zehn gezielte Funktions-/API-Prüfungen bestanden, darunter mehrblockiges Unicode-/Quoting-CSV am exakten Größenlimit, Ablehnung bei einem Byte Überschreitung, Fehler beim letzten Pufferflush sowie Transport-/Parallelitätsfehler. Der zusätzliche Puffer ist begrenzt; ein unveränderter Gesamt-Prozess-Spitzen-RAM wurde für V0.9.8 nicht neu gemessen.

## Parallelität von Empfänger und HTTP-Lesern · V0.9.10

Isolierter Lauf am 30.11.2026 auf dem DeskPi: 100.000 künstliche native Zeilen in einer Monatsdatei, zugleich Diagramm, Statistik und CSV über einen eigenen Loopback-Server. Alle drei CSV-Präfixe sind vor der ersten zusätzlichen Speicherung erfasst; danach keine künstliche Leserpausierung. Während laufender Leser wurden 70 synthetische Empfänger-Callbacks über den regulären Append-/fsync-Pfad dauerhaft gespeichert. Synthetische Zeit jeweils 60 Sekunden weiter, reale Pause zwischen abgeschlossenen Callback-Runden 50 ms; deutlich beschleunigte Testzuführung ohne Scanner und Funkbetrieb.

- Drei HTTP-Laufzeiten einschließlich Parallelkonkurrenz: Diagramm 13,532 s, Statistik 13,882 s, CSV 13,922 s.
- Callback-Median 102,749 ms, Maximum 674,576 ms; alle 70 Speicherungen endeten bei noch aktiven CSV-Lesern.
- 14 Statusstichproben während dieser Last, maximal 151,7 ms.
- Laufende Diagramm-/Statistikantworten enthalten jeweils genau 100.000 Werte; ursprünglicher CSV-Download und ursprüngliches Dateipräfix stimmen bytegenau überein.
- Folgeabfrage enthält alle 100.070 Werte; der spätere CSV-Download entspricht ebenfalls exakt dem vollständigen Dateibestand.

Diese Einzelmessung prüft gleichzeitige Speicherung und konsistente Leser im eigenen Prozess, keine garantierten Latenzen. Kein RAM-Vergleich, keine reale Funk-/Proxy-/Dauerlast und kein Stromausfalltest; synthetische Callbacks ersetzen keine BLE-Hardwareabnahme. Der echte Dienst wurde nur auf Status gelesen und blieb unverändert. Messhelfer und Prüfgrenzen siehe `docs/TESTS.md`; für diesen Schritt ist kein neuer Dienstneustart notwendig.

## Kurze Beobachtung des echten Dienstes · V0.9.10

Am 30.11.2026 wurde der laufende DeskPi-Dienst 120,010 Sekunden lang rein lesend beobachtet: 25 Stichproben mit jeweils GET `/api/status` und `/api/live`, etwa fünf Sekunden Pause zwischen den Runden. Prozesswerte stammen aus `/proc` des anhand Skript, Datenwurzel und Startkennung geprüften Serverprozesses. Die geringe Last dieser Statusabfragen ist in den Messwerten enthalten.

| Messgröße | Beobachtung |
|---|---:|
| HTTP-/Prozesslesefehler | 0 |
| Stichproben mit gemeldetem Ablage-/Empfänger-/Warnfehler | 0 |
| Beobachteter Dienstneustart | keiner |
| Maximale Statuslatenz | 45,675 ms |
| RSS Anfang / Ende / Maximum | 34.140 / 34.152 / 34.152 KiB |
| RSS-Veränderung | +12 KiB |
| CPU-Mittel, bezogen auf einen Kern | 1,0 % |
| Maximale Threadzahl einschließlich HTTP-Proben | 4 |
| Empfängerzustand / Frische | receiving, 25 von 25 Stichproben frisch |
| Zählerzuwachs empfangener Aussendungen / gespeicherter Werte | 3 / 2 |

Damit ist im kurzen Beobachtungsfenster tatsächlicher laufender Advertising-Empfang samt Zuwachs des Speicherzählers sichtbar. Die Zähler stammen aus dem Dienst; es wurde keine zusätzliche unabhängige Funkaufzeichnung oder Prüfung aller realen CSV-Zeilen ausgeführt. Unterschiedliche Empfangs-/Speicherzähler ergeben sich aus der getrennten Speicherung im konfigurierten Zeitraster. Keine neuen BLE-Befehle, Konfigurationsänderungen, künstlichen realen Messwerte oder Dienststeuerung.

Dies ist eine kurze Momentaufnahme mit geringer Zusatzlast. Sie beweist weder Speicherleckfreiheit noch Langzeitstabilität oder Empfang unter großen gleichzeitigen Abfragen. Echte kombinierte BLE-/Proxy-Last, längerer Dauerbetrieb, Stromausfall und SMApi bleiben offen. Messhelfer: `tools/observe_service.py`; lokale Berichte unter `test-results/`, keine Veröffentlichung realer Messdaten oder Gerätekennungen.

## Begrenzte Leseprüfung am echten Hostbestand · V0.9.10

Am 30.11.2026 wurden am laufenden DeskPi-Dienst für 90 Sekunden Verlauf, Statistik und Original-CSV wiederholt über den direkten Loopback-Zugang gelesen. Der echte Hostbestand lag bei rund 1,7 MiB und 11.227 Werten zu Beginn. Zwischen abgeschlossenen Runden lagen drei Sekunden Pause; keine gleichzeitige künstliche Lastdatenzuführung. Der Helfer begrenzt diese Prüfung auf höchstens 4 MiB vorhandene Quelle, 16 MiB Antwort und fünf Minuten nominelle Laufzeit.

19 vollständige Abfragerunden waren erfolgreich. Maximale HTTP-Laufzeiten inklusive Antwortlesen: Verlauf 650,645 ms, Statistik 703,854 ms, CSV 481,425 ms. Der letzte Export enthielt 11.228 Werte. Jede CSV-Antwort wurde im Format des Originalexports mit dem entsprechenden Präfix der lokalen Originalzeilen verglichen; alle Signaturen stimmen überein. Die getrennten Abfragen dürfen bei natürlichen Speicherungen unterschiedliche, monoton wachsende Anzahlen enthalten.

In einer Abfragerunde stieg der natürliche Empfangszähler. Der Speicherzähler stieg während keiner einzelnen Runde; der zusätzliche dauerhaft gespeicherte Wert erschien zwischen den Runden. Damit wurde Empfang im Abfragefenster beobachtet, jedoch kein spezifischer Nachweis einer realen Speicherung genau während eines aktiven CSV-Lesers erbracht. Diesen Fall deckt bisher nur der separate synthetische Paralleltest ab.

Die zusätzliche 120-Sekunden-Ressourcenbeobachtung endete vorzeitig mit SIGTERM und lieferte keinen vollständigen Bericht; sie wird nicht als Messung gewertet. Der echte Dienst blieb erreichbar. Eine ergänzende einzelne Abfragerunde mit vorher/nachher verifiziertem Prozess ergab: 2,182 s Gesamtmessfenster, RSS 39.984 → 40.136 KiB, CPU-Mittel 51,521 % eines Kerns während dieser kurzen Runde. Prozess-Spitzen-RSS seit Dienststart 42.624 KiB; das ist kein isolierter Spitzenwert der Runde. Alle drei Ergänzungsabfragen und ihr Exportvergleich erfolgreich, keine Konfigurations-/Ereignisfehler gemeldet. Diese kurze aktive Ressourcenprobe ersetzt keinen vollständigen Ressourcenverlauf oder Dauerlastnachweis.

Kein Loggerbefehl, kein Scannerstart, keine Konfigurationsänderung und keine künstlichen Daten im realen Bestand. Authentifizierter echter Proxyzugriff, Großbestand unter realem Funkbetrieb und längerer Dauerbetrieb bleiben offen. Die realen Berichte bleiben lokal unter `test-results/`.

## Prioritätsentscheidung vom 30.11.2026

Der Nutzer akzeptiert die bisherige Geschwindigkeit vorerst. Weitere Beschleunigung großer Erstabfragen ist kein V1.0-Blocker. Die gesonderte authentifizierte Proxy-/Endgeräteabnahme entfällt; `/klima/` soll ohne Anmeldung nutzbar sein. Frühere offene Punkte in den Messberichten dokumentieren den damaligen Stand. Vorrang haben nun Geräteuhr, Funkmodus/Long Range und zuverlässiger automatischer Historienzugriff.
