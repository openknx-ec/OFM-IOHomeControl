# Kanal

Ein Kanal verbindet ein io-homecontrol-Gerät mit seinen KNX-Objekten. In Kanalauswahl aktivieren, dann unter Inbetriebnahme verbinden und Status / Erkennung lesen. Nach der Übernahme die Applikation programmieren.

Funktionen und Rückmeldung enthält die normalen Betriebswerte, den Fahrmodus und zusätzliche geräteabhängige Objekte direkt auf einer Seite. Szenen enthält die gespeicherten Aktionen. Expertenoptionen enthält manuelle Protokollvorgaben und die Erkennungsautomatik. Diagnose bündelt Status, Erkennungsverlauf, Sensorabfragen, Metadaten und Produktrohwerte. Deaktivierte Kanäle werden ausgeblendet; suspendierte bleiben sichtbar.


Die optionale A/M-Rückmeldung wertet nur die genaue Smoove-Service-3-Struktur eines explizit verknüpften Senders mit geprüftem Schlüssel und vorwärts laufender Sequenz aus. „A/M manuell“ (DPT 1.002) ist erst bei „A/M gültig“ maßgeblich; nach Neustart unbekannt. Ein Flip erzeugt keinen STOP und keine Fahraktion. Unbekannte Sender oder Rohwerte setzen keinen Status.

„Automatische Position“ ist ein eigener optionaler Eingang (DPT 5.001), mit der bisherigen KNX-Richtung und Priorität 7. Manuelle Eingänge bleiben unverändert. „Automatik gesperrt“ und die Gültigkeitsausgabe sind getrennt von Wetter- und lokaler KNX-Sperre. Nur korrelierte Prioritätsablehnung FE38/FE06 setzt die Automatiksperre. Ein authentifiziert abgeschlossener automatischer Befehl oder ein vertrauenswürdig verknüpfter A/M-Flip kann sie freigeben. Timeout, Challenge ohne Abschluss, manuelle Erfolge und normales Statuslesen geben sie nicht frei. Keine Prioritätserhöhung oder STOP-Probes. Die physische Ursache ist unbekannt; eine akzeptierte Antwort beweist keine Bewegung.
