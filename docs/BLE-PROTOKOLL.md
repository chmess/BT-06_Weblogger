# BLE-Protokollstand · V0.4.4-dev

## Belege

Herstellerreferenz: [TZONE-Team/BTLogger-Android](https://github.com/TZONE-Team/BTLogger-Android), untersuchter Git-Baum `7a0a96f64aea40aadb5c4a980b45da6412f66d56`. Entwicklungsunterlage: [DevelopDoc v3.0](https://github.com/TZONE-Team/BTLogger-Android/blob/master/Bluetooth%20Temperature%20Data%20Logger%20(Android)-DevelopDoc_v3.0.pdf). Android-Beispiele `Config.java` und `Scan.java` geprüft. PDF lokal ausgewertet, nicht ins Repository kopiert.

Die SDK-Dokumentation nennt BT06 neben mehreren anderen Modellen. Sie beschreibt getrennte Android-DataManager/ConfigManager, Unlock, Start/Stop, Alarm-/Aufzeichnungs-/Broadcastparameter. Die Funktionstabelle unterscheidet Modellfamilien; z. B. ist PDF-Parametrierung für BT06 dort nicht unterstützt. Eine SDK-Funktion ist kein Beweis für die konkrete Firmware und liefert allein keine verifizierte rohe BLE-Befehlsfolge.

Im untersuchten Repository-Baum wurde keine explizite Wiederverwendungslizenz gefunden. SDK-Binärdateien und Beispielcode werden deshalb weder übernommen noch ausgeliefert. Ein eigener, auf überprüften Protokollbelegen beruhender Treiber ist vorzusehen. Private Referenzprojekte sind ebenfalls nicht enthalten.

## Fähigkeitsmatrix

Lokale Gerätefotos vom 21.11.2026 zeigen die Modellaufschrift BT06 und „BLE Temp & RH Data Logger“. Der QR-Code führt zu `http://www.tzonedigital.com/app_download/btlogger_en-us.html`, das auf `https://d.tzonedigital.com/` weiterleitet. Ein 30-Sekunden-Scan auf dem DeskPi fand `TempHumLogger` mit der Aufkleber-Kennungsfolge in den Manufacturer-Daten. Serienkennung, BLE-Adresse und Rohdaten bleiben unter `private/`; Fotos am Originalort. Frühe GATT-Versuche endeten mit Timeout; später gelang das Inventar im dokumentierten kurzen Standard-BLE-Fenster. Kein Pairing ausgeführt; Advertising kündigt Firmware 2.05 an.

| Funktion | Softwarestand | Konkreter BT06 |
|---|---|---|
| Advertising-Inventar, UUID/Rohfelder/RSSI | optionales Bleak-Werkzeug vorhanden | am lokalen BT06 erfolgreich |
| GATT-Services/Properties | explizite kurzzeitige Verbindung implementiert | im Standard-BLE-Fenster erfolgreich, ohne Pairing |
| Betriebssystem-Kopplung | nur ausdrücklicher `pair=True`-Auftrag | Notwendigkeit/Agent/PIN offen |
| Geräte-ID/Modell/Firmware | Advertising-Decoder 2.05 | ID zu Foto passend, angekündigte Firmware 2.05 |
| Live T/rF | belegter Advertising-Decoder | realer Empfang dekodiert und als CSV gespeichert |
| Historienblöcke/Index/Uhrbasis | Streamparser, sicherer CSV-Import und UI in V0.3.0-dev | vollständige Übertragung geprüft; Gerätezeit versetzt, Offset nicht verifiziert |
| Zugangsschlüssel/Unlock | keine Befehle | offen |
| Gerätekonfiguration/Start/Stop/Löschen | keine Befehle | offen |

Die GATT-Diagnose liest keine Characteristic-Inhalte, registriert keine Notifications und sendet keine Logger-Konfigurationsbefehle. Die Suche verwendet den normalen BlueZ-Scan (kann Scan Requests senden), keine stille passive Erfassung. „Lesend“ bezeichnet hier die nicht veränderten Loggerparameter und Historien. Betriebssystem-Kopplung ist eine gesonderte, ausdrücklich angeforderte Aktion und kann Bondingdaten im OS/Peripheriegerät hinterlassen.

## Nächste Hardwareprüfung

1. Exaktes Modell und Firmware belegen, Gerät bewusst auswählen; kein Name-/USB-ID-Raten.
2. Advertising und GATT-Inventar privat dokumentieren.
3. Verbindungs-/Kopplungsverhalten prüfen, ohne Reset, Zeitänderung oder Logger-Konfiguration.
4. Messwertformat, Geräteuhr, Historienindizes und Vollständigkeitsnachweise mit kontrollierten Testmessungen verifizieren.
5. Erst danach Parser, reproduzierbare anonymisierte Testvektoren und Historienimport entwickeln. Gerätedaten oder Zugangsschlüssel nicht veröffentlichen.

Bluetooth-Kopplung, BLE-Verbindung und BT06-Anwendungszugang sind verschiedene Ebenen. Ein erfolgreicher GATT-Aufruf wird in der UI ausdrücklich als abgeschlossene Diagnose und nicht als laufende Messung ausgewiesen.

## Herstellerhandbuch des fotografierten Gerätetyps

Über den QR-Link erreichbar: [BT06 User Manual V1.4](https://d.tzonedigital.com/f/d/BT%20Series/User%20Manual/BT06-User%27s%20Manual%20V1.4.pdf). Es beschreibt Advertising, Verbindung, Zugangsschlüssel und Long-Range-Betrieb. Besonders relevant: Gerätekonfiguration speichern sowie ein Start der Aufzeichnung über die App können laut Handbuch bestehende Historie löschen. Diese Funktionen bleiben bis zum vollständigen verifizierten Historienauslesen und ausdrücklicher Zustimmung gesperrt.

Das Handbuch enthält widersprüchliche Intervallgrenzen (Spezifikationstabelle gegenüber Konfigurationsabschnitt). Deshalb keine vermeintlichen Grenzwerte als verifizierte Firmwareeigenschaften übernehmen. Für Long Range und temporär schnellere Advertising-Intervalle gibt es dokumentierte Tastenaktionen; Das Programm führt diese nicht aus und fordert keine unkontrollierten Tasten-/Resetversuche an.

## V0.2 Advertising

Das in [BT06-ADVERTISING.md](BT06-ADVERTISING.md) dokumentierte 2.05-Layout wurde anhand des öffentlichen Hersteller-SDKs statisch geprüft und eigenständig implementiert. Der reale Prüfpfad empfing ein zum Foto zugeordnetes Gerät und schrieb einen vollständigen Datensatz dauerhaft in eine private CSV. Diese Datenquelle benötigt keine GATT-Verbindung und verändert keine Loggerparameter.

Früherer GATT-Stand: Ein detaillierter Versuch fand das Gerät nach etwa 28 Sekunden, erhielt während des anschließenden 20-Sekunden-Verbindungsfensters aber keinen erfolgreichen Verbindungsabschluss. Der nachfolgende V0.3-Test war erfolgreich (siehe unten). Kein geratenes Pairing-/Unlock-/Historienkommando wird als Workaround gesendet.

Die installierte V0.2 wurde anschließend erfolgreich geprüft: laufender Advertising-Empfang, mehrere Pakete und mindestens zwei dauerhaft gespeicherte Stichproben mit dem gewählten 60-Sekunden-Abstand. Die reale Browseransicht zeigt aktuelle Daten, Kurven und Original-CSV-Export. Private Prüfberichte und Screenshots enthalten keine öffentlich versionierten Gerätekennungen.


## V0.3: verifizierter GATT-/Historienlesetest

Der reale BT06 2.05 stellt Service `6c400001-b5a3-f393-e0a9-e50e24dcca9e`, TX `6c400002-b5a3-f393-e0a9-e50e24dcca9e` (Write) und RX `6c400003-b5a3-f393-e0a9-e50e24dcca9e` (Notify) bereit. Verbindung und Notifications ohne Pairing erfolgreich. Der private Test pausiert den Hostempfang und stellt dessen vorherige Aktivierung anschließend wieder her; Loggeraufzeichnung, Uhr und Einstellungen werden nicht geändert.

Protokollfakten wurden aus der privat ausgewerteten Herstellerreferenz abgeleitet und unabhängig implementiert; SDK und dekompilierter Code werden nicht verteilt. Request: `2A`, Länge von Opcode + Nutzdaten + 1, zweibyteiger Opcode, optionale Nutzdaten, `23`. Reply: `26`, Opcode, Status (`01` = Erfolg), Nutzdaten, `23`. Der Parser verwirft unpassende/negative Antworten.

Erfolgreich belegte Leseabfragen: `7233` Gerätename, `7251` sechs Kalenderfelder, `4C01` Aufzeichnungsstatus, `7202` Aufzeichnungseinstellungen (Intervall uint16 LE, Einheit Byte 6). `7233` allein ist kein Nachweis für Serienkennung oder Firmware. Die ältere SDK-Kalenderauswertung verwendet Jahresbasis 1980; die reale 2.05-Historienmetadatenlage deutet auf 2000. Deshalb keine automatische Jahres-/UTC-Korrektur.

Der historische Lesebereich wird mit `6C00` und elf Nullbytes auf die gesamte Historie gestellt. Das ist eine Auswahl für die Übertragung, kein Speichern der Loggerkonfiguration. Antwort: zehn Bytes, Anzahl uint16 LE sowie Anfang und Ende uint32 LE. Anschließend startet `6C01` die reine Datenübertragung. Beide Operationen wurden am realen Gerät erfolgreich geprüft. Ein irrtümlich vorgesehener zusätzlicher `7203`-Aufruf wurde mit Status 5 abgewiesen; er ist nicht Bestandteil des unterstützten Lesepfads.

Historienrahmen: uint16 LE Nutzlänge, Typbyte und Nutzdaten. Typ 0 enthält eine uint32-Anzahl. Typ 1 enthält vollständige 8-Byte-Werte (Gerätesekunden uint32, Temperatur/RH je uint16). Typ 3 setzt Gerätesekunden und Intervall (je uint32) und liefert kompakte 4-Byte-Werte; Typ 2 setzt solche Werte fort. Zahlen sind sign/magnitude in Zehnteln, Highbyte FE ist ungültig. Die reale 2.05-Endemarkierung hat Typ FF, Anzahl uint32 und Anzahl vorheriger Rahmen uint32. Diese Struktur ist nicht für andere Firmwareversionen freigegeben.

Die erfasste vollständige Historie wurde unabhängig dekodiert: angekündigte und dekodierte Anzahl, Endezähler, Anfang/Ende sowie alle Zeitabstände stimmen überein. Originalantworten und dekodierte Werte bleiben private CSV. Vollständige Übertragung bedeutet noch keine verifizierte UTC-Zeitbasis: Gerätezeit ist gegenüber Hostzeit versetzt. Keine Verschmelzung mit Live-CSV, keine Uhreinstellung und keine automatische Freigabe destruktiver Aktionen.

Der installierte Dienst läuft jetzt mit V0.3.0-dev. In V0.3.0-dev sind geprüfter Monats-CSV-Import, identische Wiederholungen ohne Kopie, getrennte Historienstände, Gerätezeit-UI und manuelles Sync implementiert. Der Web-GATT-Diagnosepfad bleibt ein Inventartest. Die integrierte BLE-/API-Strecke wurde automatisiert mit simuliertem BLE und anschließend im installierten Dienst am realen BT06 erfolgreich geprüft. Erwartete/empfangene Anzahl, gespeicherte CSV-Prüfsummen und Originalexport stimmen. Der frühere Stand bleibt erhalten und ist unverändert im neueren Transfer enthalten; neue Messwerte folgen dem konfigurierten Intervall. Der aktivierte Hostempfang läuft danach wieder mit aktuellen Werten, ohne Sync-/Wiederaufnahmefehler. Automatischer Sync, zusammengeführte Langzeithistorie, UTC-Zuordnung und unbeaufsichtigte Wiederverbindung bleiben offen. Die März-Historie ist laut Nutzer mit der ersten Inbetriebnahme plausibel; diese Aussage bestätigt keinen UTC-Offset.

BlueZ-Suche und Liveempfang setzen ausdrücklich `DuplicateData=True`, weil Bleak sonst identische Meldungen unterdrückt. Das erhält Empfangszeit und Frischeprüfung auch bei gleichbleibenden Messwerten; es erzwingt keine Funkpakete und löst das kurze Verbindungsfenster nicht. Referenzen: [BlueZ Adapter API](https://bluez.readthedocs.io/en/latest/adapter-api/), [Bleak Linux backend](https://bleak.readthedocs.io/en/latest/backends/linux.html).


## V0.3.1: reale Bereichsabfrage

Die unabhängig aus der Herstellerreferenz abgeleitete Bereichsauswahl wurde am realen BT06 2.05 mit einem kleinen bekannten Datenbereich geprüft: angekündigte/empfangene Anzahl und sämtliche Rohwerte stimmen mit dem gespeicherten Ausschnitt überein. `6C00` verwendet weiterhin elf Nutzdatenbytes; im Bereichsmodus `02 00 00`, gefolgt von Beginn/Ende als uint32 LE. Das sind rohe Geräte-Sekunden, keine automatisch umgerechnete Hostzeit. Die Grenzinklusion genau auf einem Messzeitpunkt wird nicht vorausgesetzt: der geprüfte Pfad verwendet eine Sekunde Abstand um die gewünschten Vergleichs-/Endewerte. Bereichsmetadaten liefern Anzahl, ersten und letzten tatsächlichen Wert wie bei Vollauswahl.

Der neue Treiber liest vor einer Bereichsauswahl die Gesamtmetadaten und Einstellungen. Eine geeignete eindeutige Basis benötigt mindestens 16 streng zeitlich aufsteigende Werte. Gesamter Anfang, Endgrenze, Anzahl, Einheit und Intervall müssen passen. Der Bereich beginnt eine Sekunde vor dem ersten der letzten 16 Basiswerte und endet eine Sekunde nach der aktuellen Endgrenze. Anzahl entspricht neuen Werten plus 16; Endemarkierung und vollständiger Vergleich der Überlappung sind Pflicht. Widersprüche blockieren die Übernahme. Keine pauschale Freigabe für andere Firmware oder Speicherumlauf.

Anschließend wurde der neue Nachladepfad selbst am Gerät geprüft: ausgewählter kleiner Bereich vollständig übertragen, Vergleichswerte unverändert, neue Messungen ergänzt, ursprünglicher Bestand unverändert und zu einer Reihe zugeordnet. Der Hostempfang wurde wieder gestartet. Die neue UI/API ist erst nach Dienstneustart aktiv; automatische Synchronisation, bestätigte UTC-Zuordnung und Zusammenführung verschobener Reihen sind weiter offen.


## V0.3.2: Zugriff ohne Tastendruck noch nicht erfolgreich

Der neue automatische Verbindungsablauf wurde einmal am ausgewählten BT06 ohne Tastenaktion geprüft. Er endete im kurzen Verbindungszeitlimit, es kam kein erfolgreicher Transfer zustande. Historien wurden nicht verändert; der aktivierte Advertising-Empfang wurde wieder gestartet. Dieser Versuch belegt keinen zuverlässig unbeaufsichtigten GATT-Zugriff im aktuellen Gerätemodus. Die neue Automatik ist daher standardmäßig ausgeschaltet und verändert weder Long Range noch andere Loggerparameter. Der Verbindungsmodus muss bei der späteren kontrollierten Konfiguration geprüft werden.

Die Nutzerbestätigung von Europe/Berlin betrifft die bisherige historische Aufzeichnung. Sie bestätigt weder die aktuelle Geräteuhr noch das Datum neuer Messungen. Eine separate, begrenzte Zeitzonenzuordnung erlaubt einen transparent gekennzeichneten Zusatzexport, keine automatische Uhrkorrektur oder Freigabe destruktiver Aktionen.


## V0.4: Einstellungs-Getter und Verbindungsprüfung

Am realen BT06 2.05 rein lesend erfolgreich: Name `7233`, Kalender `7251`, Aufzeichnungsstatus `4C01`, Aufzeichnungsparameter `7202`, Funkparameter `7235`, Funkmoduscode `7237`, Temperatur-/Feuchtealarm `7220/7223`. `7235` und `7237` verwenden drei Nullbytes als Leseparameter; keine Loggeränderung. Funkparameterantwort: drei Bytes, Leistungscode und Intervall uint16 LE in 100-ms-Schritten. Die verifizierte Leistungstabelle ordnet Codes 1–9 den Werten -20, -16, -12, -8, -4, 0, 4, 6, 8 dBm zu. Codebedeutung der separaten einbyteigen Funkmodusantwort bleibt unbelegt; nicht als Long-Range-Schalter freigeben.

Aufzeichnungsantwort: 15 Bytes; nur Intervall uint16 LE und Temperatureinheit Byte 6 (0/1) sind hier belegt. Andere Felder werden nicht aus SDK-Defaultwerten abgeleitet. Die untersuchte SDK-Implementierung belegt mehrere Parameter ihrer allgemeinen Methodensignatur nicht vollständig. Alarmantworten: je zwölf Bytes; Enable-/Typmarker, uint16-Verzögerungsrohdaten und **signed int16**-Grenze in Zehnteln je Unter-/Obergrenze. Das Alarm-Vorzeichenformat unterscheidet sich vom sign/magnitude der Messwert-Historie. Typ-/Verzögerungsbedeutung wird nicht geraten.

Die neuen Getter wurden am Gerät geprüft und ihre Rohbelege separat gespeichert; kein Setter oder Save-Changed gesendet. [Hersteller-SDK-Referenz](https://github.com/TZONE-Team/BTLogger-Android) und [BT06-Handbuch V1.4](https://d.tzonedigital.com/f/d/BT%20Series/User%20Manual/BT06-User%27s%20Manual%20V1.4.pdf) bleiben Quellen. Handbuch warnt vor Historienlöschung bei Konfigurations-Save und App-Start der Aufzeichnung. Schreibfunktionen bleiben daher bis belegter Implementierung, aktueller vollständiger Auslesung und ausdrücklicher Bestätigung gesperrt.

Die Verbindung gelang auch bei einem gesonderten Test mit nur kurzem STOP, ohne vorherigen START. Das belegt noch keine dauerhafte Funkmoduszuordnung. Ein ungekoppelter BlueZ-Eintrag war bei einem anderen Versuch nach Pausieren des Scans verschwunden; das ist nun ein expliziter Wiedererkennungsfall mit passender Identitätsprüfung. Das zuvor kurze automatische Zeitlimit war gegenüber dem beobachteten 30-Sekunden-Advertising unzureichend bemessen. Auch der korrigierte Versuch mit 35 Sekunden Wartezeit blieb jedoch ohne Tastenaktion erfolglos. Weder allein das Sendeintervall noch Long Range werden als abschließend belegte Ursache behauptet.

Die Änderungsvorschau verwendet keine Set-Befehle. Die privat ausgewertete Herstellerreferenz belegt für einen Namen 15 UTF-8-Bytes und für gemeinsame Funkparameter Leistungscode plus Intervall in 100-ms-Schritten. Für die Vorschau wird der im Handbuch genannte Bereich 0,5–30 s verwendet, ohne Rundung oder Abschneiden. Diese statischen Belege sind keine am Gerät verifizierte Schreib-/Save-Sequenz. Der separate Funkmoduscode und unbekannte Aufzeichnungsfelder werden nicht übernommen. Eine spätere Ausführung erfordert einen eigenen kontrollierten Ablauf einschließlich aktueller vollständiger Historie, Folgenbestätigung und Rücklesen; insbesondere kein probeweises Save.

## V0.4.1: statisch belegter Schreibpfad, Hardwareprüfung ausstehend

Erneut geprüfte Fakten aus derselben privaten Herstellerreferenz: App-Stopp `52A1`, Name `4333` mit 15 UTF-8-Bytes und FF-Padding, gemeinsame Funkparameter `4335` mit Leistungscode und uint16-Intervall in 100 ms, Aufzeichnungsblock `4302` mit 15 Bytes. Dort sind nur Sekundenintervall in Byte 0–1 (uint16 LE) und Einheit in Byte 6 (0/1) hinreichend belegt; die SDK-Implementierung belegt weitere Argumente ihrer Signatur nicht. Der eigene Pfad ändert das Intervall und erhält die Einheit, blockiert jedoch Nichtnullwerte in anderen Positionen, statt diese blind zu überschreiben. Der konservative implementierte Intervallbereich 10–64.800 s ersetzt keinen Firmware-Grenztest.

Wichtige Verkettung: `SetSaveChanged` sendet `52A3` ohne Payload und nach erfolgreicher Antwort zusätzlich `43FF` ohne Payload. Sein boolescher SDK-Parameter wird nicht zur Schonung der Historie genutzt. Der eigene Treiber bildet diese feste belegte Sequenz ab; Rolle und Nebenwirkungen des Abschlusses werden nicht als am Gerät abgenommen behauptet. Jede Antwort muss im ersten Hardwaretest exakt zum erwarteten Opcode passen, Status 1 haben und einen leeren Payload enthalten; abweichende Antworten blockieren alle weiteren Schreibschritte und werden als unklar protokolliert.

Statusbelegung laut SDK: 5 = App-Stopp, 17 = Startverzögerung; bisher nur Aufzeichnungscode 16 am realen Gerät bestätigt. Der Schreibablauf akzeptiert nur belegte gestoppte Zustände 1/2/4/5 oder zuvor explizit zu stoppenden Zustand 16; Verzögerung/Initialisierung/Unbekannt blockieren. Er startet die Aufzeichnung nicht selbst. Start `52A0` ist in der Referenz identifiziert, bleibt aber außerhalb der implementierten Befehlsliste. Keine Reset- oder Unlock-Sequenz wird geraten oder gesendet. Ein Reset ist vom Nutzer nur nach vollständiger Sicherung sämtlicher Daten und Einstellungen erlaubt; diese Vollständigkeit ist für bislang unbekannte Felder nicht nachgewiesen.

### Erster realer Schreibtest / V0.4.2-Korrektur

Nach ausdrücklich bestätigtem konkretem Auftrag: vollständige Historie vor Stopp und danach nochmals gespeichert. Reale Antworten auf `52A1` und `4302`: jeweils Opcode-Echo, Status 1, leerer Payload. Der nachfolgende Zwischenvergleich scheiterte; `52A3` und `43FF` wurden nicht gesendet. Reines erneutes Auslesen nach Disconnect zeigt bisherigen Intervallwert, unveränderte übrige Parameter und Status 5 (App-Stopp). Damit ist Code 5 nun auch am Gerät bestätigt. Ein erfolgreicher Setter-ACK belegt keinen dauerhaft gespeicherten Zielwert. Die ursprüngliche abweichende Zwischenantwort wurde nicht separat gespeichert; aus ihr wird keine zusätzliche Protokollbedeutung behauptet.

V0.4.2 lässt vor Save nur den vollständigen alten oder den angeforderten Zielblock zu, während alle ungeänderten Blöcke exakt bleiben müssen. Das unterstützt bis Save verzögerte Getter-Sichtbarkeit, ohne sie als bereits real belegtes Verhalten zu behaupten. Alle Zwischenantworten werden nun vor Prüfung gespeichert. Nach Save bleibt das exakte Ziel Pflicht. Reales Save-/Abschluss-/Rückleseverhalten ist weiterhin nicht abgenommen; kein blindes Wiederholen.

### Erfolgreicher Parameter-Save und neues Statusformat

Im realen, weiterhin bestätigten Versuch mit V0.4.2: vor Save zeigte der Getter exakt den Ausgangsblock (`previous_visible`); Setter `4302`, Save `52A3` und Abschluss `43FF` jeweils mit passendem Echo, Status 1 und leerem Payload bestätigt. Das nachfolgende `4C01` lieferte exakt acht Nullbytes; damit scheiterte noch die alte Statusdekodierung, obwohl der Zielparameter gespeichert war. Eine neue, ausschließlich lesende Verbindung bestätigte anschließend den Zielblock und sämtliche unveränderten Name-/Einheits-/Funk-/Alarmparameter. Die getrennte Geräteuhr bleibt ungeprüft. Keine pauschale Abnahme anderer Setter.

Exakt acht Nullbytes sind nun ein belegtes Format ohne Aufzeichnungsdetails, kein Nachweis für einen bestimmten Aufnahmezustand oder einen leeren Messspeicher. Frisches Advertising meldete in diesem konkreten Versuch Initialzustand. Das Programm startet nicht automatisch. Die ACKs und das strikte Rücklesen belegen die Parameteränderung; der Aufnahmezustand wird separat ausgedrückt. Nachprüfung verwendet entweder den belegten Original-Lesestand nach Abschluss oder eine neue Getterverbindung, niemals erneut einen Setter/Save.


## V0.4.4: kontrollierter Start

Statisch erneut geprüft: Hersteller-DataManager `SetStart` sendet `52A0` ohne Payload, also `2A 03 52 A0 23`, ohne Save/Abschlussverkettung. Der eigene Startpfad ist separat von Konfigurations-Settern. GATT-Inventar, Einstellungen und vollständige Historie oder exakte leere Zehnbyte-Metadaten müssen vorher geprüft gespeichert sein. Nullstatus allein erlaubt keinen Start. ACK alleine beweist keine laufende Aufnahme; Rückprüfung benötigt Status 16 oder frischen Advertising-Übergang nach Start. Unklare Befehle werden nicht wiederholt. Reale Startprüfung steht noch aus.


V0.4.5: Die Referenz `DataManager.SetConfig` liest `4C01` und sendet aus dessen Callback unmittelbar `6C00`. Die eigene Umfangsabfrage folgt nun dieser Reihenfolge; beide Request-/Response-Paare werden belegt. Die Statusantwort muss zum zuvor gelesenen Zustand passen. Das SDK unterscheidet für Antwortcodes außer 1 nur generisch Fehler; eine Bedeutung „leer“ für Status 3 ist nicht belegt. Abweisungen bleiben gesperrt und werden einschließlich Rohantwort unter `data/recording/diagnostics/` gespeichert. Neue Reihenfolge noch ohne Hardwareabnahme.


Werksresetprüfung vom 22.11.2026: BT06-Handbuch V1.4 ohne dokumentierten Factory-Reset-Weg; ältere Hersteller-SDK-Referenz und SDK der aktuellen offiziellen Android-App 3.5.0.0528 geprüft. BT06 `ClearFlash` hat in beiden keine Implementierung. Kein bekannter BLE-Werksreset daraus ableitbar; keine Tastenfolge geraten. Nutzer bestätigt Datensicherung und autorisiert Werkseinstellungen ausdrücklich. Keine Geräteänderung ausgeführt. Reale SDK-Abfragereihenfolge liefert weiterhin `26 6C 00 03 23`, ohne Nutzdaten/Zähler; Originalbeleg gesichert. Für den Werksreset fehlt die herstellerbestätigte Prozedur. APK/SDK und private Supportanfrage bleiben unveröffentlicht.

### Temperatureinheit (V0.4.7)

Der bereits belegte Setter `4302` verwendet 15 Nutzbytes: Intervall als UInt16-LE an Offset 0, Temperatureinheit an Offset 6 (`0=C`, `1=F`). Hersteller-SDK `SetLogSetting` bestätigt diese Feldposition. Der neue Pfad ändert ausschließlich angeforderte Felder im originalen Block; unbekannte zusätzliche Werte verhindern Schreiben. Einheit und Intervall werden gemeinsam gesetzt, anschließend vollständig zurückgelesen. Reale Einheitenänderung noch nicht geprüft.

### Alarmgrenzen (V0.4.8)

Hersteller-SDK bestätigt getrennte Setter `4320` (Temperatur) und `4323` (Feuchte), jeweils 12 Nutzbytes. Zwei Sechsbyteblöcke für Unter-/Obergrenze: Aktivierung 0/26, Typcode 0/26, zwei Byte Verzögerung, zwei Byte Grenzwert als Int16-LE in Zehnteln. Der lokale Encoder kopiert den originalen Block und verändert ausschließlich ausdrücklich angeforderte Aktivierung/Grenze; Typcode und Verzögerung bleiben erhalten, unbekannte Formate sperren. Beide Setter mit jeweils eigener positiver Antwort, bestehender Save-/Abschlussablauf und strikter Vergleich sämtlicher Ziel-/Fremdfelder. Keine reale Alarmänderung geprüft.

## Geräteuhr und Verbindungsfenster · erneute Prüfung 30.11.2026

Die vorhandene neuere Hersteller-App wurde lokal erneut statisch ausgewertet. Ihr BT06-`ConfigManager` kodiert das Jahr für die Geräteuhr weiterhin als Kalenderjahr minus 1980 und dekodiert den Getter mit plus 1980. Der Uhrsetter verwendet einen Acht-Byte-Block; daraus folgt keine Firmwarefreigabe für die vorliegende 2.05-Ausführung. Original-App, SDK und Auszüge bleiben privat. Die DEX-Zuordnung wurde anhand der offiziellen [DEX-Strukturbeschreibung](https://source.android.com/docs/core/runtime/dex-format) und [Bytecodebeschreibung](https://source.android.com/docs/core/runtime/dalvik-bytecode) kontrolliert. Die Referenz bestätigt die alte Jahresbasis, löst aber den Widerspruch zur bisher plausiblen 2000-Historienlesart nicht.

Am echten Gerät wurden nach dem vereinbarten kurzen Tastensignal acht reine Einstellungsabfragen erfolgreich und ohne Lese-/Dekodierfehler gespeichert. Aufzeichnungsstatus 16, Intervall 1.500 Sekunden und Sendeintervall 30 Sekunden bestätigt; Funkmoduscode weiterhin 0 ohne bestätigte Zuordnung. Die Uhr ist gegenüber dem früheren Originalbeleg weitergelaufen, entspricht aber auch mit Jahresbasis 2000 nicht der aktuellen Hostzeit. V0.9.11 zeigt deshalb beide vorhandenen Jahreslesarten ausdrücklich ungeprüft statt allein die 2000-Variante hervorzuheben. Keine automatische UTC-/Jahreskorrektur, kein Setter und keine Historienänderung.

66 Sekunden nach der erfolgreichen Beobachtung wurde genau ein weiterer reiner Leseauftrag ohne neues Tastensignal gestartet. Er endete vor der ersten Einstellung im Verbindungszeitlimit; der vorherige erfolgreiche Stand blieb erhalten, die Host-Wiederaufnahme meldete keinen Fehler. Das belegt die weiterhin fehlende verlässliche Verbindung ohne Tastenaktion, aber weder eine konkrete Long-Range-Zuordnung des Codes 0 noch eine abschließende Ursache. Automatische Historienabholung bleibt ausgeschaltet. Nächster Schritt ist eine gezielte Prüfung der tatsächlichen Advertising-/Verbindungsfähigkeit; keine geratenen Funksetter.

## Passive Verbindbarkeitsdiagnose vorbereitet · 30.11.2026

Manufacturer-Advertising allein beantwortet nicht, ob ein beobachtetes Paket eine Verbindung zulässt. Der neue Offline-Auswerter verarbeitet deshalb ausgewählte HCI-Advertising-Berichte aus BTSnoop-H4- oder Linux-Monitor-Dateien. Dateiformat/Monitorzuordnung und Reportlayout wurden anhand der offiziellen BlueZ-Quellen [btsnoop.h](https://github.com/bluez/bluez/blob/master/src/shared/btsnoop.h), [btsnoop.c](https://github.com/bluez/bluez/blob/master/src/shared/btsnoop.c) und [monitor/bt.h](https://github.com/bluez/bluez/blob/master/monitor/bt.h) geprüft; synthetische Beispiele zusätzlich mit dem installierten nativen `btmon` dekodiert.

Legacy-Advertising und Extended-Advertising bleiben getrennt. Scan Responses belegen keine Verbindbarkeit. PHY-Codes werden nur übernommen, wenn der Extended-Bericht sie ausdrücklich enthält; bei Legacy wird kein PHY geraten. Adresse, Herstellerpayload, Gerätekennung, Firmware und Controller müssen zur ausgewählten Quelle passen. Trunkierte Datensätze, unvollständige Advertising-Daten, Paketverluste und unbekannte Typen verhindern eine sichere Phasenschlussfolgerung.

Die vorbereitete Aufnahme vergleicht 45 Sekunden ohne Tasten mit 25 Sekunden nach eigenem START/STOP-Signal. Ein ausschließlich nicht verbindbarer beobachteter Ausgangszustand mit anschließend beobachteten verbindbaren Berichten wäre ein Nachweis dieser Paketänderung im Aufnahmefenster, keine dauerhafte Long-Range-/Funkcode-Zuordnung. Noch keine echte Aufnahme ausgewertet: Der Agent kann den passiven Monitor nicht öffnen (`Operation not permitted`); die normale SSH-Sitzung muss ihn ausdrücklich mit sudo ausführen. Der Logger bleibt unverändert, automatische Historie bleibt bis zum Nachweis weiter offen.

## Erste echte HCI-Aufnahme ausgewertet · 30.11.2026

Die beiden privaten Originalaufnahmen wurden erneut mit dem Offline-Parser geprüft. In der 45-Sekunden-Baseline ist ein zum ausgewählten BT06 passender verbindbarer Advertising-Bericht vorhanden; nach Tastensignal sind es 37 in 25 Sekunden. Beide Phasen sind strukturell vollständig, ohne gemeldete Drops oder unvollständige ausgewählte Reports. Zusätzliche Kontrolle der Originalpakete: jeweils Legacy `ADV_IND` (Typ 0) mit öffentlichem Adresstyp 0; dazu Scan Responses, die keine eigene Verbindbarkeitszusage darstellen. Die publizierten Berichte enthalten weder Adresse noch Messwerte.

Damit wurde **kein ausschließliches Tastenfenster für verbindbare Advertising-Pakete nachgewiesen**. Ein einzelnes verbindbar gekennzeichnetes Paket beweist noch keinen erfolgreichen GATT-/Serviceaufbau. Der Funkcode 0 bleibt ohne bestätigte Long-Range-Zuordnung. In beiden Aufnahmen wurde kein HCI-Verbindungsaufbau versucht; über dessen Fehlerursache sagen diese Aufnahmen daher nichts aus.

Der nächste gezielte Diagnoseweg `tools/capture_connection.py` zeichnet denselben Adapter passiv auf und startet nach 20 Sekunden ohne Tasten genau einen vorhandenen rein lesenden Einstellungsauftrag über die lokale API. So bleiben die HCI-Verbindungs- und gegebenenfalls ATT-Ereignisse im Originalbeleg erhalten. Die neue echte Verbindungsaufnahme ist noch ausstehend. Kein Uhr-/Funksetter, kein wiederholter Versuch und kein Reset.


## Folgeprüfung mit Hostfrist und Tastensignal · 30.11.2026

Die beiden echten Versuche mit temporärer Hostfrist von 60 Sekunden führten zu keiner erfolgreichen GATT-Auslesung. Der gelesene Originalwert von 20 Sekunden wurde jeweils verifiziert wiederhergestellt. Im ersten Mitschnitt erfolgte ein Create-Connection-Befehl mit späterem Abbruch, im zweiten blieb dieser Befehl aus; dort wurde das Gerät lediglich in die Accept List aufgenommen. Management meldete jeweils Disconnected. Die Frist allein erklärt das beobachtete Verhalten nicht vollständig.

Mit kurzem START/STOP gelangen anschließend erneut alle acht Einstellungsabfragen und ein gesonderter vollständiger Historienabruf. Neue Host- und Gerätezeitdifferenzen stimmen auf Sekundenauflösung über rund 93 Minuten überein; das Gerätedatum bleibt versetzt. Jahresbasis 1980 gegenüber 2000 weiterhin nicht durch diese Laufkontrolle entschieden. Kein Zeitsetter gesendet.

Die lokal vorhandene aktuelle Hersteller-App wurde zusätzlich entlang Getter-Callback und Konfigurationsansicht ausgewertet: Der erste Antwortwert des Funkmodusgetters gelangt unverändert zum Schalter; die Ansicht schaltet bei Wert 2 ein und andernfalls aus. Das belegt die Appdarstellung, aber nicht die Firmwarebedeutung aller übrigen Werte. Insbesondere wird der gelesene Code 0 nicht automatisch zu einem verifizierten Long-Range-Aus. Statische Auszüge bleiben privat.

Das [BT06-Handbuch V1.4](https://d.tzonedigital.com/f/d/BT%20Series/User%20Manual/BT06-User%27s%20Manual%20V1.4.pdf) unterscheidet zwei Wirkungen: kurzer START wechselt im Long-Range-Betrieb vorübergehend in Standardmodus; kurzer STOP verkürzt vorübergehend das Sendeintervall auf 0,5 Sekunden. Der erfolgreiche kombinierte Tastentest trennt diese beiden Ursachen nicht. Keine ungesicherte Funkumstellung aus diesem Befund ableiten.


## Sendeintervallversuch mit ausdrücklicher Freigabe · 30.11.2026

Der bereits unterstützte Parameterblock 4335 wurde über den geschützten Ablauf von 30 auf 1 Sekunde geändert; Leistungscode blieb erhalten. Jeweils vollständige Historie vor und nach Loggerstopp gespeichert, Parameterzwischenprüfung und finales Rücklesen nach Save/Finish erfolgreich. Aufzeichnung anschließend App-Stopp, 25-Minuten-Aufzeichnungsintervall unverändert. Kein Uhr- oder Funkmodussetter.

Ein normaler Einstellungsabruf nach 30 Sekunden Wartezeit ohne neues Tastensignal gelang mit allen acht Antworten und ohne temporäre Hostfriständerung. Dies stützt die Vermutung, dass häufigere Aussendungen den Verbindungsaufbau erleichtern. Es isoliert weder alle Nebeneffekte des Speicherns noch den Einfluss des nun gestoppten Aufzeichnungszustands. Long Range und automatische Historienabfrage bei laufender Aufzeichnung bleiben gesondert zu prüfen.


## Unabhängiger Jahresabgleich und Uhr-Schreibversuch · V0.9.13

Die frühere reine Plausibilität der 2000-Lesart wurde durch eine unabhängige Korrelation ersetzt. Im geprüften Vollmitschnitt stehen ein einzelner Kalendergetter, aktiver Aufzeichnungsstatus und eine vollständig verifizierte Historie mit Unix-Sekundenzählern im selben kurzen Hostzeitfenster. Die letzte Historienzeit und die mit Basis 2000 dekodierte Uhr liegen 962 Sekunden auseinander, passend zum 1500-Sekunden-Raster. Basis 1980 liegt rund 20 Jahre daneben. Nur eine passende Lesart darf als gerätegebundener Getterbeleg dienen. Das belegt weder historische UTC noch bereits die Setterwirkung.

Die statisch gelesene Herstellerreferenz (`ConfigManager.SetDateTime`, einschließlich aktueller vorhandener App) belegt Opcode 4351, acht Nutzbytes mit sechs Kalenderfeldern und zwei Nullbytes. Der Erfolgs-Callback sendet keinen zusätzlichen Save/Finish. Die Referenz selbst verwendet 1980; diese Jahresannahme wird wegen des widersprechenden unabhängigen Gerätebelegs nicht blind übernommen. Der neue kontrollierte Pfad nutzt den belegten Rahmen und den gerätegebunden ermittelten Kalenderoffset. Der Setter muss erst am ausgewählten Gerät quittiert und rückgelesen werden.

Vor dem einen Schreibversuch: gestoppten Status und unveränderte Konfiguration lesen, aktuellen Bestand sichern oder die exakt belegte Umfangsverweigerung mit ausdrücklich akzeptiertem Verlust unbekannter Gerätedaten protokollieren, Vollarchiv prüfen und synchronisierte Hostzeit verlangen. Deutsche Ortszeit wird frisch gebildet; DST-Mehrdeutigkeit und unmittelbare Zeitumstellungen sperren. Absicht/Frame vor dem Senden dauerhaft protokollieren. Nur eindeutige Quittung und frische passende Rohkalenderantwort führen zum Erfolg; keine automatische Wiederholung/Rückstellung und kein Aufzeichnungsstart. Neue Historienzeitkorrelation anschließend separat prüfen.


## Initialstatus nach Batteriewechsel · V0.9.14

Nach dem Batteriewechsel kommt wieder Advertising an. Der echte Getter liefert den Detailblock 16000200 mit 26 folgenden Nullbytes; Code 0 war bislang nicht freigegeben. Die vorhandene Herstellerreferenz `DataManager$5.onSuccess` ordnet 1/2/4/5/16/17 bestimmten Zuständen zu und behandelt andere Werte pauschal als Initialize. Daraus wird keine allgemeine Freigabe beliebiger unbekannter Codes abgeleitet.

Die Uhrkorrektur erkennt ausschließlich den exakt beobachteten Null-Detailblock und fordert zusätzlich übereinstimmendes inaktives Advertising der gewählten Kennung/Firmware aus Geräteidentifikation und höchstens 90 Sekunden altem Hostempfang. Vor Uhrschreiben und nach Rücklesen erneut prüfen. Alle acht Einstellungsabfragen, unabhängiger Jahres-/Archivbeleg, aktueller Umfangsschutz und explizite Verlustzustimmung bleiben erforderlich. Kein Start-/Stop-/Save-Befehl ergänzt. GATT-Detailzustand bleibt als Initialstatus gekennzeichnet; ausschließlich die Advertising-Inaktivität wird separat bestätigt. Rohbelege auch bei gesperrtem Ablauf erhalten.


## Vollständiger Uhr-Speicherablauf · V0.9.15

Der erste reale einzelne 4351-Setter wurde positiv quittiert, der anschließende Kalendergetter blieb jedoch auf dem zuvor laufenden Kalender. Dieser Versuch ist dauerhaft als uncertain gespeichert. Kein Save/Finish und kein weiterer Setter zur automatischen Korrektur gesendet.

Die vorherige statische Untersuchung des unteren `ConfigManager$8`-Callbacks reichte nicht zur Beschreibung des vollständigen Appablaufs aus. Die äußere vorhandene Hersteller-App enthält in `BT06ConfigActivity$15.onSetDateTime` bei erfolgreichem Setter und unverändertem Zugangsschlüssel den Aufruf `SetSaveChanged`. Dessen `ConfigManager$19`-Erfolgs-Callback sendet 43FF. Damit ist die Herstellerfolge Uhrsetter → 52A3 → 43FF belegt; Zugangsschlüssel werden im eigenen Uhrpfad weiterhin nicht angefasst.

Vor Save wird ein vollständiger Zwischenbeleg gesichert: inaktiver Ausgang, sämtliche Fremdparameter unverändert; Kalender entweder fortlaufender alter Wert oder neuer Zielwert. Unerwarteter dritter Kalender blockiert Save. Anschließend beide Abschlussbefehle mit jeweiliger Quittung und striktem endgültigem Rücklesen; kein alter Kalender als Erfolg. Bei bekannter achtbyteiger Nullzusammenfassung nach Save kann nur die Uhr bestätigt werden, kein GATT-Stopp. Keine Wiederholung fehlgeschlagener Befehle und keine automatische Fortsetzung eines alten uncertain-Auftrags. Die gesamte neue Folge muss erst am realen Gerät geprüft werden.


## Asymmetrische Jahreskodierung · V0.9.16

Die echte vollständige Uhr-/Save-/Finish-Folge wurde einmal positiv quittiert. Der Kalendergetter wechselte nach Save von der alten Uhr auf den Zielmonat, Zieltag und die Zieluhrzeit, sein Jahresbyte war jedoch um 20 kleiner als das gesendete Jahresbyte. Der ursprüngliche Setteroffset war fälschlich aus dem Getterbeleg übernommen worden; die getrennte Hersteller-Kodierung war bereits mit Kalenderjahr minus 1980 belegt.

Zusammen mit der unabhängig bestätigten Getterbasis 2000 erklärt das die beobachtete 20-Jahre-Abweichung: Der Setter verlangt die Herstellerbasis 1980, der Getter liefert auf diesem Gerät Basis 2000. V0.9.16 verwendet beide ausdrücklich getrennt. Beispiel mit ausschließlich synthetischen Referenzdaten: Kalenderjahr 2024 schreibt Jahresbyte 44, der erwartete Getter enthält Jahresbyte 24. Die Endprüfung bleibt streng und übernimmt keine nachträgliche pauschale Jahreskorrektur für alte Daten. Aktueller Versuch uncertain, kein automatisches Wiederholen; neuer korrigierter Gesamtversuch erst nach frischer Vorbereitung.


## Uhrkorrektur am Gerät bestätigt · V0.9.16

Die getrennten Offsets wurden im neuen vollständigen Geräteversuch bestätigt: Hersteller-Schreibbasis 1980, Uhrsetter/Save/Finish jeweils einmal positiv quittiert, anschließend Zielkalender mit unabhängig belegter Getterbasis 2000 zurückgelesen. Vor Save war noch der alte Kalender sichtbar; erst nach Commit passte der neue Kalender. Die aktuelle deutsche Ortszeit ist damit für diesen gesetzten Gerätestand bestätigt. Keine rückwirkende Kalender-/UTC-Korrektur der früheren Historien, keine Aufzeichnung gestartet. Frisches Advertising meldet gestoppt; der Null-Detailstatus bleibt vom verifizierten GATT-Stopp getrennt. Originale und vollständige Berichte bleiben privat gespeichert.


## Abgleich offener Parameter mit beiden Herstellerreferenzen · 04.12.2026

Die bisherige SDK-Referenz und die bereits lokal vorhandene neuere Hersteller-App wurden erneut statisch abgeglichen. In beiden BT06-Implementierungen legt `ConfigManager.SetLogSetting` einen 15-Byte-Block an und belegt nur Bytes 0/1 (Aufzeichnungsintervall, little endian) sowie Byte 6 (Temperatureinheit). Weitere Methodenargumente werden nicht in diesen Block übernommen; die übrigen Bytes des neu angelegten Arrays bleiben null.

Das erklärt, warum eine allgemeine SDK-Signatur allein kein Nachweis für Startverzögerung oder Speicherverhalten am BT06 ist. Es beweist weder, dass die Firmware solche Funktionen nicht besitzt, noch, dass ein gelesener Nullwert „keine Verzögerung“ oder einen bestimmten Überschreibmodus bedeutet. Die eigene Implementierung erhält nicht geänderte Bytes des gelesenen Blocks und sendet keine geratenen Zusatzfelder. Diese Fähigkeiten bleiben ungeklärt, statt als vollständig unterstützt oder unmöglich zu gelten.

Der Zugangsschlüssel ist getrennt zu behandeln: `SetPassword` enthält tatsächlich einen eigenen Befehlspfad. Daraus folgen keine bereits geprüfte sichere Änderung im Weblogger und keine Gleichsetzung mit Betriebssystem-Bluetooth-Kopplung. Eine Änderung ist weiterhin nicht implementiert/freigegeben.

Für Long Range bleibt der Befund unverändert: Die Herstelleransicht setzt ihren Schalter bei Code 2, bei anderen Codes nicht. Die konkrete Firmwarebedeutung von Code 0 lässt sich daraus nicht ableiten. Erfolgreicher regelmäßiger Historienzugriff beweist die Betriebsfähigkeit des aktuellen Zustands, nicht dessen Long-Range-Zuordnung. Kein Funksetter, Save, Start oder erneuter Tastenversuch wurde für diesen Abgleich ausgeführt.

Statische Auszüge, Binärdateien und Prüfsummenbericht bleiben unter `private/`. Öffentliche Rückfragen ohne Gerätekennungen sind in [HERSTELLERFRAGEN.md](HERSTELLERFRAGEN.md) vorbereitet. Es wurde keine Nachricht versandt.
