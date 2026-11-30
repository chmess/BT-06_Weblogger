# Roadmap und Prioritäten

P0 = Muss für Linux V1.0. P1 = Wunsch nach stabiler Grundversion. P2 = spätere Erweiterung. Diese Priorisierung hat Vorrang bei terminlichen oder funktionalen Konflikten mit der Projektbeschreibung. Technisch nicht unterstützte Hardwarefunktionen dokumentieren.

## Aktuelle Nutzerprioritäten · 30.11.2026
- Proxy-/Endgeräteabnahme mit Anmeldung entfällt. `/klima/` soll ohne Login nutzbar sein; andere Dashboard-Anwendungen bleiben geschützt. Die lokale nginx-Ausnahme ist vorbereitet, noch nicht angewendet.
- Bisherige Geschwindigkeit ist vorerst ausreichend. Weitere Erstabfrage-Optimierung ist kein V1.0-Blocker.
- Vorrang haben Geräteuhr, Funkmodus/Long Range und zuverlässiger automatischer Historienzugriff.

## Bestätigte Änderungen / aktueller Stand
- Windows einschließlich früher Machbarkeitsprüfung zurückgestellt, bis Linux funktioniert.
- Keine gesonderte Backup-/Restore-Funktion. Save Settings / Load Settings für Programmeinstellungen genügen. Vor destruktiven Geräteaktionen reguläre Historie vollständig auslesen und Nutzerbestätigung verlangen.
- V0.1.0 umgesetzt: Offline-Weboberfläche, Save/Load Settings, getrennte synthetische CSV-Testläufe, lokaler ECharts-Verlauf, Roh-CSV-Export, Diagnosewerkzeuge und explizite BLE-Suche/GATT-Verbindungsprüfung mit optionaler Betriebssystem-Kopplung.
- V0.2.0 installiert und getestet: lesender Advertising-Empfang des belegten BT06-2.05-Formats, getrennte echte CSV-Datenquelle, Start/Pause, Datenalter und Export. Realer Empfang und wiederholte CSV-Speicherung im installierten Dienst erfolgreich; tatsächliche Browseransicht einschließlich CSV-Export geprüft.
- Private Zigbee-Vorlagen lokal möglich, keine persönlichen Gerätekennungen im Repository.
- V0.3.0-dev installiert: GATT ohne Pairing und vollständige Historienübertragung am realen BT06 erfolgreich. Sicherer Monats-CSV-Import, identische Wiederholungen ohne Kopie, getrennte Historienstände, Gerätezeit-Verlauf und Originalexport implementiert und geprüft. Manuelle BLE-/API-Strecke automatisiert und anschließend im installierten Dienst am realen BT06 geprüft; CSV-Integrität, Originalexport, unveränderter vorheriger Datenbestand und Wiederaufnahme mit frischem Liveempfang erfolgreich. Die Erweiterung V0.3.1-dev ergänzt geprüftes bereichsweises Nachladen mit 16 Vergleichswerten und einen gemeinsamen Verlauf für exakt fortgesetzte Reihen. Neuer Treiber am Gerät erfolgreich; Historien-/Nachladefunktionen inzwischen im installierten Dienst verfügbar. V0.3.2-dev ergänzt eine standardmäßig ausgeschaltete, gerätegebundene Automatik mit Fehlerwartezeiten und platzsparender Ablage. Ablauf synthetisch geprüft; realer Versuch ohne Tastendruck endete im aktuellen Modus im Timeout. Nutzer bestätigt Europe/Berlin für den bisherigen Datenstand; davon abgeleitete Kalenderzeiten sind separat exportierbar, tatsächliches Gerätedatum bleibt ungeprüft. Unbeaufsichtigter Zugriff im geeigneten Gerätemodus, tatsächliche Zeitkorrelation und verschobene/uneindeutige Reihen bleiben offen. März-Historie laut Nutzer mit erster Inbetriebnahme plausibel; keine automatische Zeitkorrektur.
- V0.4.0-dev teilweise installiert: belegte Geräteeinstellungen rein lesend am BT06 geprüft; integrierter Leseweg im laufenden Dienst mit acht Abfragen, neuem geprüften Stand und wiederaufgenommenem Liveempfang bestätigt. Sichere Rohbeleg-/Zusammenfassungsablage und Anzeige implementiert. Änderungsvorschau für Name/Sendeintervall/Sendeleistung vorbereitet, noch durch Dienstneustart zu aktivieren: Alt-/Neuwerte, Erhalt ungespeicherter Entwürfe, Sperre bei ersetztem Einstellungsbeleg, Hinweis auf vollständige Auslesung und ausdrückliche Bestätigung vor späterem Schreiben. Kein Geräteschreibpfad. Funkmoduscode noch nicht als Long Range zugeordnet; unbekannte SDK-Standardfelder werden nicht übernommen. BlueZ-Cacheverlust wird durch Identitäts-/Firmware-geprüfte Suche behandelt, automatische Verbindung berücksichtigt das langsame Advertising. Ohne Tastenaktion weiterhin Timeout; geeigneter unbeaufsichtigter Zugriff bleibt offen.
- V0.4.1-dev vorbereitet: gezielter Schreibpfad für Name, Sendeparameter und Aufzeichnungsintervall, noch nicht am realen Gerät getestet. Zweistufige Vorbereitung/Bestätigung mit Einmaltoken; gesamte aktuelle Historie vor Stop sowie danach nochmals dauerhaft lesen, ausschließlich belegte Parameter, Zwischenprüfung vor Save/Abschluss und finales Rücklesen. Unklare Antworten ohne Wiederholung/Rollback; Aufzeichnung bleibt gestoppt. Keine Reset-/Start-/Unlock-/Uhrfunktion. 99 Tests und synthetische Browserprüfung erfolgreich. Aktivierung und erster realer Test stehen aus.
- V0.4.2-dev Korrektur vorbereitet: V0.4.1 ist aktiviert; integrierte Vorbereitung und volle Historienprüfung real erfolgreich. Nach konkreter Freigabe Stopp und Parameterbefehl bestätigt, jedoch vor Save wegen Zwischenvergleich abgebrochen. Nachlesung: alter Intervallwert, App-Stopp, keine Historienlöschung. Vor-Commit-Prüfung akzeptiert künftig nur Ausgangs- oder Zielblock bei konkret geändertem Feld; finale Prüfung bleibt streng. Zwischenbelege auch bei Abweichung dauerhaft, bereits gestopptes Gerät ohne erneuten Stop. 103 Tests und Browserprüfung; korrigierter realer Save-/Abschlusstest nach Dienstaktualisierung ausstehend.
- V0.4.3-dev installiert und geprüft: gezielter Aufzeichnungs-Setter, Save und Abschluss real erfolgreich; Zielwert über neue reine Leseverbindung bestätigt, übrige Parameter unverändert. Nach Save liefert Status acht Nullbytes ohne Aufzeichnungsdetails; Advertising meldet Initialzustand. Parametererfolg wird getrennt vom Aufnahmezustand bewertet. Rein lesende Nachprüfung vollständiger ACK-/Historienbelege und strikt passender Werte, gegebenenfalls aus Originalantwort nach Commit ganz ohne zusätzliche BLE-Anfrage. 110 Tests und Browserprüfung; aktivierte Nachprüfung anhand echter Originalbelege bestätigt, ohne zusätzliche BLE-Anfrage oder geänderte Schreib-CSV. Originalhistorie erhalten, Hostempfang frisch. Kein Start und kein Reset.
- Hardwarestand: BT06 anhand Foto/Advertising zugeordnet, Firmwareformat 2.05, Livewerte und GATT-Service geprüft. Mit dokumentierten kurzen Tastenaktionen erfolgreich; eine weitere Verbindung gelang mit nur kurzem STOP. Unbeaufsichtigte Verbindung auch mit längerem Zeitfenster nicht erfolgreich; genaue Ursache/Funkmoduszuordnung noch offen.

- V0.4.4-dev installiert: kontrollierter Aufzeichnungsstart mit Vollhistorien-/Leerstandsbeleg, Bestätigung und lesender Zustandsprüfung. 119 Tests und Browserprüfung bestanden. Reale Leseverbindung erfolgreich, Historienumfang mit Status 3 abgewiesen; Bedeutung unbekannt, kein Leerstand behauptet, Start gesperrt. Kein Startbefehl gesendet.

- Historischer Stand V0.4.5: installiert; originale SDK-Abfragereihenfolge real geprüft, weiterhin Status 3 ohne Zähler. Rohbeleg gespeichert. Nutzer autorisiert ausdrücklich Werksreset; geprüfte Herstellerunterlagen und aktuelle offizielle App liefern dafür keine bestätigte Prozedur (BT06-ClearFlash leer). Kein Reset/Start gesendet. Herstelleranleitung für Werksreset erforderlich. Nutzer hat anschließend Fortfahren ohne Werksreset und einmaligen Start trotz unbekanntem Bestand freigegeben. V0.4.6 vorbereitet: eng begrenzte Ausnahme mit Zusatzbestätigung und geprüfter Alt-CSV sowie rechnerische Speicherdauer. V0.4.6 läuft: genau ein Start positiv bestätigt und aktive Aufzeichnung anschließend per GATT-Status 16 nachgewiesen; gewähltes Intervall unverändert, Originalhistorie erhalten. Uhrkorrektur weiterhin offen.

- V0.4.7 vorbereitet: belegte Temperatureinheit °C/°F im geschützten Einstellungsablauf. Intervall und übrige Rohfelder bleiben erhalten; Altgeschichte wird vor Einheitenwechsel in bisheriger Einheit gesichert. Keine reale Änderung ausgeführt. Geräteuhr, Funkmoduszuordnung und übrige unbestätigte Felder bleiben offen.

- V0.4.7 im Dienst aktiviert. V0.4.8 vorbereitet: Temperatur-/Feuchtealarmgrenzen und Aktivierung im geschützten Einstellungsablauf; Originaltypen und Verzögerungen erhalten. Temperaturbearbeitung nur bei unverändertem °C-Modus. Hardwareänderung nicht ausgeführt; Uhr, Funkmoduszuordnung und weitere unbestätigte Felder weiterhin offen.

- V0.4.8 im Dienst bestätigt. V0.5.0 vorbereitet: erweiterte Zeitvorgaben, Vor-/Zurückblättern des sichtbaren Ausschnitts, Original-CSV für Zoomfenster und bedienbares Vollbild. Exakte Zeitnavigation über die Zeitumstellung geprüft. Weitere V0.5-Punkte wie manuelle Achsengrenzen und persistente Ansichten noch offen; unbekannte V0.4-Gerätefunktionen bleiben separat offen.

- V0.5.0 im Dienst bestätigt. V0.5.1 vorbereitet: unabhängige automatische/manuelle Temperatur-/Feuchteachsen, Standardachsen und gespeicherte Browseransichten je Quelle/Logger/Datenstand. Ansicht stellt Zeitraum, Zoom, Achsen und Kurvenauswahl wieder her, auch nach Browserneuladen. Gerätefunktionen mit fehlendem Protokollnachweis bleiben weiterhin offen; V1.0 ist nicht abgenommen.

- V0.5.1 im Dienst bestätigt. V0.6.0 vorbereitet: Taupunkt, absolute Feuchte, Sättigungs-/Partialdruck und Oberflächenrechner mit 70/80-%-Temperaturen, Feuchte und Taupunktabstand; Taupunktkurve und Verdichtung mit Erhalt abgeleiteter Extrema. 32 gezielte Python-Tests und Browserprüfung bestanden. Als Nächstes innerhalb V0.6: zeitabhängige Risikoauswertung mit Annahmen, Datenlücken, Mindestdauer und Hysterese.

- V0.6.0 im Dienst bestätigt. V0.6.1 vorbereitet: zeitabhängige Luft-/Oberflächenfeuchtephasen, Kondensationsindikator, Mindestdauer/Hysterese, unbekannte Zeit und sichtbarer Ausschnitt. 25 gezielte Python-Tests und Browserprüfung bestanden. Kriterien gelten für einzelne Auswertungen; messstellenbezogene Persistenz, automatische Ereignisse und Gesamt-Abnahme bleiben offen.

- V0.6.1 im Dienst bestätigt. V0.7.0 vorbereitet: Grundstatistik mit Min/Max, Stichproben-/Zeitmittel und Datenabdeckung für Lufttemperatur, Feuchte, Taupunkt und absolute Feuchte; Original-CSV für den Berichtszeitraum. 25 gezielte Python-Tests und Browserprüfung bestanden. Als nächster V0.7-Schritt: dauerhafte Ereignisse und Filter; erweiterte Exporte bleiben offen.

- V0.7.0 im Dienst bestätigt. V0.7.1 vorbereitet: dauerhafte Betriebsereignisse als Monats-CSV, Filter und vollständiger gefilterter Export. Gesamtsuite 163 Tests plus zusätzlicher Warn-/Fehlertest und Browserprüfung bestanden. Empfangs-/Auftragsintegration bleibt ohne neue BLE-Befehle. Automatische Klima-/Batterieereignisse und erweiterte Exportauswahl innerhalb V0.7 weiterhin offen.

- V0.7.1 im Dienst und erste echte Ereignisablage bestätigt. V0.7.2 vorbereitet: zusätzliche CSV-Spaltenauswahl mit optionalen Klimagrößen, Originalauflösung und verpflichtender Zeit-/Qualitäts-/Modellkennzeichnung; gewählter Zeitraum, sichtbarer Ausschnitt oder Statistikbericht. 25 gezielte Python-Tests und Browserprüfung bestanden. Automatische Klima-/Batterieereignisse sowie weitere V0.8-/V0.9-Arbeiten bleiben offen.

- V0.7.2 im Dienst bestätigt. V0.8.0 vorbereitet: Messstellen mit stabiler ID, Raum/Beschreibung/Kriterien, Zuordnung ab Hostzeit und unveränderlicher früherer Intervallbedeutung. Neue Live-CSV nutzt die Messstellen-ID; Loggerhistorie bleibt ohne sichere Zeitzuordnung unberührt. Gesamtsuite 179 Tests und Browserprüfung bestanden. Nächste V0.8-Schritte: gemeinsames Save/Load und messstellenbezogene Auswahl/Auswertung; automatische Warnungen weiterhin offen.

- V0.8.0 im Dienst bestätigt. V0.8.1 vorbereitet: gemeinsames Save/Load mit Änderungsvorschau, optionalem Messstellenimport und atomarer Konfiguration. Frühere Historie und aktuelle Loggerbindungen bleiben geschützt; keine Wiederherstellung aktiver Bindungen aus Dateien. Gesamtsuite 191 Tests, abschließend 12 Konfigurations-Kerntests und Browserprüfung bestanden. Als Nächstes: messstellenbezogene Auswahl/Auswertung und Diagnose; automatische Warnungen und Dauerbetriebsabnahme weiterhin offen.

- V0.8.1 im Dienst fehlerfrei bestätigt. V0.8.2 vorbereitet: Messstellenfilter innerhalb des gewählten Loggers für Host-Empfänge, Diagramm, Statistik, Feuchteauswertung und alle CSV-Varianten. Original-ID plus damalige Host-Zuordnung erforderlich; Zuordnungsgrenzen unterbrechen auch verdichtete Kurven und Zeitbewertung. 198 Tests und vollständige Browserprüfung bestanden. Weiter offen: Zusammenführung mehrerer Logger je Messstelle, Diagnoseausbau, automatische Warnungen und Dauerbetriebsabnahme.

- V0.8.2 im Dienst fehlerfrei bestätigt. V0.8.3 vorbereitet: Diagnose für Konfigurations-/Ereignisablage sowie manuell ausgelöste, begrenzte Empfangs-CSV-Prüfung ohne Änderungen. 206 Tests und vollständige Browserprüfung bestanden; echter Hostbestand rein lesend ohne Befund geprüft. Historien-/Simulationsintegrität, Zusammenführung mehrerer Logger, automatische Warnungen und Dauerbetriebsabnahme bleiben offen.

- V0.8.3 im Dienst fehlerfrei bestätigt. V0.8.4 vorbereitet: Messstellenansicht über historische Loggerwechsel für Host-Empfänge, Diagramm, Statistik, Feuchteauswertung und CSV mit verpflichtendem Logger-Nachweis. 13 gezielte Python-Prüfungen und fokussierte Browserprüfung bestanden; künftige Prüfungen nach Änderungsumfang statt regelmäßiger Gesamtläufe. Offen bleiben insbesondere automatische Warnungen, Historien-/Simulationsdiagnose und Dauerbetriebs-/Performanceabnahme.

- V0.8.4 im Dienst fehlerfrei bestätigt. V0.8.5 vorbereitet: automatische Feuchteindikatoren aus neu dauerhaft gespeicherten, zugeordneten Host-Empfängen; Messstellenkriterien, Mindestdauer/Hysterese und optionale Oberflächenannahme, Ereignis-CSV und Übersicht. Unterbrechungen/Neustart bleiben unbekannt, keine rückwirkenden Geräte-/CSV-Alarme. 29 gezielte Python-Prüfungen und fokussierte Browserprüfung bestanden. Offen bleiben Batterieereignisse, Historien-/Simulationsdiagnose, dauerbetriebliche Abnahme und weitere nachweisbare Gerätefunktionen.

- V0.8.5 im Dienst fehlerfrei bestätigt. V0.8.6 vorbereitet: begrenzte rein lesende Diagnose ausgewählter Historienstände einschließlich Nachladebasis, Prüfsummen, Sequenzen, Anzahlen und Inhaltskennungen. Sieben gezielte Tests und mobile Browserprüfung bestanden; neuester echter Archivstand ohne Befund geprüft. Weiter offen: Simulationsdiagnose, Batterieereignisse ohne geratene Warnschwelle, Dauerbetriebs-/Performanceabnahme und weitere belegbare Gerätefunktionen.

- V0.8.6 im Dienst fehlerfrei bestätigt. V0.8.7 vorbereitet: begrenzte rein lesende Strukturdiagnose synthetischer Testläufe mit Kennzeichnung, Zeitraster/Szenario-Lücken und Vollständigkeit; fehlende Referenz-Prüfsummen ausdrücklich ausgewiesen. Sechs gezielte Tests und mobile Browserprüfung bestanden. Als nächster größerer Abschnitt folgen Dauerbetrieb, Ressourcen-/Performanceabnahme und portable Betriebsabläufe; Batterieereignisse und weitere Gerätefunktionen bleiben an Belege gebunden.

- V0.8.7 im Dienst fehlerfrei bestätigt. V0.9.0 vorbereitet: erste CPU-/RAM-Baseline, isolierter Million-Zeilen-Benchmark, kompakte Diagrammverarbeitung mit 81,5 % geringerem Spitzen-RAM und identischer Ergebnissignatur sowie serialisierte Hauptaktualisierung. Gezielte Funktions-/Randfallprüfungen bestanden. Noch keine Dauerbetriebs-, HTTP- oder SMApi-Abnahme; große Statistik-/Exportabfragen und lange Diagrammlaufzeiten bleiben Engpässe (docs/PERFORMANCE.md).

- V0.9.0 im Dienst fehlerfrei bestätigt. V0.9.1 vorbereitet: vollständige CSV-Vorbereitung in privater temporärer Datei, danach blockweise Übertragung mit genauer Länge; Fehler-/Abbruchschutz, Größen-/Platzbudget und ein Download gleichzeitig. Im isolierten Million-Zeilen-Vergleich 93,3 % weniger Spitzen-RSS bei identischer CSV, rund zwei Sekunden längere Vorbereitung. 24 gezielte Python-Prüfungen und fokussierter Browserablauf bestanden. Weiter offen: reale SSD-/HTTP-Last, große Statistikabfragen, Wiederanlauf und Dauerbetrieb.

- V0.9.1 im Dienst fehlerfrei bestätigt. V0.9.2 vorbereitet: konsistente --root-Betriebsabläufe, privater Prozessfingerabdruck, tatsächliche Flock-/PID-Prüfung und sichere Trennung von portablem Server und Systemd-Hauptprozess. Sechs isolierte Betriebsprüfungen mit geordnetem Wiederanlauf und unveränderten Testoriginalen/Einstellungen bestanden. Update-Vorprüfung erkennt weitere eigene Datenwurzeln. Noch offen: unerwarteter Prozessabbruch/Stromausfall, längerer Echtbetrieb, HTTP-/Datenträgerlast und weitere Performance-/Hardwaregrenzen.

- V0.9.2 im Dienst fehlerfrei bestätigt. V0.9.3 vorbereitet: unerwarteter Prozessabbruch/Wiederanlauf in isolierter Kopie geprüft, bestätigte Einstellungen und Original-Historienbytes erhalten, Pending-Einstellungen/Generatorfragmente nicht als vollständig übernommen. Unterbrochene Aufzeichnungsstarts sichtbar, kein automatisches Wiederholen. Sechs gezielte Prüfungen bestanden. Weiter offen: Stromausfall/Datenträgerfehler, reale unterbrochene BLE-Aufträge, längerer Betrieb und HTTP-/Datenträgerlast.

- V0.9.3 im Dienst fehlerfrei bestätigt. V0.9.4 vorbereitet: begrenzter Diagrammcache mit Inhaltsabgleich und korrekter Invalidierung bei Datei-/Messstellenänderungen. Unveränderte Million-Zeilen-Abfrage im isolierten Funktionsvergleich nach erster Berechnung etwa 0,76 s; kalte Abfrage etwa 40 s. 19 gezielte Prüfungen bestanden. Aktuelle gleitende Fenster bleiben beim bisherigen Weg. Offen bleiben schnelle kalte Großabfragen, große Statistik, reale HTTP-/Datenträgerlast und längerer Betrieb.

- V0.9.4 im Dienst fehlerfrei bestätigt. V0.9.5 vorbereitet: lange Host-CSV-Leser blockieren neue Speicherungen nicht mehr; begrenzter vollständiger Lesestand ohne Gesamtkopie. 26 gezielte Prüfungen bestanden. Isolierter echter HTTP-/ext4-Lauf mit einer Million künstlichen Hostzeilen: kalt 53 s, identische Wiederholung etwa 1,2 s, vollständiger bytegeprüfter CSV-Transfer 49 s. Status früh im Lauf reaktionsfähig; kein BLE-/Proxy-/Dauerlastnachweis. Große kalte Abfragen und längerfristiger Betrieb weiter offen.

- V0.9.5 im Dienst bestätigt. V0.9.6 vorbereitet: gleiche CSV-Integritätsprüfung mit weniger Python-Aufrufen. Isolierte 50.000-Zeilen-Hostabfragen im Median rund 3–7 % schneller, vier vollständige Ergebnissignaturen unverändert. Große kalte Abfragen, BLE-/Proxy-Last und längerer Betrieb bleiben offen. Aktivierung beim nächsten regulären Neustart genügt.

- V0.9.7 vorbereitet: schlankeres gemeinsames CSV-Einlesen mit unveränderten Formaten/Integritätsprüfungen. Im isolierten 50.000-Zeilen-Vergleich weitere rund 11–17 % weniger Laufzeit gegenüber V0.9.6, vollständige Ergebnissignaturen identisch. Diagrammalgorithmus unverändert; Aktivierung zusammen mit V0.9.6 beim nächsten regulären Neustart. Große Erstabfragen und die reale Dauerlastabnahme bleiben offen.

- V0.9.7 im isolierten echten HTTP-Millionenlauf geprüft: Diagramm rund 44 s, identische Wiederholung 1,2 s, CSV rund 40 s; Spitzen-RSS rund 68 MiB. Vollständige Diagramm-/CSV-Signaturen stimmen mit V0.9.5 überein. Status über die gesamte Erstabfrage stichprobenweise erreichbar (146 erfolgreiche Antworten, Maximum 0,43 s). Messhelfer und Dokumentation ergänzt, kein zusätzlicher Dienstneustart für diesen Prüfschritt. Weiter offen: schnelle große Erstabfragen, Proxy-/BLE-Last, kalter Datenträger, Stromausfall und Dauerbetrieb.

- V0.9.8 vorbereitet: CSV-Kodierung/Budgetprüfung blockweise mit zusätzlichem 64-KiB-Puffer. Im isolierten 50.000-Zeilen-Vergleich rund 8 % kürzere CSV-Vorbereitung, vollständige Bytes unverändert. Zehn gezielte Prüfungen bestanden; Größenlimit, Reserve und Flushfehler vor Downloadbeginn geprüft. Keine neue Million-Zeilen-Messung; Aktivierung beim nächsten regulären Neustart.

- V0.9.9 vorbereitet: offene V0.5-Grenzlinien und farbige Luftfeuchte-Orientierungsbereiche ergänzt, auf Wunsch ausblendbar. Programmgrenzen oder aktuelle Messstellenkriterien mit Revisionsprüfung; keine Behauptung historischer Warnphasen. Elf gezielte Browserprüfpunkte einschließlich Zoom, Reload, Kriterienwechsel, manuellen Achsen und Mobilansicht bestanden. Finale UI-Gesamtabnahme und reale Dauerlastprüfung bleiben offen.

- V0.9.9 im Dienst bestätigt. V0.9.10 vorbereitet: Proxy-Beispiel korrigiert, verständliche Fehler für Anmeldung/Upload-Limit/Backend-Ausfall. Isolierter authentifizierter nginx-/App-Test reproduziert 16k-Importfehler und bestätigt 9m-Korrektur, Login, Anwendungslimits und unveränderte gespeicherte Einstellungen. Zehn API-Antwortprüfungen bestanden. Echte nginx-Korrektur liegt lokal bereit, ist wegen schreibgeschütztem /etc noch nicht angewendet; authentifizierte Endgeräte-/Proxy-Lastabnahme bleibt offen.

- Nach Nutzerinstallation echte nginx-Datei mit 9m bestätigt; V0.9.10 ohne Ablagefehler, anonymer Zugriff bleibt geschützt. Isolierte Parallelprüfung mit drei HTTP-Lesern auf 100.000 künstlichen Zeilen und 70 gleichzeitigen Empfänger-Speicherungen bestanden: Originalpräfix unverändert, laufende Antworten konsistent, Folgeabfrage vollständig. Das ist kein echter BLE-/Dashboard-Last- oder Dauerbetriebsnachweis. Authentifizierter Proxyzugriff, reale BLE-Last, kalter Datenträger und Stromausfall bleiben offen. Kein neuer Dienstneustart für diesen Prüfschritt.

- Kurze echte Betriebsbeobachtung V0.9.10 abgeschlossen: 120 Sekunden/25 Proben ohne gemeldete Fehler oder Neustart, rund 33,4 MiB RAM und 1 % eines CPU-Kerns. Laufender Advertising-Empfang beobachtet (Dienstzähler +3 Aussendungen/+2 gespeicherte Werte, alle Proben frisch). Wiederverwendbarer rein lesender Helfer ergänzt. Keine Aussage über Langzeitstabilität oder Empfang unter Großabfragen; kombinierte echte BLE-/Proxy-Last, Stromausfall und SMApi bleiben offen. Kein Dienstneustart erforderlich.

- Begrenzte echte Host-Abfragen V0.9.10 geprüft: 19 Runden/90 Sekunden, sämtliche Verlauf-/Statistik-/CSV-Prüfungen erfolgreich; maximal rund 0,65/0,70/0,48 s HTTP-Zeit bei rund 1,7 MiB Quelle. Natürliches Advertising während einer Runde beobachtet, gespeicherter Wert zwischen Runden hinzugekommen. Keine Aussage über Großbestand oder echte Speicherung exakt bei aktivem Leser; dafür bisher nur synthetischer Nachweis. Vollständige Ressourcenbegleitmessung nicht gewertet, kurze Ergänzungsrunde separat dokumentiert. Kein Dienstneustart erforderlich.

- V0.9.11 vorbereitet: Gerätezeit zeigt beide vorhandenen Jahreslesarten statt allein der 2000-Variante. Neuere lokale Hersteller-App statisch geprüft: BT06-Uhrsetter zieht 1980 ab, Uhrgetter addiert 1980; dies bestätigt die Referenz, löst aber die Geräte-/Historienabweichung nicht. Keine Uhr- oder Funkänderung. Nächster Hardwarepunkt ist ein frischer rein lesender Vergleich.

## P0 – Muss
- Portable Linux-Anwendung nach ESPA-Monitor-Konzept; Start/Stop/Status, optional systemd; PC/Server/Pi, lokale responsive Weboberfläche, offline, gemeinsame API und Windows-kompatible Datenformate. Keine Datenbank.
- BLE-Suche, Auswahl, Identifikation, Live-Temperatur und Feuchte, Batterie/RSSI/Firmware/Status soweit verfügbar, Wiederverbindung, Fehlererkennung, komplette Historie, automatische Synchronisation/Nachladen, Speicherbelegung.
- Alle nachweislich unterstützten BT06-Einstellungen lesbar und schreibbar, insbesondere Name/Beschreibung, Temperatur-Einheit, Aufzeichnungs- und Sendeintervall, Sendeleistung, Long Range, Temperatur-/Feuchtealarme, Zugangsschlüssel, Gerätezeit, Startverzögerung, Speicherverhalten, Start/Stop. Vor potenziell destruktiver Änderung vollständiges Historienauslesen verifizieren, Zustimmung, Rücklesen.
- CSV nativ: UTF-8, Semikolon, Dezimalkomma, ISO-8601 mit Offset, pro Logger/Monat, unbegrenzte Speicherung, Dedupe, chronologische Historie, Datenlücken, Zeitumstellung, robuste Schreibvorgänge, beschädigte Zeilen erkennen. JSON-Konfiguration mit Save Settings / Load Settings, historische Messstellenzuordnung.
- Deutsche kompakte responsive UI, Maus/Touch, hell/dunkel, einklappbare Expertenoptionen, dynamische Verfügbarkeit, lokal gebündelte Assets. Seiten Übersicht, Verlauf, Schimmelrisiko, Statistik, Ereignisse, Logger, Messstellen, Export, Einstellungen, Diagnose.
- Übersicht: Temperatur, rF, Taupunkt, absolute Feuchte, Klimastatus, Dauer kritischer Bedingungen, Batterie, RSSI, Verbindung, Speicher, Aufnahme, letzte Messung/Sync, Diagramm, Warnungen, Export; alte Werte kennzeichnen.
- Interaktive Charts: Mouseover, Fadenkreuz, Datum/Uhrzeit, aktive Werte, Mausrad/Touchzoom, Verschieben, Kurven einzeln an/aus, Navigator, freie Zeitraumwahl, Presets (1/6/12/24/48 h, 7/14/30 d, 3/6 Monate, Jahr, alles), vorher/nachher, Vollbild, automatische/manuelle Achsen, Reset, Live, Grenzen/Warnflächen, Datenlücken, persistente Einstellungen und Export. Liveupdates erhalten manuellen Zoom und Auswahl. Flüssige Langzeitdarstellung, Min/Max erhaltende Verdichtung.
- Klimaberechnungen: Taupunkt, absolute Feuchte, Sättigungs-/Partialdruck, kritische Wandtemperaturen bei 70/80 % Oberflächen-rF, Oberflächenfeuchte und Taupunktabstand bei gemessener/angenommener Wandtemperatur. Berechnungen und Annahmen kennzeichnen.
- Zeitabhängige Schimmelrisikowarnungen: individuell konfigurierbare Luft-/Oberflächengrenzen, Mindestdauer/Hysterese, Feuchtestunden, zusammenhängende Phasen, Kondensation, Begründung, unzureichende Daten, manuelle Wandtemperatur oder Differenz, interaktiver Rechner. Keine Schimmelwahrscheinlichkeit.
- Grundstatistik über frei wählbare Zeiträume: Min/Max/Mittel, Feuchtestunden, längste kritische Phase, Ereignisanzahl, Datenabdeckung/Lücken; keine falsche Wertung fehlender Daten.
- Ereignis-CSV und Filter: Klima-/Kondensationswarnungen, Verbindungsverlust/-aufbau, Sync-Fehler, Batterie/Speicher, Start/Stop, Konfiguration, Schreibfehler.
- CSV-Exportbutton Übersicht/Verlauf/Statistik: Messstelle/Logger, Beginn/Ende inkl. Uhrzeit, Presets, aktueller Chartbereich, Feldauswahl, berechnete Werte optional, Originalauflösung, automatische Dateinamen, Browserdownload, ohne verbundenen Logger.
- Messstellen anlegen/benennen/beschreiben, eigene Grenzen, Loggerzuordnung mit Historie; keine falsche Zuordnung beim Wechsel.
- Sicherheit/Stabilität: keine unnötigen Root-Rechte, localhost standardmäßig, abgesicherter optionaler LAN-Zugriff, kontrollierte Geräteschreibbefehle, Neustart/Abbruch-Recovery, BLE-/CSV-Diagnose, Fehleranzeige, Datensicherung, automatisierte Tests, reproduzierbare Skripte, technische Dokumentation.

## P1 – Wunsch
- Diagramme: Min/Max/Mittel-Linien, Tag/Nacht, Vergleichsperioden, synchronisierte Diagramme, eigene Farben, PNG, manuelle Ereignisse, Profile.
- Statistik: Median, Verteilungen, Tag/Nacht/Woche/Monat/Jahr, Messstellenvergleich, regenerierbare Caches.
- Klimakalender: farbige Tagesbewertung, Monats-/Jahresansicht, Tagesdiagramme und Statistik, Ereignisse, Notizen.
- Vermutete Lüftung: Beginn/Ende, Dauer, Temperatur-/absolute Feuchteänderung, mögliche Wirkung, Chartmarkierungen.
- Export: XLSX/PDF, Minuten-/Stunden-/Tagesaggregate, mehrere Messstellen, Anzahlvorschau, automatische Berichte. PDF mit Messstelle/Foto, Diagrammen/Statistik, Feuchtestunden, kritischen Phasen, Kondensation, Kalender, Lücken, Notizen, Annahmen.
- Gleichzeitiger Betrieb mehrerer BT06, Konfigurationsprofile, Vergleich/Restore früherer Einstellungen, Restaufzeichnungsdauer, erweiterte BLE-Protokollanalyse.
- Komfort: individuelle Startseite, Darstellungsoptionen, Fotos, Tagesnotizen, eigene Ereigniskategorien, lokale OS-Benachrichtigungen, Diagnoseexport.

## P2 – Später
- Windows-Portierung erst nach funktionierender Linux-Version konkret planen. Gemeinsame UI/API/CSV/JSON anstreben; derzeit keine Windows-Arbeiten oder frühe Machbarkeitsprüfung.
- Weitere BLE-Sensortypen, ESP32, DS18B20-Wandtemperatur, Außenklima, gemeinsame Auswertung.
- Innen-/Außenvergleich, fundiertere Lüftungsempfehlungen, Wärmebrückenanalyse, Feuchteprognosen und nachvollziehbare Schimmelmodelle.
- MQTT, Home Assistant, E-Mail und weitere Alarmschnittstellen.

## Versionen
| Version | Schwerpunkt | Priorität |
|---|---|---|
| V0.1 | Architektur, BLE-Protokoll, Diagnose | P0 |
| V0.2 | Live, Geräteinformationen, CSV | P0 |
| V0.3 | Historie, Sync, Datensicherheit | P0 |
| V0.4 | Vollständige BT06-Konfiguration | P0 |
| V0.5 | UI, interaktive Diagramme | P0 |
| V0.6 | Klimaberechnung, Schimmelrisiko | P0 |
| V0.7 | Grundstatistik, Ereignisse, CSV-Export | P0 |
| V0.8 | Messstellen, Einstellungen speichern/laden, Diagnose | P0 |
| V0.9 | Dauerbetrieb, Stabilität, portable Skripte | P0 |
| V1.0 | Linux-Grundversion abnehmen | P0 |
| V1.1 | Erweiterte Statistik, Klimakalender | P1 |
| V1.2 | XLSX, PDF, erweiterter Export | P1 |
| V1.3 | Lüftungserkennung, Komfort | P1 |
| V1.4 | Erweiterte Loggerverwaltung | P1 |
| V2.0 | Portable Windows-PowerShell-Version | P2 |
| V2.x | Weitere Sensoren und Schnittstellen | P2 |

## Freigaberegeln
Stabilität und Datensicherheit zuerst; P1 darf P0 nicht verzögern. Spätere Erweiterbarkeit im Fundament beachten, keine unnötigen Platzhalter. Jede Version testen und dokumentieren. Prioritätsänderungen abstimmen. V1.0 erst nach verifizierter Erfüllung der hardwareseitig realisierbaren P0-Anforderungen freigeben. Linux bleibt führend.
