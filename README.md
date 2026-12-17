# Studio PPTX Filler — kostenloser Prototyp

## Funktion
POST `/fill` nimmt eine PPTX/POTX-Vorlage und lesson_json als multipart/form-data entgegen, ersetzt Platzhalter in vorhandenen PowerPoint-Textfeldern und liefert eine editierbare PPTX zurück. Authentifizierung über Header `x-api-key`.

## Platzhalter
Beispielsweise `{{topic}}`, `{{grade_level}}`, `{{subject}}`, `{{lesson_title}}`, `{{learning_objectives}}`, `{{slide_1_title}}`, `{{slide_1_body}}`, `{{slide_1_notes}}`. Eigene Werte können im JSON unter `placeholders` angegeben werden.

## Einschränkung
Das ist eine generische Platzhalter-Füllung. Es erstellt keine beliebige neue Folienanzahl und kennt das individuelle Studio-Flat-Layout nicht automatisch. Die Mastervorlage muss passende Platzhalter enthalten bzw. ihre Textfelder müssen vorher gezielt zugeordnet werden. Für pixelgenaues Befüllen brauchen wir die echte PPTX-Datei zur Analyse.

## Kostenlos deployen auf Render
1. Dateien in ein GitHub-Repository hochladen.
2. Render Dashboard → New → Blueprint und Repository verbinden (render.yaml).
3. Render deployt als Free Web Service, erzeugt eine HTTPS-URL und `API_TOKEN`.
4. Token im Render-Service unter Environment ablesen und sicher aufbewahren.

Render Free schläft nach 15 Minuten ohne Traffic; erster Request nach dem Schlafen kann etwa eine Minute zum Aufwachen brauchen. Kostenlos eignet sich zum Testen/Hobbybetrieb, nicht für garantierten Dauerbetrieb.

## Make Modul 4
Method POST; URL `https://DEIN-SERVICE.onrender.com/fill`; Body type multipart/form-data:
- `template`: Dateiinhalt aus Modul 3
- `lesson_json`: Claude JSON als Text
- `output_filename`: z.B. `Bio_Klasse_7_Zellaufbau.pptx`
Header `x-api-key`: Render API_TOKEN
Die Antwort ist binär eine PPTX; danach in Google Drive hochladen.

## JSON-Beispiel
{"topic":"Zellaufbau","grade_level":"7","subject":"Biologie","lesson_title":"Die Zelle","slides":[{"title":"Einstieg","body":"Was haben Lebewesen gemeinsam?"},{"title":"Zellbestandteile","body":"Zellkern: Erbinformation\\nZellmembran: Abgrenzung"}]}
