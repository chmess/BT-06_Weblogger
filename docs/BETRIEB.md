# Betrieb und Wiederanlauf · V0.9.3

Linux ist die führende Version. Die folgenden portablen Befehle benötigen keine Systeminstallation oder Administratorrechte. Die aktive Systemd-Installation auf dem DeskPi bleibt getrennt zu verwalten. Windows und eine SMApi-Installation sind weiterhin zurückgestellt.

## Portabler Vordergrundbetrieb

```sh
./start.sh --port 8766
./status.sh
./stop.sh
```

Start läuft im Vordergrund; Strg+C bleibt möglich. Status meldet den nachgewiesenen Prozess bzw. eine freie Instanzsperre, nicht die HTTP-/BLE-Funktionsfähigkeit. Ohne anderen Pfad liegen Daten und Konfiguration im Programmverzeichnis. Loopback-Bindung bleibt erhalten; eine 127.0.0.1-Adresse des DeskPi ist nicht automatisch im Browser des SSH-Clients erreichbar. Für den bestehenden LAN-Zugang weiterhin die eingerichtete Proxy-Adresse verwenden.

## Separates Datenverzeichnis

```sh
./start.sh --root "/absoluter/pfad/BT06 Daten" --port 8767
./status.sh --root "/absoluter/pfad/BT06 Daten"
./stop.sh --root "/absoluter/pfad/BT06 Daten"
```

Alle drei Aufrufe müssen dieselbe Datenwurzel meinen. Die Shellskripte wechseln ins Programmverzeichnis; bei relativen Pfaden ist das ihre Bezugsbasis. Absolute Pfade vermeiden Verwechslungen. `app.py --root <pfad> serve` und `app.py serve --root <pfad>` bleiben beide möglich, ebenso beim Generator-Unterbefehl.

Die Datenwurzel enthält Konfiguration, runtime, Messdaten, Ereignisse und Simulation; Webassets/Quellcode bleiben beim Programm. Ohne vorhandene Empfangs-/Autosync-Aktivierung beginnen neue Verzeichnisse offline. Getrennte Datenverzeichnisse sind keine Isolation oder Freigabe für parallele Bluetooth-Nutzung desselben Adapters.

## Prozessidentität und Stoppen

Die Linux-Instanzsperre gilt pro Datenverzeichnis. Die private Datei `runtime/app.lock` enthält Schema 2, PID, Prozessstart-Ticks, Programm-/Datenpfad und Modus. Die Datei ist 600, symbolische Sperrdateien werden abgewiesen. Misslingt ein Belegschreiben, wird der gehaltene Flock sofort durch Schließen freigegeben. Ein alter ungesperrter Beleg verhindert keinen Neustart. Der Beleg ist Laufzeitmetadatum, keine Sicherung oder Messdatenquelle.

Status/Stop gleichen PID und tatsächlich im Kernel gehaltenen Flock sowie Python-Skriptpfad und Datenverzeichnis ab. Neue Belege müssen zusätzlich zum Startzeit-/Pfad-/Modusfingerabdruck passen. Ein alter reiner PID-Beleg wird nur mit diesen übrigen Nachweisen akzeptiert. Bloßer Skriptname in `python -c`-Argumenten reicht nicht. Bei unbekannter Belegform, widersprüchlichen Angaben oder nicht prüfbarer Identität kein Signal.

Stop sendet ausschließlich SIGTERM über den geöffneten pidfd an den identifizierten Server und wartet höchstens zehn Sekunden auf sein Ende. Kein SIGKILL, keine PID-Raterei, kein automatischer Abbruch einer Generator-CLI. Benötigt Linux-/proc, Kernel-Flock und pidfd-Unterstützung. Ungewöhnliche/unbekannte Python-Aufrufvarianten werden sicherheitshalber nicht als nachgewiesener Server akzeptiert; die dokumentierten Startskripte verwenden die unterstützte Form.

## Systemd auf dem DeskPi

Der bestehende rootverwaltete Dienst wird aus der normalen SSH-Sitzung über systemctl bedient, z. B. für eine ausdrücklich gewünschte Aktivierung:

```sh
sudo systemctl restart bt06-weblogger.service
```

`stop.sh` signalisiert keinen als Systemd-MainPID nachgewiesenen Dienst. Es unterscheidet diesen von einem portablen Kindprozess innerhalb einer anderen Service-Cgroup. Die MainPID-Abfrage ist rein lesend; wenn eine relevante Dienstzuordnung nicht prüfbar ist, wird nicht signalisiert. Kein Ändern von Units, Mounts oder Systemdateien durch die portablen Steuerbefehle.

## Update

Das vorhandene `update.sh` prüft vor `git pull --ff-only` weiterhin sauberen Git-Stand und gestoppte Instanzen. Seit V0.9.2 berücksichtigt die Vorprüfung sichtbare eigene Python-Skriptinstanzen des betreffenden Programmverzeichnisses auch bei anderen Datenwurzeln. Zusätzlich darf die Standard-Datensperre nicht belegt sein. Diese Prozesssicht ersetzt keine systemweite Prüfung fremder Benutzer oder beliebiger Python-Modul-/Sonderaufrufe.

Während des Updates keine neue Instanz starten; die Vorprüfung ist eine Momentaufnahme, keine atomare Sperre über den gesamten Updateablauf. Systemd-Dienst vorher regulär stoppen, danach bewusst wieder starten. Das Skript startet/stoppt den Dienst nicht selbst. Seine vollständige Testsuite bleibt für einen möglicherweise umfangreichen Versionssprung sinnvoll; laufende Entwicklung verwendet gezielte Prüfungen. Kein Update wurde in dieser Abnahme ausgeführt.

## Nachweisstand

Sechs isolierte Betriebsprüfungen verwenden ausschließlich eine temporäre Kopie des veröffentlichten Codes/Webverzeichnisses, neue Datenpfade und synthetische Originaldateien. Geordnetes Stoppen/Wiederanlauf erhält Originalbytes und gespeicherte Programmeinstellungen. Zwei Datenwurzeln werden korrekt zugeordnet, doppelte Instanzen blockiert, manipulierte Belege nicht signalisiert und Fehler-/Symlinkfälle erhalten vorhandene Testdaten.

Der echte Dienst wurde für V0.9.3 nur auf V0.9.2/Fehlerstatus gelesen, nicht für die Tests angehalten; kein Bluetooth-/Gerätebefehl. Zusätzliche Prozessabbruchprüfungen siehe unten. Stromausfall, längerer Echtbetrieb und vollständige Wiederanlaufprüfung laufender Hardwareaufträge bleiben eigene Abnahmepunkte.


## Unerwarteter Prozessabbruch · V0.9.3

Zwei zusätzliche Integrationsprüfungen beenden ausschließlich zuvor selbst gestartete Prozesse in der temporären Programmkopie mit SIGKILL. Vor dem Signal werden Herkunft des Popen-Objekts und tatsächliches Arbeitsverzeichnis der Testkopie geprüft. Das ist kein Befehl für den realen Dienst oder Logger und keine Empfehlung für den regulären Betrieb.

Nach dem abrupten Ende ist die Kernel-Instanzsperre frei. Ein zurückgebliebener PID-Beleg verhindert keinen erneuten Start. Bestätigte Programmeinstellungen und synthetische Original-Historienarchive bleiben bytegleich und lassen sich nach Neustart auslesen/exportieren. In den neuen Prozess werden weder alte Vorbereitungstokens noch laufende Feuchte-Warnphasen übernommen.

Bereits gespeicherte Testjournale mit Status `writing` simulieren unterbrochene Einstellungen/Aufzeichnungsstarts. Bei ruhendem Auftrag zeigt der Status ausdrücklich `interrupted=true` und verlangt eine erneute lesende Zustandsprüfung; `automatic_retry=false`, keine vorbereitete Schreibfreigabe, kein automatischer Aufzeichnungsstart. Die Statusabfrage verändert die Originaljournale nicht. Aktive Aufträge oder bestätigte Endzustände werden nicht fälschlich als unterbrochen beschriftet.

Ein zweiter Test unterbricht den tatsächlichen atomaren JSON-Schreibhelfer nach Schreiben/fsync seiner Pending-Datei, aber vor `os.replace`. Der veröffentlichte alte Gesamtstand bleibt maßgeblich, die nicht veröffentlichte Datei wird beim Neustart nicht übernommen oder ungefragt entfernt. Ein künstlicher versteckter `.generating-*`-Zwischenstand wird nicht als vollständiger Testlauf angeboten.

Grenzen: SIGKILL beendet Prozesse, aber weder Kernel noch Datenträger. Diese Prüfungen ersetzen daher keinen Stromausfall-/Hardware-/Dateisystemnachweis. Gerätejournale sind Testbelege, keine real abgebrochenen BLE-Schreibtransaktionen; mehrdeutige ACK-/Gerätezustände müssen am Gerät separat beurteilt werden. Ein Abbruch nach tatsächlich erfolgtem rename mit unbestätigtem Verzeichnis-fsync wird bereits separat durch die Konfigurations-Fehlertests behandelt; kein automatischer Rollback.

## Proxy-Uploadgrenze für Load Settings · V0.9.10

Im vorhandenen `/klima/`-Block muss `client_max_body_size 9m;` stehen, siehe `nginx-location.conf.example`. Ein altes `16k` blockiert größere Einstellungsdateien bereits vor der Anwendung. Die Vorschau akzeptiert höchstens 8 MiB plus 8 KiB JSON-Hülle; andere Anwendungs-Schreibendpunkte behalten ihr 16-KiB-Limit. Das größere nginx-Limit hebt weder Anmeldung noch CSRF-/Origin-Prüfung oder Anwendungslimits auf.

Am DeskPi am 30.11.2026 rein lesend festgestellt: V0.9.9 antwortet direkt, ohne gemeldete Konfigurations-/Ereignisfehler; der bestehende Proxy verlangt ohne Login HTTP 401. Die anfangs vorgefundene 16k-Grenze ist nach der Nutzerinstallation in der Systemdatei auf 9m gesetzt; ein authentifizierter Anfragetest über den echten Dashboard-Proxy steht weiterhin aus. In der Agentenumgebung ist `/etc` separat read-only; die normale SSH-Sitzung kann einen anderen Mountzustand sehen. Der lokale Installer prüft deshalb den tatsächlichen Ziel-Mount in seiner eigenen Ausführungsumgebung: bei `rw` kein Remount, bei `ro` nur einen passenden Mount innerhalb `/etc`, niemals automatisch den übergeordneten Root-Mount. Die öffentliche Beispielkorrektur ändert keine Systemdatei. Eine lokale, nicht veröffentlichte Ein-Zeilen-Korrektur liegt vorbereitet vor; Anwendung und gegebenenfalls temporäres Remounten benötigen eine ausdrücklich autorisierte Systeminstallation in der normalen SSH-Sitzung. Danach nginx-Syntax prüfen, nginx neu laden und ursprünglichen Mountzustand wiederherstellen. Keine Logger- oder Geräteeinstellung betroffen.

Die Oberfläche benennt nicht-JSON-Fehler des Web-Zugangs für Anmeldung, Upload-Limit, unerreichbares Backend und Timeout. Spezifische JSON-Fehler der Anwendung bleiben erhalten. Eine HTML-Seite mit erfolgreichem HTTP-Status wird ebenfalls als unerwartete Antwort angezeigt. Diese Hinweise ersetzen keine erfolgreiche authentifizierte Endgeräteprüfung.

## Zeitlich begrenzte Dienstbeobachtung

`python3 tools/observe_service.py --url http://127.0.0.1:8766/klima/ --seconds 120 --interval 5 --output test-results/observation.json` liest ausschließlich Status und Empfängerzähler. Optional `--host` für einen ausdrücklich konfigurierten Dashboard-Host. Optional `--pid PID` ergänzt Prozess-RSS, Threads und CPU; akzeptiert wird nur ein identifizierter Python-Webloggerprozess mit dieser Programm- und Datenwurzel. Die Dienst-PID lässt sich in der normalen SSH-Sitzung mit `systemctl show bt06-weblogger.service --property=MainPID --value` lesen. In der Agentensandbox können Netzwerk oder `/proc` eingeschränkt sein.

Die Laufzeit ist auf 1–86.400 Sekunden, die Probenzahl auf höchstens 5.000 begrenzt; Anfragen haben fünf Sekunden Socket-Timeout. Der Bericht enthält nur ausgewählte Diagnosefelder, keine Gerätekennung, Messwerte oder Zugangsdaten. Anwendungsmeldungen werden nur als Fehlerkennzeichen gespeichert; freie Fehlertexte werden nicht übernommen. Fehler und beobachtete Neustarts werden ausgewiesen; ein fehlgeschlagener Lauf endet nach Berichtsausgabe mit Exitcode 1. Ein erfolgreicher Beobachtungslauf bestätigt Erreichbarkeit und das Ausbleiben gemeldeter Fehler im Fenster; ob Empfang stattfand, zeigen Zustand, Frische und Zähler gesondert. Kein automatischer Dienstneustart, keine Reparatur, kein Scannerstart und keine Änderung von Einstellungen oder Messdateien.

## Nutzerentscheidung: Weblogger ohne Anmeldung · 30.11.2026

Die gesonderte authentifizierte Proxy-/Endgeräteabnahme entfällt. Der Weblogger soll unter `/klima/` ohne Anmeldung nutzbar sein. Im bestehenden nginx-Block ergänzt das Beispiel deshalb ausschließlich `auth_basic off;`. Die serverweite Anmeldung und alle anderen Dashboardpfade bleiben unverändert. Upload-Grenze 9 MiB, Backend-Limits, Loopback-Bindung sowie CSRF-/Origin-Prüfung bleiben bestehen. Die lokale Systemkorrektur ist angewendet; `/klima/api/status` wurde ohne Anmeldung mit HTTP 200 bestätigt. Das übrige Dashboard verlangt weiterhin Anmeldung. Eine Änderung der Systemdatei erfolgt nur über die ausdrücklich ausgeführte lokale Installation.

Die bisher gemessene Geschwindigkeit ist vom Nutzer vorerst akzeptiert und blockiert die Linux-Abnahme nicht. Weitere Optimierungen werden hinter Geräteuhr, Funkmodus und automatischen Historienzugriff zurückgestellt.

## Passive Funkaufnahme für die Verbindungsdiagnose

In der normalen SSH-Sitzung am BT06 bereit sein und ausführen:

```sh
sudo /usr/bin/python3 /home/mac/BT-06_Weblogger/tools/capture_radio.py
```

Der vorhandene Hostempfang bleibt eingeschaltet. Das Skript zeichnet zuerst 45 Sekunden ohne Tastenaktion auf. Erst wenn es selbst das Signal ausgibt, kurz START und danach kurz STOP drücken, nicht halten. Anschließend laufen weitere 25 Sekunden Aufnahme. Es öffnet ausschließlich den passiven `btmon`-Kanal; kein eigener Scan, keine Verbindung, kein Pairing, keine Gerätebefehle, kein Remount oder Dienstneustart. Root ist nur wegen des HCI-Monitorzugriffs nötig; in der Agentenumgebung wird dessen Öffnen verweigert.

Aufnahmen bleiben in einem neuen Verzeichnis unter `private/radio-*` (0700), Dateien 0600 und nach sudo dem aufrufenden Benutzer zugeordnet. Höchstens 8 MiB je Phase, 64 MiB freie Reserve, Abbruch/Fehler beendet nur eigene Monitorprozesse. Rohmitschnitte umfassen Adapterverkehr und bleiben unveröffentlicht. Der JSON-Bericht filtert anhand der gespeicherten Adresse, Herstellerkennung, Geräte-ID und Firmware; er enthält nur Verbindbarkeits-/PHY-Metadaten, keine Adresse oder Messwerte. Fehlende, beschädigte, fragmentierte oder verlustbehaftete Belege werden nicht als sicherer Nachweis eines Tastenfensters gewertet. Die Aufnahme allein setzt weder Uhr noch Funkmodus und bestätigt keine dauerhafte Bedeutung des Funkcodes.

## Verbindungsversuch mit passivem HCI-Mitschnitt

Nach der ersten ausgewerteten Aufnahme ist dies der nächste Schritt, ohne Tastenaktion:

```sh
sudo /usr/bin/python3 /home/mac/BT-06_Weblogger/tools/capture_connection.py
```

Keine Gerätetasten drücken. Nach 20 Sekunden Vorphase startet das Skript genau einen normalen rein lesenden Einstellungsabruf über den vorhandenen Weblogger. Es nutzt dessen CSRF-/Origin-Prüfung und vorhandenen Geräteablauf. Gerät und Adapter müssen zur lokalen gespeicherten Auswahl passen; ein bereits laufender Auftrag sperrt den Start. Der normale Leseablauf pausiert den Hostempfang und nimmt ihn anschließend wieder auf. Ein Verbindungszeitlimit ist ein aufzuzeichnender Befund und führt nicht zu automatischem Wiederholen.

Die passive Aufnahme benötigt Root; alle Gerätekommunikation des Leseauftrags bleibt im bestehenden Appdienst. Höchstens 8 MiB Mitschnitt, 64 MiB Platzreserve, maximal etwa vier Minuten einschließlich Vorphase und Auftragszeitlimit. Keine Setter, kein Pairingauftrag, kein Aufzeichnungsstart/-stopp und kein Dienstneustart. Belege liegen unter `private/connection-*`, Verzeichnis 0700/Dateien 0600 und nach sudo für den aufrufenden Benutzer lesbar. Bericht enthält nur Auftragszustand, Phasen, Zähler und gefilterte Advertising-Metadaten; die HCI-Originalaufnahme bleibt privat. Die Meldung „Aufnahme abgeschlossen“ wäre kein Beweis einer gelungenen Geräteverbindung: `read_state` und `read_error` sind gesondert zu bewerten.

Bei Abbruch beendet das Skript nur seinen eigenen Monitor. Ein bereits gestarteter Leseauftrag im Weblogger endet unabhängig davon über seinen normalen Abschluss beziehungsweise sein vorhandenes Zeitlimit und den Wiederaufnahmeablauf. Es werden keine Dienst- oder Geräte-Notfallbefehle gesendet.


## Optionaler Host-Fristtest · V0.9.12

Der echte Mitschnitt zeigt 30-Sekunden-Advertising und einen vom Host nach 21,354 Sekunden abgebrochenen Verbindungsaufbau. Das nächste Paket folgt 8,645 Sekunden später. Es gab keinen erfolgreichen Einstellungsabruf. Ein zu kurzes Hostbudget ist eine zu prüfende Hypothese, kein bestätigter Fehlernachweis. Der tatsächlich eingestellte Wert wird erst beim Test gelesen.

In der normalen SSH-Sitzung:

```sh
sudo systemctl restart bt06-weblogger.service
sudo /usr/bin/python3 /home/mac/BT-06_Weblogger/tools/capture_connection.py --host-connect-timeout-ms 60000
```

Keine Tasten drücken. Nur dieser ausdrückliche Parameter öffnet zusätzlich den Linux-Managementkanal: LE-Autoconnect-Frist lesen, Originalwert vor jeder Änderung in `host-timeout.json` speichern, auf mindestens 60 Sekunden setzen, verifizieren und nach dem einzelnen Leseauftrag zurückstellen und erneut prüfen. Der Wert betrifft vorübergehend neue LE-Verbindungsaufbauten am gemeinsamen Adapter. Bereits größere Werte werden nicht verkürzt. Der Einstellungsleser bietet jetzt 90 Sekunden Verbindungszeit; sein Gesamtauftrag bleibt auf 180 Sekunden begrenzt. Der Helfer verweigert den Hosttest bei abweichender laufender Programmversion.

Keine Änderung an Logger-Einstellungen, Uhr oder Historie; keine Systemdateien, kein Bluetooth-Neustart. Normale Fehler sowie SIGINT/SIGTERM/SIGHUP durchlaufen die Rückstellung. Bei Stromausfall oder SIGKILL kann diese ausbleiben. Dann den ausgegebenen konkreten Aufnahmeordner einsetzen:

```sh
sudo /usr/bin/python3 /home/mac/BT-06_Weblogger/tools/host_connection_timeout.py --restore /home/mac/BT-06_Weblogger/private/connection-ORDNER/host-timeout.json
```

Der Wiederhersteller nutzt den gesicherten Originalwert und verweigert das Überschreiben eines zwischenzeitlich fremd geänderten Werts. Ein fehlgeschlagener Verbindungsversuch bleibt ein gültiger Diagnosebefund; die Wiederherstellung muss separat bestätigt sein (`restored: true`). Ohne die Option bleibt das bisherige Aufnahmeverfahren ohne Hoständerung verfügbar.

Technische Grundlage: [Linux 6.12 Verbindungsereignisse](https://github.com/torvalds/linux/blob/v6.12/net/bluetooth/hci_event.c) verwendet die Host-Autoconnect-Frist auch bei explizitem LE-Aufbau. [Linux Management-Konfiguration](https://github.com/torvalds/linux/blob/master/net/bluetooth/mgmt_config.c) und [BlueZ Management-Protokoll](https://github.com/bluez/bluez/blob/master/doc/mgmt-protocol.rst) beschreiben den Parameter 0x001b sowie Lesen/Setzen der Standardkonfiguration. Daraus folgt keine Aussage über den aktuell auf diesem Adapter eingestellten Wert.


## Uhrkorrektur · V0.9.13

Der neue API-Pfad wird nach `sudo systemctl restart bt06-weblogger.service` verfügbar. Die bisherige Nutzerfreigabe für Uhrkorrektur und möglichen Gerätebestandverlust bleibt gültig; vor dem tatsächlichen Senden folgt die technische Vorbereitung über `/api/clock/prepare`. Kein erneuter Paket-/Systemeingriff erforderlich. Die Aufzeichnung bleibt gestoppt.

Die Korrektur verwendet Europe/Berlin und die kurz vor dem Senden gebildete aktuelle Hostzeit. `timedatectl` muss NTP-Synchronisierung bestätigen. Keine eingegebene beliebige Zielzeit, keine automatische Ausführung beim Starten des Dienstes. Der Getter-Jahresbeleg stammt aus dem jeweiligen verifizierten Originalarchiv; bei fehlendem oder widersprüchlichem Beleg kein Schreiben. Ein echter einzelner Setter wurde quittiert, zeigte aber beim Rücklesen keine neue Uhr; V0.9.15 ergänzt deshalb die vollständig belegte Speichersequenz, deren Hardwareprüfung noch aussteht. Ein Ablaufbericht mit `uncertain` bedeutet ausdrücklich keine Wiederholung; Originalbeleg und Gerätezustand zuerst lesen. Eigene Web-Bedienelemente folgen nach der Hardwareprüfung.


V0.9.14 behandelt den konkret nach Batteriewechsel beobachteten Initialstatus zusätzlich im Uhrpfad. Nach Dienstneustart kann die bereits autorisierte technische Uhrvorbereitung erneut beginnen. Hierfür muss der aktivierte Hostempfang kurz zuvor passende inaktive Pakete empfangen haben; fehlende oder über 90 Sekunden alte Pakete sperren weiterhin. Kein neuer Aufzeichnungsstart und keine neue pauschale Zustimmung nötig. Die tatsächliche neue Aufzeichnung wird erst separat vorbereitet und bestätigt.


## Vollständige Uhrkorrektur · V0.9.15

Nach `sudo systemctl restart bt06-weblogger.service` ist eine frische Vorbereitung nötig. Der frühere uncertain-Auftrag wird nicht weitergesendet. Die bestehende Freigabe für Uhrkorrektur und möglichen Gerätehistorienverlust gilt auch für den belegten Speicherschritt. Ablauf: aktuellen Zustand/Archiv sichern, frische Uhr schreiben, Zwischenstand/Fremdparameter prüfen, Save/Finish, endgültig zurücklesen. Save kann die Gerätehistorie löschen; die alten Hostarchive bleiben erhalten. Kein automatischer Start oder Stopp der Aufzeichnung.

Ein positives Setter-ACK reicht nicht aus. Bei jeder fehlenden oder widersprüchlichen Antwort endet der Versuch ohne Wiederholung; auch nach positivem Save muss der Zielkalender passen. Bei Status ohne Aufzeichnungsdetails wird nur die bestätigte Uhr ausgewiesen, der Aufzeichnungszustand bleibt offen. Der neue Gesamtablauf ist noch nicht am Gerät ausgeführt.


## Getrennte Jahreskodierung · V0.9.16

Der V0.9.15-Geräteversuch wurde gespeichert, liegt beim Jahr aber 20 Jahre zurück. Sein Bericht bleibt uncertain und wird nicht automatisch fortgesetzt. Nach `sudo systemctl restart bt06-weblogger.service` folgt eine neue Vorbereitung für die bereits freigegebene Korrektur. Der Encoder verwendet jetzt die separate Herstellerbasis 1980; die anschließende Getterprüfung verwendet den gerätegebundenen Archivbeleg 2000. Das neue vollständige Verfahren ist noch nicht am echten Gerät ausgeführt. Hostarchive und frühere Zeitzuordnungen bleiben erhalten; kein automatischer Aufzeichnungsstart.


Der neue vollständige V0.9.16-Uhrablauf wurde am Gerät erfolgreich ausgeführt und zurückgelesen; Bericht verified. Aktuell kein weiterer Uhrversuch oder Dienstneustart nötig. Liveempfang ist wieder frisch, Advertising gestoppt, keine Aufzeichnung gestartet. Vor einem späteren Start technische Vorbereitung und gesonderte Nutzerbestätigung verwenden; alte Historienzeitzuordnungen nicht aus der neuen Uhr ableiten.


## Neue Startvorbereitung · V0.9.17

Nach `sudo systemctl restart bt06-weblogger.service` kann die rein lesende technische Startvorbereitung auch den exakt beobachteten Initialzustand mit frischem inaktivem Advertising behandeln. Der Neustart selbst startet keine Aufnahme. Der Benutzer bestätigt erst den fertigen neuen Startplan; bisherige Freigaben zur Uhrkorrektur oder Datenlöschung ersetzen diese Startbestätigung nicht. Eine bestehende Aufnahme oder veralteter/abweichender Zustand sperrt weiterhin.

Die Uhranzeige benennt den Zeitstand der letzten gespeicherten Abfrage und die letzte bestätigte Korrektur. Das ist keine live laufende Geräteuhranzeige und keine nachträgliche Freigabe historischer Zeitzuordnungen. Bei fehlendem passenden Bericht bleiben die ungeprüften Lesarten sichtbar. Neues Uhrschreiben ist für diese Anzeige nicht erforderlich.


Der ausdrücklich beauftragte neue Start wurde unter V0.9.17 erfolgreich ausgeführt: 25-Minuten-Intervall, genau ein START und aktive Aufzeichnung anschließend sowohl über GATT als auch frisches Advertising bestätigt. Aktuell keinen weiteren Start senden; ein Dienstneustart ist dafür nicht nötig. Nächster Geräteauftrag ist rein lesend: neue Historienbasis, sobald neue Werte verfügbar sind, und anschließend Nachladen prüfen. Historienautomatik bis zu dieser Prüfung ausgeschaltet lassen.


## Mehrere erhaltene Aufzeichnungszyklen · V0.9.18

Nach `sudo systemctl restart bt06-weblogger.service` unter „Automatische Synchronisation“ den neuen Aufzeichnungszyklus anhand Beginn/Ende/Umfang wählen und „Basis speichern“. Das archiviert oder löscht keine Werte und aktiviert keine Automatik. Eindeutige Fortsetzungen derselben Reihe werden verfolgt; bei widersprüchlichen Fortsetzungen wird Nachladen wieder gesperrt.

„Automatischen Zugriff einmal prüfen“ verwendet genau den automatischen inkrementellen Lesepfad, ohne Zeitplan zu aktivieren. Ein erfolgreicher Versuch ohne neue Werte bestätigt zunächst nur Zugriff und Überlappung. Tatsächliches Anhängen neuer Werte und spätere wiederkehrende Versuche gesondert prüfen. Alte Zyklen nicht löschen, um die Basiswahl zu vereinfachen. Aktuelle Aufnahme, Geräteuhr und Aufzeichnungsintervall bleiben unverändert.


V0.9.18 ist aktiv. Der neue Zyklus wurde ausdrücklich gewählt; der automatische inkrementelle Leser hat einmal ohne Tastensignal erfolgreich 24 neue Werte ergänzt. Auswahl folgt der geprüften Fortsetzung, Gesamtstand 44. Wiederkehrendes Nachladen anschließend nach Nutzerfreigabe alle 30 Minuten aktiviert und gespeichert. Kein weiterer Dienstneustart oder manueller Loggerstart nötig. Nächsten tatsächlich geplanten Lauf über Automatikstatus (`last_attempt_at`, `last_success_at`, `last_error`, `persistence_error`) und Archivfortsetzung prüfen; die laufende Geräteaufzeichnung bleibt bei 25 Minuten.


Mehrere echte Zeitplanläufe und selbstständige Fortsetzung nach einem beobachteten Systemneustart sind unter V0.9.18 inzwischen nachgewiesen. Gerätebindung/Zykluswahl blieben erhalten, aktuelle Archivkette ohne Befund. Weiterhin laufen lassen; für diese Beobachtung weder neu starten noch die Loggeraufzeichnung erneut starten. Längeren Betrieb separat beobachten; ein kontrollierter Stromausfalltest wurde nicht durchgeführt.


## Speicheranzeige · V0.9.19

Die Anzeige verwendet den letzten integritätsgeprüften Stand des gewählten Aufzeichnungszyklus. Umfang und Zeitpunkt beachten: Seitdem kann der Logger weitere Werte aufgezeichnet haben. Die Rechnung bis 32.000 Werte beschreibt nur die Hersteller-Nennkapazität bei gleichem Intervall. Sie sagt nicht, wann die Aufzeichnung endet oder welche Daten überschrieben werden; eine garantierte freie Restdauer bleibt unbekannt. Dafür erfolgt kein neuer GATT-Abruf.

V0.9.19 wurde bereits im Loggerdienst geladen; Empfang, laufende Aufzeichnung und Automatikplanung danach bestätigt. Browserseite zum Laden der aktualisierten Anzeige neu laden. Keine weitere System- oder Geräteaktion nötig. Bei autorisierten späteren Dienstaktualisierungen zuerst laufende Aufträge und fälligen Automatiktermin prüfen; nicht in einen aktiven Leseauftrag eingreifen.


## Bedienungsanleitungen · V0.9.20

Unter „Logger / Bluetooth“ ist die BT06-Anleitung V1.4 (Englisch) als lokale PDF verfügbar. Version, Sprache und Herstellerquelle stehen am Download. Die Datei bleibt unter `private/manuals/` und gehört nicht ins öffentliche Repository. Nach der einmaligen Installation funktioniert der Download ohne Internet. Die Herstellerquelle benötigt Internet; weitere Modelle benötigen eigene geprüfte Katalogeinträge.

Auf diesem DeskPi bereits installiert und durch den Webzugang geprüft. Für eine andere Installation im Projektverzeichnis einmal ausdrücklich herunterladen:

```sh
python3 tools/install_manual.py bt06-v1-4-en --download
```

Alternativ eine bereits vorhandene Herstellerdatei übernehmen:

```sh
python3 tools/install_manual.py bt06-v1-4-en --file /pfad/zur/anleitung.pdf
```

Bei separater Datenwurzel dieselbe absolute `--root`-Adresse wie beim Weblogger verwenden:

```sh
python3 tools/install_manual.py bt06-v1-4-en --root "/absoluter/pfad/BT06 Daten" --download
```

Das gilt auch mit `--file`. Ohne `--root` bleibt das Projektverzeichnis die Datenwurzel. Beim direkten Python-Aufruf gelten relative `--root`-Pfade ab dem aktuellen Arbeitsverzeichnis; absolute Pfade vermeiden Unterschiede zu den Startskripten.

Keine Rootrechte, kein Dienstneustart und keine Gerätebefehle für den PDF-Import erforderlich. Der Import prüft Größe und PDF-Rahmen, ersetzt die Datei atomar und lässt eine vorhandene Datei bei ungültiger Eingabe unverändert. Quelle/Inhalt vor einem manuellen Dateiimport selbst zuordnen; der Import beweist keinen Dokumentstand. Keine öffentliche Weiterverteilungsfreigabe abgeleitet. Die Oberfläche zeigt fehlende Dateien an und bietet die Herstellerquelle separat an.

V0.9.20 läuft; Browserseite neu laden. Automatiktermin bei der Dienstaktualisierung erhalten, Empfang frisch, Aufzeichnung aktiv. Über mehr als 26 Stunden wurden 53 erfolgreiche geplante Abrufe ohne protokollierte Fehlversuche beobachtet, zuletzt 108 Werte. Ursprüngliche 44 Werte identisch, aktuelle Archivkette ohne Befund. Kein kontrollierter Stromausfalltest.

V0.9.21 behebt die durch die Dokumentergänzung verdeckte Kennungsprüfung in Datenrouten. Geräte- und Hosthistorie sind durch nginx wieder erreichbar; Empfang, laufende Aufzeichnung und nächster Automatiktermin nach dem Dienstladen bestätigt. Browserseite neu laden.


## Batteriewechsel vermerken · V0.9.22

Nach einem tatsächlichen Batteriewechsel unter „Logger / Bluetooth“ den angezeigten Logger prüfen, „Ich habe die Batterie dieses Loggers gewechselt“ anhaken und „Batteriewechsel vermerken“ wählen. Es wird ein Benutzervermerk im Ereignisprotokoll angelegt, einschließlich CSV-Export. Die Bestätigung gilt ausschließlich für diesen Logger; bei geänderter Auswahl muss erneut angehakt werden. Es werden keine Gerätebefehle gesendet und keine Einstellungen geändert.

Der Zeitstempel bezeichnet die Bestätigung. Eine höchstens 90 Sekunden alte, zum ausgewählten Gerät passende Funkspannung wird mit Empfangszeit angefügt. Sie beweist weder einen Wechsel noch eine volle Batterie; ohne frisches Funkpaket bleibt sie weg. Keine automatische Batterieleerwarnung und keine Prozentladung aus Spannung. Der frühere tatsächliche Wechsel wird nicht nachträglich als heutiges Ereignis eingetragen.

Bei Speicher-/Übertragungsfehlern das Ereignisprotokoll prüfen, bevor der Vermerk erneut angelegt wird. Der Button sperrt parallele Klicks; nach Abschluss oder Fehler ist eine neue ausdrückliche Bestätigung nötig. Ein bereits gespeicherter Vermerk kann bei verlorener Antwort trotzdem vorhanden sein.


## Ereignisfilter nach Messstelle · V0.9.23

Auf „Ereignisse“ die gewünschte Messstelle wählen und „Ereignisse laden“ drücken. Andere Filter gelten zusätzlich. Nach Filteränderungen ist ein erneutes Laden erforderlich; der CSV-Button exportiert alle Treffer derselben Auswahl, auch bei begrenzter Tabellenanzeige.

Die Tabelle zeigt die gespeicherte Messstellen-ID. Der Auswahlkatalog zeigt aktuelle Namen; eine Namensänderung schreibt Ereignisse nicht um. Neue Ereignisse mit Loggerbezug erhalten eine zum Host-Ereigniszeitpunkt bekannte Zuordnung. Explizite Messstellenkennungen, etwa beim Beenden einer alten Zuordnung, werden nicht durch die neue Zuordnung ersetzt. Alte Ereignisse ohne gespeicherte Kennung bleiben nur bei „Alle Ereignisse“ sichtbar. Das verhindert nachträgliche falsche Zuordnungen bei Loggerwechsel oder Load Settings. Es werden keine Original-CSV umgeschrieben.

V0.9.23 wurde im freien Zeitfenster geladen, nächster Automatiktermin erhalten, Empfang und Aufzeichnung danach bestätigt. Browserseite neu laden; kein weiterer Neustart erforderlich.


## Gemeinsamer Statistikbericht · V0.9.24

Auf „Statistik“ Datenquelle, Logger/Messstelle und Zeitraum wählen; danach den gesamten oder sichtbaren Zeitraum auswerten. Zusätzlich zu Min/Max/Mittel erscheinen Feuchtestunden, längste Phase, alle Phasen und Phasen mit erreichter Mindestdauer. Die Kriterien aus „Taupunkt / Feuchte“ werden mit Schwellen, Hysterese, Mindestdauer und gegebenenfalls ausdrücklicher Oberflächenannahme im Bericht genannt. Kriterienänderungen machen einen laufenden Bericht ungültig; verspätete Antworten ersetzen ihn nicht.

Unzureichende benachbarte Messpaare und unbekannte Zeit bleiben ausgewiesen. Phasen sind orientierende berechnete Feuchtebedingungen, kein Befallsnachweis. Gespeicherte Hostereignisse sind eine eigene Anzahl: Sie wird nur bei Hostdaten für denselben Logger-/Messstellenzeitraum berechnet. Simulation und ungeprüfte Gerätekalender bekommen keine künstliche Hostereigniszuordnung. Bei unlesbarem Ereignisprotokoll bleibt die Zahl unbekannt, die Messwertstatistik weiterhin verfügbar.

Der CSV-Button liefert weiterhin Originalmesswerte des ausgewerteten Zeitraums; er ist kein PDF-/Zusammenfassungsbericht. V0.9.24 im freien Zeitfenster geladen, anschließend Host- und Gerätebericht über nginx geprüft, Empfang/Aufzeichnung aktiv und Automatiktermin erhalten. Browserseite neu laden.


## Portables Linux-Quellpaket

Im sauberen Git-Arbeitsverzeichnis lässt sich ein Quellpaket erzeugen, ohne den laufenden Loggerdienst zu stoppen:

```sh
python3 tools/build_release.py --output private/releases
```

Das Paket enthält ausschließlich freigegebene Dateien des aktuellen Commits, einschließlich lokaler Webassets und ihrer Lizenzhinweise. `RELEASE.json` nennt Version, Commit und SHA-256 je Quelldatei; die Konsolenausgabe nennt zusätzlich SHA-256 des gesamten Pakets. Bei gleicher Werkzeugumgebung und gleichem Commit ist der Paketinhalt reproduzierbar. Bestehende gleichnamige Pakete werden nicht überschrieben; Veröffentlichung der fertigen Datei erfolgt atomar.

Messdaten, echte Konfiguration, Logs, Laufzeitdaten, Simulationen, `.venv`, private PDFs und Herstellerreferenzen gehören nicht hinein. Ein versehentlich mit Git erzwungener privater Pfad, echte Konfigurationsdateien oder Links/Spezialdateien führen zum Abbruch. Lokale Änderungen oder nicht ignorierte unversionierte Dateien verhindern den Bau. Das ist ein Quellpaket, keine Datensicherung und keine vollständige V1.0-Freigabe.

Zum eigenständigen Test auf einem Linux-Ziel in ein neues Verzeichnis entpacken und dort `./install.sh` sowie `./start.sh --port 8767` ausführen. Weboberfläche/Simulation benötigen Python ab 3.10 mit Zeitzonendaten. BLE-Pakete und BlueZ werden nicht gebündelt; die optionale BLE-Einrichtung gemäß bestehender Anleitung durchführen. Private Anleitungen separat installieren, bei separater Datenwurzel mit derselben `--root`-Adresse. Nicht versehentlich eine zweite Instanz mit demselben Bluetooth-Adapter aktivieren.

Das Quellpaket enthält kein `.git`: Der normale Webloggerbetrieb benötigt Git nicht, `update.sh` und der Paketbau selbst hingegen schon. Paketinstallationen durch ein neues entpacktes Quellverzeichnis aktualisieren. Vor dem Wechsel die alte Instanz geordnet beenden und dieselbe ausdrücklich gewählte Datenwurzel verwenden. Der Instanzschutz verhindert parallelen Betrieb derselben Datenwurzel. Keine unbekannten Archive über eine laufende Installation oder deren Daten entpacken. Eine Paketprüfung auf diesem DeskPi ist keine Abnahme anderer Architekturen oder von SMApi.


## Automatik wartet nach Leseablehnung · V0.9.25

Wenn der Logger eine Leseabfrage mit Status 3 abgewiesen hat und frisches Advertising eine inaktive Aufnahme meldet, zeigt die Automatik einen Wartegrund. Sie erzeugt dann keine weiteren automatischen Verbindungsversuche für diesen Zustand. Der letzte echte Fehler bleibt als „Letzter Abruf“ sichtbar. Das beweist keinen leeren Speicher und startet keine Aufnahme.

Manuelles Lesen bleibt verfügbar. Ein gestoppter Logger ohne vorherige Status-3-Ablehnung wird weiterhin nach Zeitplan gelesen. Bei frischem aktivem Aufzeichnungsstatus verwendet die Automatik wieder den bestehenden Termin und die normalen Schutzprüfungen; gespeicherte Basis und Daten werden nicht zurückgesetzt. Wer die Automatik ausdrücklich neu speichern will, kann dies weiterhin tun. Alte Zustandsdateien bleiben lesbar.


## Überarbeitete Bedienoberfläche · V0.9.26

Navigation: „Beobachten“ enthält Übersicht, Verlauf, Taupunkt/Feuchte und Statistik. „Verwalten“ führt zu Messstellen, Logger, Ereignissen und Export. Allgemeine Einstellungen, Testdaten und Diagnose stehen unter „Werkzeuge“. Auf kleinen Bildschirmen das Menü oben mit „Menü“ öffnen; Seitenwahl oder Escape schließt es wieder. Ein Sprunglink erlaubt Tastaturzugang direkt zum Inhalt.

Die Übersicht konzentriert sich auf Messwerte und direkte Folgeaktionen. Datenquelle und Zeitbasis bleiben auf Datenseiten sichtbar; auf Einrichtungs-/Diagnoseseiten entfallen sie. Der Kopfstatus nennt ausdrücklich den Loggerzustand: frischer Funkempfang ist kein Nachweis einer laufenden Aufnahme. Die bestätigte gestoppte Aufnahme wird weiterhin als gestoppt angezeigt.

Auf „Logger“ bleiben Empfang, Historiennachladen und Automatikstatus direkt sichtbar. Technische Empfangsdetails, gesicherte Historienstände, Batterievermerke, Geräteeinstellungen, Aufnahmestart und Verbindungseinrichtung lassen sich bei Bedarf aufklappen. Offene Vorbereitungen oder unbestätigte Geräteaktionen öffnen ihren Bereich und tragen „Prüfung offen“; Bestätigungsfelder werden dadurch nicht aktiviert. Bedienungsanleitungen bleiben direkt auf der Loggerseite verfügbar. Auf Diagnose sind einzelne Prüfungen aufklappbar. Die Darstellung ändert keine Messwerte, Einstellungen oder Geräteaktionen.

Hell/Dunkel weiterhin unter „Einstellungen“ wählen und mit Save Settings übernehmen. SVG-Favicon und ICO-Fallback bleiben lokal. Nach Freischaltung Seite neu laden, bei alter Darstellung einmal vollständig mit Strg+F5 neu laden. V0.9.26 läuft; kein weiterer Dienstneustart erforderlich.


## Gemeinsame Datenwahl · V0.9.27

Auf Verlauf, Taupunkt/Feuchte, Statistik und Export steht oben „Auswahl ändern“. Die Zusammenfassung nennt den aktuellen Logger und Zeitraum sowie gegebenenfalls die Messstelle. Aufklappen zeigt dieselben Auswahlfelder auf jeder dieser Seiten: je nach Quelle Testlauf/Historienstand, Logger, Messstelle, Zeitraum und freie Von-/Bis-Zeit. Die Auswahl bleibt beim Seitenwechsel erhalten. Auf Übersicht und Einrichtungsseiten wird dieser zusätzliche Bereich ausgeblendet.

Für Statistik oder Feuchteauswertung muss nicht erst der Klimaverlauf geöffnet werden. Nach Auswahländerung auf der jeweiligen Seite die Auswertung erneut starten; beim Export die Spaltenauswahl erneut vorbereiten. Frühere Berichte behalten ihren beschrifteten Berichtszeitraum und werden als veraltet markiert. Veraltete laufende Antworten und Export-/Zeitzuordnungszustände werden nicht für eine neue Auswahl übernommen. Außerhalb des Verlaufs wird dabei kein unsichtbares Diagramm geladen.

„Sichtbarer Diagrammausschnitt“ ist erst mit passender geladener Grafik verfügbar. Die Schnellaktion „Verlauf ansehen“ lädt die aktuelle Auswahl. Freie Zeitangaben behalten ihre bisherige Bedeutung: Browser-Ortszeit bei Host-/Testdaten, ungeprüfter Gerätekalender bei Gerätehistorien. Gerätehistorien erhalten dadurch keine neue UTC-Zuordnung.

Nach Freischaltung Seite neu laden. Die Geräteaufzeichnung bleibt gestoppt; Auswahlwechsel lösen keine Loggerbefehle aus.
