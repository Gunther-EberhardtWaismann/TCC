# RELOWISA — Dokumentation (Deutsch)

🌐 **Sprachen:** [English](DOCUMENTATION.en.md) · [Português](DOCUMENTACAO.pt.md) · [Español](DOCUMENTACION.es.md) · [Deutsch](DOKUMENTATION.de.md)

## 1. Überblick

RELOWISA ist die Webplattform für **Kanban-Management** von Flowboard. Sie dimensioniert die Kanban-Loops, ordnet die Karten nach Lieferbedarf, verteilt die Materialien auf die Maschinen, plant die Fertigung, verfolgt die gefertigten Kisten, begleitet die OEE und die Produktionskennzahlen und zeigt sie auf den Fernsehern der Fertigung (TV-Anzeige und Karussells). Die Stückliste (BoM) wird aus den importierten ERP-Tabellen aufgebaut.

- **Technik:** Python mit Bottle, sieben Microservices hinter einem Gateway (Abschnitt 27) und managed relational database (Abschnitt 28).
- **Organisation:** Werk › Abteilung › Familie › Bereich › Maschine, alles auf der Oberfläche angelegt (Abschnitt 2).
- **Zugriff:** nur über die Sicherheitsgruppen von Example Identity Provider; die Plattform speichert keine personenbezogenen Daten (Abschnitte 3 und 24).
- **Sprachen:** Portugiesisch, Englisch, Spanisch und Deutsch. Code, Tabellen, Spalten und URLs sind auf Englisch.
- **Systemparameter:** fachliche Grenzen, Zeiten, Listen und Wörter werden auf dem Bildschirm eingestellt, ohne den Code zu ändern (Abschnitt 22).

Gruppen des Seitenmenüs:

| Gruppe | Seiten |
|---|---|
| Stammdaten | Abteilungen, Materialien, Maschinen, Maschinengrößen, NPK und Losgröße, Vorrichtungen, Loops, Parameter |
| Fertigung | OEE-Blätter, Stückzahlziele, Bereiche, OEE-Einstellungen |
| Kennzahlen | Produktion, Rüsten, Monatlich, Bedarfe, Bestätigungen |
| Planung | Berechnungen, Sequenzierung, Maschinenverteilung, Zeitleiste, Fertigungsplan, Stückliste, Arbeitsplätze |
| ERP-Daten | Lagerbestand, Bedarfe, Bedarfskalender, ERP-Kanbans |
| Werkzeuge | Importe, SQL-Abfrage, Audit und Aufbewahrung, Datenbank, Über |
| Administration | Nur für Superadministratoren (Abschnitt 22) |

## 2. Organisation: Werk, Abteilung, Familie, Bereich und Maschine

Jede Ebene ist ein Datensatz, der auf der Oberfläche gepflegt wird; im Code ist nichts festgelegt. Ein neues Werk, eine neue Abteilung oder eine neue Familie braucht nur einen Datensatz.

| Ebene | Wo sie angelegt wird |
|---|---|
| Werk | *Administration › Werke* (Code, Name, aktiv, Zeitzone und Standardwerk) |
| Abteilung | *Administration › Abteilungen und Familien*; gehört zu einem Werk |
| Familie | *Administration › Abteilungen und Familien* oder die Seite **Abteilungen**; gehört zu einer Abteilung |
| MRP-Controller | *Administration › Abteilungen und Familien*; gehört zu einer Abteilung |
| Bereich | **Bereiche**; erhält eine Abteilung oder erbt die der Familie |
| Maschine | **Maschinen**; erhält eine Abteilung oder erbt die des Bereichs oder des Loops |

**Abteilung jedes Datensatzes:**

- Material: die der Familie; ohne Familie die des MRP-Controllers; ohne beides die Standardabteilung.
- Loop: die der Familie; sonst die der MRP-Controller des Loops.
- Maschine: die im Datensatz gewählte Abteilung; leer die des Bereichs; sonst die des Loops.
- Bereich: die im Datensatz gewählte Abteilung; sonst die der Familie.
- ERP_MD04-Zeile: die des MRP-Controllers. ERP_LQUA-Zeile: die des angelegten Materials; sonst die des MRP-Controllers des Materials in der ERP_MD04.
- MRP-Controller ohne Abteilung und Datensätze ohne Zuordnung gehören zur Standardabteilung, die der Administrator wählt.

**Abteilungen und Familien** (`/admin/departments`):

- Abteilungen: anlegen, umbenennen, einem anderen Werk zuordnen, deaktivieren, als Standard markieren und löschen. Der Code hat 1 bis 20 Buchstaben, Ziffern, `-` oder `_`. Gelöscht werden kann nur eine Abteilung ohne Familien, in keiner Gruppe und nicht die Standardabteilung.
- Familien: über den Namen anlegen (der Code ergibt sich aus dem Namen; doppelte Namen werden abgelehnt), einer anderen Abteilung zuordnen, sortieren, deaktivieren und löschen. Gelöscht werden kann nur eine Familie, die kein Material, kein Loop, kein Bereich und keine Gruppe nutzt; sonst deaktivieren.
- MRP-Controller: einer Abteilung zuordnen (mehrere auf einmal, getrennt durch Leerzeichen, Komma oder Semikolon), verschieben und freigeben. Die Seite listet die Controller, die in der ERP_MD04 und in den Materialien ohne Abteilung vorkommen.

**Seite Abteilungen** (`/departments`, unter Stammdaten): Baum Werk › Abteilung › Familie mit den Loops, Bereichen, Maschinen und MRP-Controllern jeder Abteilung und den Zahlen der Familien, Bereiche, Maschinen und Materialien. Jeder sieht nur die Abteilungen seiner Gruppen. Der Abteilungsleiter legt dort die Familien der Abteilung an, benennt sie um und deaktiviert sie; das Löschen einer Familie bleibt den Administratoren.

**Was jede Abteilung sieht und pflegt:** Wer in einer Gruppe einer Abteilung ist, sieht auf allen Seiten, Kennzahlen und Filterlisten nur, was zu dieser Abteilung gehört. Nur die Mitglieder der Abteilung ändern ihre Materialien, Zykluszeiten, Maschinen, Loops, Ziele, Notizen und Markierungen im Fertigungsplan. Eine Seite einer anderen Abteilung über die Adresse zu öffnen (Materialdetail, Maschinen und Materialien eines Loops, Rüsten je Größe, Produktionskalender, OEE-Blatt, Kistenetikett), wird abgelehnt. Administratoren und Gruppen mit *Alle Abteilungen* sehen alles. Stückliste und Arbeitsplätze sind gemeinsame ERP-Stammdaten, nur lesbar für alle mit Zugriff auf die Seite.

**Werk in der oberen Leiste:** Wer mehr als ein Werk sieht, hat neben der Sprache eine Auswahl. Die Listen zeigen das gewählte Werk, und neue Datensätze werden darin angelegt (oder im einzigen Werk des Kontos oder im Standardwerk).

## 3. Zugriff und Gruppen des directory service

Die Plattform hat keine eigene Anmeldeseite. Die integrierte Authentifizierung von cloud provider (App Service oder Container Apps) meldet mit dem Microsoft-Konto an, und die Plattform liest nur die **Sicherheitsgruppen** aus dem Token von Example Identity Provider. Über die Person wird nichts gespeichert.

**Interne Gruppen** (erkannt über die Object IDs der Einstellung `RELOWISA_GROUP_IDS`):

| Gruppe | Was sie ändern darf |
|---|---|
| `DEMO_PLATFORM_ADMIN` | Alles: Importe, Datenbank, SQL-Abfrage, Einstellungen, Berechnungsregeln, alle Abteilungen und Familien |
| `DEMO_FAMILY_ALPHA`, `_DISCS`, `_HOUSING`, `_PLATES`, `_SHAFTS` | Alles der eigenen Familie: Materialien, Zykluszeiten, Maschinen, Loops, Parameter, Kalender, Berechnungen, Rutschen, Ziele, OEE-Blätter und die Importe der Familie. Die anderen Familien sind nur lesbar |
| `DEMO_OPERATORS` | OEE-Blätter ausfüllen; der Rest ist nur lesbar |

- Wer in keiner Gruppe ist, sieht die Seite „Kein Zugriff“.
- Wer in mehreren Gruppen ist, erhält deren Summe.
- Was nicht geändert werden darf, erscheint ausgegraut, und der Server lehnt es ohnehin ab. Eine Änderung, die keine Regel nennt, ist dem Administrator vorbehalten.
- Nach einem Gruppenwechsel in Entra ID unter `/.auth/logout` abmelden und neu anmelden.

**Auf der Plattform angelegte Gruppen** (*Administration › Gruppen*): Das Token enthält die **Object ID** jeder AD-Gruppe, daher wird eine neue Gruppe nur mit eingetragener Object ID erkannt.

1. Die Sicherheitsgruppe in Example Identity Provider anlegen, die Mitglieder hinzufügen und sie unter *Enterprise applications › (RELOWISA-App) › Users and groups* eintragen.
2. Die Object ID unter *Example Identity Provider › Groups › (Gruppe) › Overview* kopieren.
3. Unter *Administration › Gruppen* die Gruppe anlegen und den Code in **Object ID der Gruppe im directory service** einfügen.

Die Karte **AD-Gruppen ohne Verknüpfung** listet die Codes von AD-Gruppen, die bei der Anmeldung ankamen und zu keiner Gruppe gehören, nur mit Code und letztem Tag. **Mit der Gruppe verknüpfen** verbindet den Code mit einem Klick mit einer Gruppe, und der Zugriff gilt innerhalb von 15 Sekunden.

**Rechte einer Gruppe:** Superadministrator; Abteilungen (eine oder mehrere oder *Alle Abteilungen*); verwaltete Familien; *Verwaltet alle Familien ihrer Abteilungen* (Abteilungsleiter); OEE-Blätter ausfüllen; Werke; Zugriff auf Seiten; Filter je Feld; Importberechtigungen. Eine Gruppe ohne Abteilung erscheint als *Ohne Abteilung*, und ihre Mitglieder sehen keine Abteilungsdaten.

**Einrichtung in cloud provider** (einmalig): *Authentication* › Anbieter Microsoft mit **Require authentication**; in der App-Registrierung *Token configuration* › **Add groups claim** › *Groups assigned to the application*; unter *Enterprise applications › Users and groups* die Gruppen hinzufügen; in der App die Einstellung `RELOWISA_GROUP_IDS` mit Paaren `NAME=object id`, getrennt durch `;`. Der Pfad `/health` bleibt außerhalb der Authentifizierung. Schritt für Schritt in `docs/tecnica/DEPLOY.md`.

**Authentifizierungsmodi** (`RELOWISA_AUTH`): `azure` (Standard in cloud provider: verlangt die integrierte Authentifizierung und den Anmelde-Header), `dev` (Gruppen aus `RELOWISA_DEV_GROUPS`, für Tests) und `off` (ohne Anmeldung, alle sind Administratoren; Standard außerhalb von cloud provider, nur für die Entwicklung).

## 4. Oberfläche

- **Neutrales Design:** einfarbiger Akzentstreifen oben, dunkles Seitenmenü (auf- und zuklappbare Gruppen, Nur-Symbole-Modus), weiße obere Leiste mit Titel, Sprachauswahl, Design-Schaltflächen, den Rollen aus den Gruppen und dem Example Organization-Flowboard-Logo (`shared/relowisa_shared/web/static/img/notify-192.png`). Eckige Karten und Schaltflächen, Meldungen in einer dunklen Leiste unten.
- **Designs:** hell, dunkel und hoher Kontrast. Die Wahl bleibt im Browser; beim ersten Besuch folgt sie dem Betriebssystem.
- **Schrift:** „Noto Sans“, wenn installiert; sonst Noto Sans (SIL Open Font License, in `static/fonts`). Nichts wird aus dem Internet geladen.
- **Fußzeile:** Text und rechtliche Links kommen aus *Administration › Einstellungen* oder aus `FOOTER_TEXT` und `FOOTER_LINKS` in `shared/relowisa_shared/platform.py`.
- **Sprache:** Português (Brasil), Español (España), English (United Kingdom) und Deutsch (Deutschland), im Cookie `relowisa-lang`; ohne Cookie gilt die Browsersprache. ERP-Werte und eigene Daten (Beschreibungen) werden nicht übersetzt.
- **Datum und Uhrzeit:** Jedes Werk hat seine Zeitzone (Standard America/Sao_Paulo), und alles wird in der Ortszeit des Werks der Anfrage erfasst. Das Datumsformat gilt für das ganze System (Standard TT.MM.JJJJ) und wird unter *Administration › Einstellungen › Datum und Uhrzeit* gewählt. Datumsfelder nutzen den eigenen Kalender der Plattform (Pfeile, Bild auf und Bild ab, Pos1, Ende, Enter, Esc, Alt+↓; akzeptiert 19.11.2026, 19/11/26 oder 01122026). Adressen und Formulare nutzen JJJJ-MM-TT.
- **Filter:** Listen im Stil des Excel-Spaltenfilters, mit Suche, *Alle auswählen*, *Leeren* und **OK**. In den Kennzahlen aktualisieren die Filter nur den Inhalt, ohne die Seite neu zu laden, und die Adresse folgt der Auswahl.
- **Diagramme:** Tooltips mit den Werten beim Überfahren; ein Klick auf ein Element filtert die Seite (Strg/Umschalt fügt Elemente hinzu). Tabellen mit Kopfzeilen, sortierbar per Klick, Enter oder Leertaste.
- **Dialoge und Listen:** Bestätigungen und Hinweise nutzen das Fenster der Seite, mit Schaltflächen, die die Aktion nennen; bei Aktionen ohne Rückweg ist die Schaltfläche rot und der Fokus beginnt auf Abbrechen. Jede Auswahlliste und jedes Feld mit Vorschlägen nutzt das Menü der Seite.
- **Registerkarten und Zurück:** Strg+Klick, mittlere Maustaste oder *In neuer Registerkarte öffnen* öffnet eine Registerkarte der Plattform (`/tabs`; **+** oder Strg+T öffnet, × oder Strg+W schließt). Jede Seite außer Start hat die Schaltfläche **Zurück**.
- **Statische Dateien:** Die Adresse jedes Skripts und Stils trägt einen Inhaltsstempel (`?v=…`), sodass der Browser nie Dateien verschiedener Veröffentlichungen mischt.

## 5. Typischer Arbeitsablauf

1. Werke, Abteilungen, Familien und MRP-Controller anlegen (Abschnitt 2) und die AD-Gruppen verknüpfen (Abschnitt 3).
2. Unter **Importe** die ERP-Stücklistentabellen, MAKT, T001L, PVBE, PKHD, ERP_MD04 und ERP_LQUA laden (Abschnitt 6). BoM, Nenngrößen und Bedarf werden selbst neu berechnet.
3. **Maschinen**, **Loops**, **Bereiche**, **Maschinengrößen**, **Vorrichtungen** und die **NPK- und Losgrößenregeln** anlegen; die Zykluszeiten importieren.
4. Die Kapazitäts**parameter** und den **Produktionskalender** jeder Maschine festlegen.
5. Die **Maschinenverteilung** prüfen, die **Berechnungen** ausführen und die Karten in der **Sequenzierung** anordnen.
6. In der Fertigung **Fertigungsplan**, **virtuelle Kisten**, **Kistenempfang** und **OEE-Blätter** nutzen.
7. Die **Kennzahlen** verfolgen.

## 6. Importe

**Importe** (`/imports`) ist die einzige Seite zum Hochladen von Dateien: eine Karte je Datei, eine Datei je Ladevorgang. Jede Karte zeigt, was der Ladevorgang tut, den letzten erfolgreichen Ladevorgang (Datum, Datei, Zeilen), den letzten Fehler und die Schaltfläche zum Hochladen, und hat **Vorlage herunterladen** (eine .xlsx mit den Kopfzeilen, einer Beispielzeile und dem Blatt *Instructions*). Der Verlauf listet alle Ladevorgänge. Jedes Konto sieht nur die Karten, die es laden darf.

| Karte | Inhalt |
|---|---|
| Bedarfe (ERP_MD04) | ERP_MD04-Export. Pflicht: Material, Dispositionselement, Zugang/Bedarf, Umterm./Eckendtermin und MRP controller; Kopfzeilen auf Portugiesisch oder Englisch; andere Spalten werden ignoriert. Die Summenzeile ohne Material entfällt, Mengen verlieren ihr Vorzeichen, ISO-Daten werden mit dem Jahr zuerst gelesen und Textdaten mit dem Tag zuerst |
| Lagerbestand (ERP_LQUA) | `LGNUM, LQNUM, MATNR, WERKS, LGORT, CHARG, BESTQ, GESME, VERME, MEINS, LGTYP, LGPLA` (oder die englischen Namen) |
| ERP-Tabellen | Eine Karte je Tabelle: `ERP_MAPL, ERP_PLKO, ERP_PLAS, ERP_PLMZ, ERP_STPO` (Pflicht), `ERP_PLPO, ERP_CRHD` (Vorgänge und Arbeitsplätze), `ERP_MAST`, `MAKT` (Beschreibungen), `T001L` (Lagerorte), `PVBE` (Versorgungsbereiche). Jeder Ladevorgang ersetzt den vorigen der Tabelle; MAKT wird zusammengeführt |
| PKHD und PKPS | Regelkreise und Kanban-Karten aus ERP (Abschnitte 8 und 16) |
| Materialattribute | Öffnet vor dem Speichern ein Prüffenster |
| Zykluszeiten | Spalten `Material` und `TC` (Minuten je Stück, Dezimalkomma erlaubt) und optional `MAE`: Mit MAE setzt die Zeile die Zykluszeit des Materials auf dieser Maschine, und ein Material mit Zykluszeiten je MAE läuft nur auf diesen Maschinen |
| OEE-Historie | Eine SQLite-Datei (.db) je Monat (Abschnitt 17) |
| Tagesziele je Prozess | Blatt *Metas MAP - Power BI* oder *METAS* (Abschnitt 18) |
| ERP-Bestätigungen (ERP_MSEG) | Rohauszug der ERP_MSEG (Abschnitt 21) |

- Große Dateien werden im Hintergrund gelesen (`python-calamine`); der Fortschritt steht in der Tabelle `import_jobs`, sodass jeder Thread den Status beantwortet.
- Die Stückliste wird selbst neu aufgebaut, sobald ein Ladevorgang die fünf Pflichttabellen vervollständigt.
- Die ERP-Benutzerfelder (`AENAM*`, `ERNAM`, `ANNAM`, `USNAM`, `UNAME`, `VERAN`) werden vor dem Speichern verworfen.

**Was jede Gruppe ersetzt:**

| Wer importiert | Was ersetzt wird |
|---|---|
| Administrator oder Gruppe mit *Alle Abteilungen* | Die ganze Tabelle |
| Abteilungsgruppe ohne markierte Familien oder Abteilungsleiter | Die Zeilen ihrer Abteilung: ERP_MD04 über die MRP-Controller der Abteilung, ERP_LQUA über die Materialien, der Rest über Material oder Maschine. Zeilen anderer Abteilungen in der Datei werden ignoriert und im Protokoll gezählt. Die Datei muss alle Controller der Abteilung enthalten |
| Familiengruppe | Nur die Zeilen der Materialien ihrer Familien und deren Komponenten in der Stückliste |
| Gruppe ohne Abteilung | Nichts |

Beim Import von Materialattributen und Zykluszeiten werden Zeilen mit Materialien einer anderen Abteilung mit Begründung abgelehnt. *Administration › Importberechtigungen* legt fest, welche Gruppen jede Karte laden (Abschnitt 22).

## 7. Stückliste (BoM)

Die BoM wird nur aus den importierten ERP-Tabellen aufgebaut; die Plattform ruft keine ERP-Schnittstelle auf.

- **Weg:** Material → `ERP_MAPL` → Arbeitsplan (Typ **N**) → `ERP_PLAS` → `ERP_PLMZ` (Vorgang → Position) → `ERP_STPO` (Komponente, Menge und Einheit; nur Positionstyp **L**). Der Arbeitsplatz kommt aus `ERP_PLPO` → `ERP_CRHD`. Prüfpläne (Typ Q) werden ignoriert.
- **Materialien ohne Arbeitsplan:** Mit **ERP_MAST** (`MATNR, WERKS, STLAN, STLNR, STLAL`) und vollständiger ERP_STPO werden die Materialien ohne Arbeitsplan („R“-Scheibe, behandelte und vorbearbeitete Teile) mit den Komponenten der ERP_MAST-Liste verbunden (Verwendung 1 zuerst, dann 3, dann die kleinste Alternative), ohne Vorgang. Materialien mit Arbeitsplan behalten die Verbindungen des Arbeitsplans.
- **ERP_MD04-Verbindungen:** Ein Sekundärbedarf (NecDep) oder eine Reservierung (ResOrd) mit „TEIL /Auftrag“ verbindet das Teil mit der Komponente. Diese Verbindungen erscheinen mit der Marke **ERP_MD04** und ohne Menge in der Stückliste, auf der Materialseite, bei den ERP-Kanbans und im Bestandsfluss.
- **Gültigkeit:** Es gelten nur am gewählten Datum (Standard: heute) gültige Versionen ohne Löschvormerkung; **Neu aufbauen** mit einem anderen Datum zeigt die BoM dieses Zeitpunkts.
- **Seite** (`/bom`): öffnet leer; ein oder mehrere Materialien suchen (Code oder Wörter der Beschreibung) oder die Scheibenserie wählen. *Absteigend* listet Elternteil → Komponenten; *Aufsteigend* listet, wo das Material verwendet wird. 10 Bäume oder 50 Beziehungen je Seite.
- **Beschreibungen:** angelegtes Material > MAKT (portugiesischer Text; eine andere Sprache nur ohne jeden Text) > Bedarfe > Arbeitsplantext. `/materials/missing-descriptions` listet, was fehlt, und exportiert nach Excel.
- **Materialseite** (`/material/<Code>`): angelegte Daten, Bestand (frei und gesperrt), Bedarf, Arbeitspläne, Vorgänge, Komponenten und Verwendung. **Arbeitsplätze** (`/work-centers`): Arbeitsplätze der ERP_CRHD und die Vorgänge, die sie nutzen.

## 8. Nenngröße, Scheibenserie und Versorgungsbereich

**Nenngröße.** Gültige Größen: 18, 28, 45, 60, 71, 72, 85 und 100.

1. Erste Zahl nach `A10V`, `A10F` oder `A10C` (`A10V63 LH` → 60, `A10V O 45 DFR` → 45).
2. Sonst die Zahl vor dem `/` (`A10V O 60/52R` → 60).
3. In A10-Beschreibungen ohne Ergebnis jede gültige Zahl des Textes.
4. Beschreibungen mit `VNO` oder `CNO` nutzen die Tabelle 100→85, 63→45, 60→45, 85→60, 45→28, 72→45, 71→45, 28→18, 41→28; ohne sie gilt 63 als 60.
5. Nur Materialien mit Arbeitsplan werden eingestuft; ein Material ohne Größe in der Beschreibung erbt die des nächsten Materials darüber in der BoM (auch über die ERP_MD04-Verbindungen).

**Scheibenserie (Scheibe 5X und Scheibe 3X).** Es entscheidet die erste Zahl nach dem „/“ der Beschreibung (`A10V 71/32R` → 3X, `A10VNO 45/52L` → 5X). Die Serie geht in der BoM nach unten zum behandelten, vorbearbeiteten Teil und zum Rohmaterial (nicht zu Stiften, Schrauben und Scheiben) und nach oben zum Teil ohne Serie, das aus der Scheibe gefertigt wird. Ein Rohmaterial beider Serien zeigt `3X/5X`. Das Abzeichen erscheint auf allen Seiten, die Scheiben zeigen; ein durchgezogener Rand bedeutet eine in der Beschreibung stehende Serie, ein gestrichelter eine aus der BoM stammende. Nichts wird gespeichert: Die Serie wird berechnet und bleibt im Speicher, bis sich die Datenbank ändert.

**Versorgungsbereich (Produktionsversorgungsbereich).** Jedes Material mit Arbeitsplan zeigt den Versorgungsbereich (Feld `PRVBE`) als Abzeichen neben der Nenngröße. **PKHD** verbindet jedes Material mit seinem Bereich (`material_supply_area`), **PVBE** liefert Bereichsname, Lagerort und MRP-Planer, und **T001L** den Namen des Lagerorts. Bereiche mit Kanban-Regelkreis kommen zuerst; zwei Abzeichen werden ausgeschrieben, der Rest wird zu `+n`.

## 9. Stammdaten

- **Materialien** (`/materials`): Beschreibung, MRP-Controller, Familie, Zykluszeit (Min./Stück), Stück je Karte, Losgröße, Monatsbedarf. Filter nach Nenngröße, Versorgungsbereich, Serie, Maschine, Loop und MRP-Controller. Export nach Excel. Beim Bearbeiten des Materials hält der Abschnitt **Zykluszeit je MAE** eine Zeit für jede MAE, auf der das Teil läuft: Ist er ausgefüllt, läuft das Teil nur auf diesen MAEs, jede mit ihrer eigenen Zeit, und OEE-Blatt, Kennzahlen, Schichtsimulator, Maschinenverteilung und Kanban-Berechnung nutzen die Zeit der MAE; ohne ihn gilt die Zykluszeit des Materials auf jeder MAE. Zeilen von MAEs einer anderen Abteilung sind nur lesbar.
- **Maschinen** (`/machines`): Loop, Bereich, Abteilung, Basis-OEE (OEE-Ziel der Maschine) und Status.
- **Maschinengrößen** (`/machine-sizes`): die Nenngrößen, die jede Maschine fertigt, die Tags 3X/5X der Scheibenmaschinen (ohne Tag alle) und unter `/machine-sizes/<Maschine>/setup` die Rüstminuten jedes Größenwechsels. Speichern verteilt die Materialien des Monats sofort neu auf die Maschinen.
- **NPK und Losgröße** (`/npk-rules`): Regeln je Familie, optionaler Nenngröße und optionaler Unterkategorie (3X/5X). Es gilt die spezifischste Regel: Größe + Unterkategorie, Größe, Unterkategorie, Familie. Die Regeln werden beim Speichern und vor jeder Verteilung, Berechnung und Sequenzierung in die Materialien geschrieben. Ein als **Eigene NPK und Losgröße** markiertes Material wird nie geändert. Die Losgröße darf nicht kleiner als die NPK sein.
- **Vorrichtungen** (`/devices`): Familie, Nenngröße, Anzahl und optionale Maschinen. Eine Größe läuft auf höchstens so vielen Maschinen, wie sie freie Vorrichtungen hat; Anzahl 0 sperrt die Größe; eine Größe ohne Vorrichtungen ist nicht begrenzt.
- **Loops** (`/loops`): Nummer, Beschreibung, Familie und MRP-Controller (mehrere, durch Komma getrennt).
- **Parameter** (`/parameters`): je Maschine, Loop und Monat: POT, RT1 bis RT6, Rüsten und Bedarfsschwankung. **OEE (%)** und **maximaler Abzug** werden aus den OEE-Daten der letzten 3 Monate ermittelt (Abschnitt 17): OEE = Gutteile der Intervalle mit Ziel ÷ Summe der Ziele; maximaler Abzug je Schicht und gesamt = die höchste Gutteilzahl in einer Schicht und an einem Tag. Eine Maschine ohne OEE-Daten nutzt die Basis-OEE.
- **Produktionskalender** (`/pot-calendar/<Maschine>/<Loop>/<Monat>`): produktive Tage und Minuten der Maschine.

## 10. Bedarf und Bestand

- **Monatsbedarf:** Die Synchronisierung summiert die Dispositionselemente **ResOrd, NecDep, SolCnt, OrdCli, SolOpl, PrgRem** der ERP_MD04 je Monat des gewählten Jahres in `materials.demand_01..12` und legt das Material an, wenn es noch nicht existiert. Sie läuft nach jedem ERP_MD04-Import oder mit *Bedarf aus Requirements aktualisieren*. Monate ohne Bedarf bleiben leer.
- **Fertigmaterial:** Nur Fertigmaterial geht in Berechnung, Verteilung, Karten, Fertigungsplan und Zeitleiste ein. Die Regel steht unter *Administration › Fertigmaterial* (Abschnitt 22); die Standardregel nimmt die Nummern, die mit **90 oder 91** beginnen (vorangestellte Buchstaben werden ignoriert), und lässt Teile aus, deren Beschreibung Material in Bearbeitung kennzeichnet (UNFINISHED, TRATADO, TREATED, PRÉ-USINADO, PRE MACH&…).
- **Freier Bestand:** Es zählt nur das Quant mit leerer *Bestandsart* (BESTQ); Q, S und R sind gesperrt und bleiben aus allen Berechnungen draußen.
- **Bestand (Saldo):** freier Bestand des Materials plus der freie Bestand der **behandelten und vorbearbeiteten Materialien darunter in der BoM** (bis zu 2 Ebenen tiefer, nur Komponenten mit der Beschreibung behandelt oder vorbearbeitet). Die Stücklistenmenge rechnet die Stückzahlen um, und eine Komponente, die mehreren Fertigmaterialien derselben Berechnung dient, wird zu gleichen Teilen aufgeteilt.
- **Nettobedarf:** Bedarf des bewerteten Monats + Rückstand (offene Bedarfe mit früherem Datum, bis zum ersten Tag des bewerteten Monats) − Bestand. Der Bestand deckt die Bedarfe in Datumsreihenfolge: Rückstand, Zeilen bis zum Monat, dann der Monat. Gefertigt wird nur, was der Bestand nicht deckt.

## 11. Kanban-Berechnung

Die Seite **Berechnungen** (`/calculations`) rechnet je Loop oder je Maschine nach der *Implementation Guideline Consumption Control*. Glossar: **NPK** Stück je Karte · **TC** Zykluszeit · **POT** geplante Betriebszeit · **TT** Taktzeit = POT ÷ Bedarf des Zeitraums · **RT** Wiederbeschaffungszeit · **WA** größte Entnahme innerhalb eines RTloop.

- **Einstufung:** Pareto der geplanten Zeit (Bedarf × TC): Die Materialien, die zusammen 80 % belegen (70 bis 90 %, unter *Runner-Regel*), sind Runner, die übrigen Exoten, und ohne Bedarf heißt es *Ohne Bedarf*. Auch die Regel des Mindestanteils (≥ 3 % des Bedarfs) ist wählbar. Ein Runner hat immer eine volle NPK-Karte; ein Material mit Nettobedarf unter der NPK wird zum Exoten.
- **RTloop** = RT1 + … + RT6, mit RT5 = Durchlauf des ersten Teils + (NPK − 1) × TC.
- **RE** = RTloop ÷ (TT × NPK) · **LO** = LS ÷ NPK − 1 (nie negativ).
- **WA** = größte geplante Entnahme innerhalb eines RTloop (datierter Bedarf, nur produktive Tage), nie unter maximalem Gesamtabzug × produktive Tage eines RTloop × Anteil des Materials, begrenzt auf den Monatsbedarf. **WI** = WA ÷ NPK − RE − LO, nie negativ.
- **SA1** = RTloop-Delta ÷ (TT × NPK), mit RTloop-Delta = größter in einem RTloop aufgelaufener OEE-Verlust in der Historie (letzte 60 Tage, mindestens 10, ohne Rüsten); ohne Historie (1 − OEE) × RTloop. **SA2** = Abweichung × WA ÷ NPK, mit der Abweichung aus dem Parameter *Bedarfsschwankung* oder der Abweichung von Monat zu Monat (begrenzt auf 30 %).
- **K** = RE + LO + WI + SA, aufgerundet, mindestens 1. **MAX** = K Karten; **MIN** = SA-Karten (mindestens 1).
- **Kapazität:** Auslastung = (Bedarf × TC + Rüstvorgänge) ÷ (POT × OEE). Die Berechnung plant nie mehr als 100 %: Die Bedarfe werden anteilig gekürzt, und die Seite zeigt den tatsächlichen Bedarf.
- **Exot (MTO):** eine Karte je NPK Bedarf, ohne Minimum und Maximum; wäre die Karte zu 70 % oder weniger gefüllt, schrumpfen Karte und Los auf den Bedarf.
- **Auf der Seite:** Spalten *Monat*, *Rückstand*, *Bestand*, *WIP* und *Nettobedarf*; unter jedem Material die absteigende BoM mit dem freien Bestand jeder Komponente (grün, was in den Bestand einging). Ein auf Maschinen aufgeteiltes Material zeigt den Anteil. Der Tooltip der Spalte WA sagt, ob der Wert aus dem Plan oder aus dem maximalen Abzug stammt.

## 12. Maschinenverteilung

**Maschinenverteilung** (`/allocation`) verteilt die Materialien auf die Maschinen, ohne manuelle Zuordnung.

- **Gruppe:** eine Familie und ein MRP-Controller; die Maschinen sind die aktiven der Loops dieser Familie mit diesem Controller.
- **Kapazität:** POT des Monats × OEE ohne Rüsten. **Last:** Nettobedarf × Zykluszeit (ohne TC der Gruppendurchschnitt). Ein Material mit Zykluszeiten je MAE geht nur auf diese Maschinen, und die Last auf jeder nutzt deren Zeit.
- **Platzierung:** zuerst die Materialien, die auf weniger Maschinen passen, und die mit der höchsten Last, auf der Maschine, die Nenngröße und Unterkategorie annimmt, eine freie Vorrichtung hat und mit der geringsten Auslastung endet, wobei ein Rüstvorgang zählt, wenn die Größe neu ist.
- **Aufteilung:** Hat keine Maschine Platz für das ganze Material, erhalten die Maschinen mit der meisten freien Kapazität ganze Karten (Vielfache der NPK); jeder Teil zählt seinen Rüstvorgang und erscheint mit dem Etikett **Aufgeteilt**.
- **Nie über 100 %:** Was nicht passt, erscheint als „nicht geplant“; jedes Material mit Bedarf erhält mindestens eine Karte.
- **Durch den Bestand gedeckt:** Deckt der Bestand den ganzen Bedarf, behält das Material eine Maschine, ohne Last, Rüsten und Vorrichtung.
- **Ohne Maschine:** Ein Material, das keine Maschine annimmt, erscheint mit Begründung.
- Die Verteilung wird selbst neu berechnet, wenn sich Materialien, Bedarf, Bestand, Stücklisten, Größen, Parameter, der Kalender oder die Regel für Fertigmaterial ändern.

## 13. Sequenzierung

**Sequenzierung** (`/sequencing`) zeigt die Karten jeder Familie auf einer Produktionssteuerungstafel. Vor der Wahl einer Familie wird nichts berechnet.

- **Bedarfstermin:** Der Bestand deckt die ersten Teile des kumulierten Bedarfs; Karte *j* wird am ersten Datum benötigt, an dem der kumulierte Bedarf `Bestand + j × NPK` übersteigt. Karten ohne Bedarf im Horizont kommen ans Ende.
- **Briefkasten:** Jede Familie hat oben einen Kanban-Briefkasten; jede Karte beginnt dort und wird auf die Rutsche einer Maschine der Familie gezogen, die Größe und Unterkategorie annimmt und eine freie Vorrichtung hat. *Alle Karten in den Briefkasten zurücklegen* leert die Tafel des Monats.
- **Rutschen:** Jede Maschine hat eine Rutsche mit 12 Fächern (rot = MAX, gelb = MIN); jedes Fach fasst bis zu 5 Karten. Wo sich die Nenngröße ändert, zeigt eine orange Marke das Rüsten in Minuten.
- **Karte:** Miniatur der VDA-4902-Karte (Runner gelb, Exot rosa) mit den Feldern des Blatts *Kanban-Karte*. Das Feld **(4) Kunde** ist der Supermarktcode nach Familie und Stufe. Ein Klick auf die Karte öffnet die Schublade mit Barcode, Bedarf, Bestand, der Aufschlüsselung RE/LO/WI/SA und dem **BoM down** (bis zu 4 Ebenen).
- **Navigation:** Zusammenfassung der Auswahl, Statusfilter, Suche (Kürzel `/`), *Nächste am Ausgang*, Pfeiltasten und Esc. Animationen beachten die Systemeinstellung für reduzierte Bewegung.

## 14. Zeitleiste und Fertigungsplan

**Zeitleiste** (`/timeline`): Bedarf je Material und Tag, mit den Rückstandsspalten. Ein Klick auf ein Datum zeigt nur die Materialien mit Bedarf an diesem Tag; ein Klick auf eine Zelle öffnet das Tagesdetail mit den Notizen.

**Fertigungsplan** (`/schedule`): je MRP-Controller die Bedarfe in Bedarfsreihenfolge (Rückstände zuerst), als *Montage* (ResOrd, NecDep, SolCnt, OrdCli, SolOpl) oder *Export* (PrgRem). Der Bestand deckt die ersten Teile; der Rest ist *Zu fertigen*.

- **Gefertigt:** Jede Zeile hat das Feld der gefertigten Menge, gespeichert beim Verlassen des Feldes oder mit Enter. Die Spalte **Fehlt** zeigt *Zu fertigen* − gefertigt; bei 0 wird die Zeile durchgestrichen und fällt aus den Summen. Ein leeres Feld oder 0 löscht die Markierung. Die Markierung bleibt für die Zeile (Controller, Material, Datum und Typ) gespeichert und verschwindet erst, wenn es die Zeile nicht mehr gibt.
- **Überschuss:** Eine Menge über *Zu fertigen* deckt die nächsten Zeilen desselben Materials (nach Datum; am selben Tag Montage vor Export), mit den Markierungen „Durch den Überschuss von … gedeckt“ und „Überschuss: …“.
- **Notizen:** Jede Zeile hat Notizen mit bis zu 2000 Zeichen und optionalem Grund (Rohmaterialmangel, Maschinenstillstand, Werkzeug oder Vorrichtung, Qualität, Personal, Priorität geändert, Sonstiges). Die Notiz hängt an Material und Datum und erscheint auch in der Zeitleiste. Wer den Fertigungsplan ändern darf, ändert oder löscht die Notizen.
- **Spalte Typ:** erscheint nur für die Controller, die unter *Administration › Spalte Typ je MRP* markiert sind.

## 15. Virtuelle Kisten und Kistenempfang

- **Virtuelle Kisten** (`/schedule/boxes`): je Material die Zeilen mit Teilen, die in Kisten kommen (in der Zeile gefertigt, durch den Überschuss gedeckt und über den gesamten Bedarf hinaus gefertigt), abzüglich dessen, was schon in Kisten ist. Zeilen markieren, **Stück je Kiste** angeben und die Vorschau prüfen („3 Kisten (2 × 25 + 1 × 10)“). *Verschiedene Materialien in dieselbe Kiste legen* legt die Teile mehrerer Materialien in dieselbe Kiste. Bis zu 500 Kisten auf einmal.
- **Seriennummer:** 10 Stellen, das Jahr plus eine jährliche 6-stellige Folge (ORDER-DEMO-001), in derselben Transaktion reserviert und mit eindeutigem Index; sie wiederholt sich nie.
- **Etikett:** Code-128-Barcode der Seriennummer, die Nummer in großer Schrift, Materialien, Stückzahlen, MRP-Controller und Zeilen.
- **Stornieren:** Eine Kiste, die auf den Empfang wartet, kann storniert werden; die Teile gehen in den Rest zurück.
- **Kistenempfang** (`/schedule/receiving`): bestätigt die Kisten einzeln, mehrere markierte oder durch Lesen des Etiketts mit einem Barcodeleser, mit optionaler Bemerkung. Wer einen Empfang bestätigen darf, darf ihn rückgängig machen.
- **Kistennotizen:** Das Fenster zeigt die Notizen der Fertigungsplanzeilen der Materialien der Kiste und die Empfangsbemerkung (*Kistennotiz*), nur lesbar.
- **Freigabe je Controller:** Die Kisten-Registerkarten erscheinen nur für die Controller, die unter *Administration › Kisten je MRP* markiert sind (nie gespeichert = alle), und der Server lehnt die Aktionen der anderen ab.
- **Zugriff:** *Administration › Zugriff auf Seiten* hat die Gruppe *Registerkarten des Fertigungsplans* mit je einer Zeile für Notizen, virtuelle Kisten und Kistenempfang.

## 16. ERP-Kanbans

**ERP-Kanbans** (`/ERP-kanbans`) vergleicht die berechneten Kanbans mit den in ERP parametrierten. **PKHD** liefert die Regelkreise (BEHAZ = Anzahl Kanbans, BEHMG = Stück je Kanban; nur Kategorien K und I) und **PKPS** die Karten und ihren Status. Das Ergebnis je Material lautet: wie ERP, Kanbans hinzufügen oder entfernen, Stück je Kanban ändern, nicht in ERP oder nicht berechnet. Unter jedem Material erscheint die absteigende BoM mit den Komponenten, die einen Arbeitsplan haben. Vor der Wahl einer Familie, eines Loops, eines Versorgungsbereichs oder eines Materials wird nichts verglichen. Export nach Excel.

## 17. OEE-Blätter

**OEE-Blätter** (`/oee`) ersetzen die OEE-Tabelle je Maschine und Monat.

1. Maschine und Monat wählen und den Tag öffnen (`/oee/<Maschine>/<JJJJ-MM-TT>`); *Blatt von heute* führt direkt dorthin.
2. Das Blatt hat die drei Schichten (3., 1. und 2.) in Zeitintervallen (Standard: 22:10–05:05, 05:00–14:48, 14:40–00:09).
3. In jedem Intervall: bis zu fünf Part Numbers (Anzahl unter *Administration › Systemparameter*) mit Gut- und Schlechtteilen, geplanter Stillstand mit Grund, Rüst-, technische und organisatorische Minuten mit Grund, Werkzeugbruch und Bemerkung. Am Ende die Anzahl der Personen je Funktion und Schicht und die Bemerkungen. Der Prozess im Kopf kommt aus dem Bereich der Maschine.
4. Jede Änderung wird gespeichert, sobald der Bediener aufhört zu tippen („Gespeichert hh:mm:ss“); fällt die Verbindung aus, bleibt der Text auf der Seite und das Speichern wird nach 5 Sekunden wiederholt.

**Berechnungen:** gewichtete TC = Σ(TC × Stück) ÷ Stück (ohne Stück der einfache Durchschnitt der Part Numbers) · Ziel = (Intervallminuten − geplanter Stillstand) ÷ gewichtete TC · OEE = Gutteile ÷ Ziel · Leistung = 1 − (Verlustminuten + Σ TC × Stück) ÷ verfügbare Minuten. Ein Intervall mit Part Number zählt auch ohne Teile. Farben: grün ≥ 85 %, gelb ≥ 60 %, rot darunter (Grenzen unter *Systemparameter › OEE und Kennzahlen*). Zeile, Schichtsumme und Tageskennzahlen werden beim Tippen neu berechnet. Die TC jeder Part Number ist die der MAE des Blatts, wenn das Material Zykluszeiten je MAE hat.

**OEE-Einstellungen** (`/oee/settings`): Intervalle jeder Schicht (für alle Maschinen oder eine) und Grundlisten. Die Monatsansicht zeigt die OEE je Schicht und Tag; *Monat exportieren* lädt eine Excel-Datei herunter.

**OEE-Historie:** unter Importe eine SQLite-Datei (.db) je Monat mit den Tabellen von einer Zeile je Maschine, Tag, Intervall und Part Number (`oee_consolidado_unificado` und `oee_consolidado_<Maschine>`). Einen Monat erneut zu laden ersetzt den ganzen Monat; eine Datei mit zwei Monaten wird abgelehnt. Doppelte Zeilen zählen einmal. Die Datei wird gelesen, die Daten gehen in MySQL, und die Datei wird gelöscht. Eine Datei darf bis zu 200 MB und 2.000.000 Zeilen haben.

## 18. Stückzahlziele und Bereiche

- **Bereiche** (`/areas`): fassen Maschinen zusammen (eine Maschine in höchstens einem Bereich), geben den Kennzahlen und dem OEE-Blatt Prozess und PDCL und erhalten eine Abteilung.
- **Stückzahlziele** (`/oee/goals`): das tägliche Gutteilziel eines Bereichs. Bereich, Jahr und Monat wählen und jeden Tag eintragen; *Tage füllen* (Montag bis Freitag, Montag bis Samstag, Wochenende) und *Monat leeren* helfen. Ein leerer Tag hat kein Ziel; 0 ist ein Ziel von null Teilen.
- **Import aus Excel:** Blatt *Metas MAP - Power BI* (Datum + eine Spalte je Bereich) oder *METAS* (Datum, Prozess, Tagesziel). Jede Spalte wird über ihre Wörter dem Bereich zugeordnet, ohne Groß-/Kleinschreibung und Akzente zu beachten; mehrdeutige oder unbekannte Namen werden wie geschrieben gespeichert, und das Protokoll warnt. Eine leere Zelle ändert das Ziel nicht.
- Der Administrator ändert alle Bereiche, der Leiter nur die seiner Abteilung oder Familie, und Bediener lesen nur.

## 19. Produktionskennzahlen

Die Registerkarten der Kennzahlen stehen in der oberen Leiste: Produktion (Bearbeitung), Produktion (Montage und Prüfung), Monatsproduktion, Rüsten (Montage), Bedarfe, Bestätigungen, Schichtsimulator, TV-Anzeige und Karussells.

- **Produktion:** kaskadierende Filter für Monat, Tage, Produktlinie (PDCL), Prozess und Maschine. Messinstrumente für **OEE je Maschine** (Zeiger auf der OEE, Marke auf der Basis-OEE der Maschine; ein Klick filtert die Seite), mit einem gewichteten **Gesamt** je Prozess vor den Maschinen des Prozesses: Mit zwei Prozessen in der Auswahl gibt es zwei Gesamt-OEE-Instrumente (ein Prozess mit nur einer Maschine hat kein Gesamt, und die Maschinen ohne Prozess teilen sich ein *Gesamt*) und für **Gutteile** gegen das Ziel bis gestern. Tagesdiagramm der Gutteile mit den Schlechtteilen und der gestrichelten Ziellinie, die alle Tage verbindet; der heutige Tag ist hervorgehoben. Tabelle je Part Number und Matrix Stunde × Maschine mit Stückzahlen, OEE, Rüsten und Verlusten.
- **Ein Prozess:** Balken je Schicht gestapelt, mit den Gutteilen der Schicht in jeder Farbe (wenn sie hineinpassen), und die Ziellinie des Prozesses. Mit der Maus über der Farbe einer Schicht zeigt der Tooltip die Gutteile der Schicht, das Tagesziel und den **Anteil der Schicht** am Tagesziel (Gutteile der Schicht ÷ Tagesziel); an einem Tag ohne Ziel meldet der Tooltip *Kein Ziel für diesen Tag.* Der Tooltip des Tages zeigt auch den Anteil jeder Schicht und der Summe.
- **Mehrere Prozesse in der Auswahl (2 bis 6, Grenze unter *Systemparameter*):** Jeder Prozess hat seinen eigenen Balken der Gutteile, seinen eigenen schmalen Balken der Schlechtteile und seine eigene gestrichelte Ziellinie, alle in der Farbe des Prozesses; das Messinstrument wird zu **Gutteile je Prozess**, eines je Prozess gegen sein eigenes Ziel bis gestern. Teile und Ziele verschiedener Prozesse werden nie addiert. Der Tooltip jedes Tages zeigt die Teile und das Ziel jedes Prozesses.
- **Mehr als 6 Prozesse:** Das Diagramm addiert die Teile, die Ziellinie nimmt das höchste Ziel der Prozesse des Tages (ein Prozess ohne Ziel an dem Tag zählt 0) und ein Hinweis bittet, bis zu 6 Prozesse im Filter zu wählen.
- **Monatlich:** öffnet im Monat der Seite; andere Monate kommen über die Liste hinzu. Jahresdiagramm mit den von der Datenbank gebildeten Tagessummen.
- **Rüsten (Montage):** Rüstzeit gesamt, Anzahl der Wechsel und mittlere Zeit je Tag.
- **Datenquelle:** OEE-Blätter und importierte Historie; Maschine und Tag mit Blatt nutzen nur das Blatt. Der Prozess jeder Maschine kommt aus dem Bereich, aus der geladenen Datei oder aus *Administration › Maschinen und Prozesse*, das beides übersteuert.
- **TV-Anzeige** (`/indicators/tv`): die Produktion (Bearbeitung oder Montage) im Vollbild, ohne Menü, für einen Fernseher, der 24 Stunden am Tag läuft. Sie öffnet sich über die Schaltfläche **TV-Anzeige** der Produktionsseiten, die den Filter mitnimmt, oder über die Registerkarte oben. Sie zeigt die Messinstrumente für OEE und Gutteile und das Diagramm des laufenden Monats.
- **Echtzeit in der Anzeige:** Alle 10 Sekunden fragt die Anzeige den Server, ob sich in den OEE-Blättern, der OEE-Historie, den Zielen, den Bereichen, den Maschinen oder den Prozessen etwas geändert hat; wenn ja, werden nur die Zahlen, die Messinstrumente und das Diagramm ersetzt, ohne die Seite neu zu laden und ohne den Filter zu verlieren. Alle 5 Minuten und beim Tageswechsel aktualisiert sie sich ohnehin. *Live* zeigt die Uhrzeit der letzten Aktualisierung; ohne Netz bleiben die Zahlen stehen, der Status wechselt zu *Keine Verbindung, neuer Versuch* und die Anzeige versucht es in längeren Abständen erneut, bis zu 1 Minute.
- **Filter und Schaltflächen der Anzeige:** **Filter** öffnet Bereich, Produktlinie, Prozess und Maschine; der Filter steht in der Adresse der Seite, also die Seite im Browser des Fernsehers als Favorit speichern. Die Schaltflächen führen zurück zu den Kennzahlen, wechseln das Design und schalten das **Vollbild** ein; sie und der Mauszeiger verschwinden nach 6 Sekunden ohne Bewegung. Uhrzeit und Datum sind die des Werks. Wo der Browser es erlaubt, schaltet sich der Bildschirm nicht von selbst ab.
- **Anmeldung des Fernsehers:** Wenn die Anmeldesitzung abläuft, lädt die Anzeige die Seite von selbst neu, um sich wieder anzumelden (höchstens einmal alle 10 Minuten). Im Browser des Fernsehers bei der Microsoft-Anmeldung *Angemeldet bleiben?* mit **Ja** beantworten, damit das ohne Kennwortabfrage geschieht.
- **Zeiten der Anzeige:** Die 10 Sekunden, 5 Minuten, 1 Minute, 6 Sekunden und 10 Minuten oben und die Höhe des Diagramms sind die Standardwerte unter *Administration › Systemparameter › TV-Anzeige und Karussells*; offene Fernseher übernehmen neue Werte bei der nächsten Aktualisierung, ohne dass jemand sie bedient.
- **Karussells** (`/indicators/carousels`): die Liste der aktiven Karussells mit der Anzahl ihrer Folien; **Karussell öffnen** führt zur Fernsehansicht (`/indicators/carousel/<n>`), im Vollbild wie die TV-Anzeige. Die Folien wechseln nacheinander, jede für ihre eigene Zeit, mit einem Balken, der die verbleibende Zeit zeigt; die Punkte unten zeigen die aktuelle Folie und führen zu jeder Folie, und **Zurück**, **Anhalten**/**Fortsetzen**, **Weiter** und die Pfeiltasten wechseln die Folie ebenfalls. Die Zahlen werden wie in der TV-Anzeige aktualisiert: Die Seite fragt den Server, ob sich etwas geändert hat, ersetzt die Zahlen an Ort und Stelle und bleibt auf derselben Folie. Wenn der Administrator das Karussell ändert (Folien, Reihenfolge, Filter oder Zeiten), lädt der Fernseher die Seite von selbst neu. Werkszeit, *Live*, Design, Vollbild, ausgeblendeter Zeiger und Anmeldung des Fernsehers funktionieren wie in der Anzeige. Eine Folie ohne Daten im Zeitraum meldet *Für diese Folie gibt es noch keine Produktionsdaten* und zeigt die Zahlen von selbst, sobald die OEE-Blätter ausgefüllt sind. Die Karussells werden unter *Administration › Kennzahlen-Karussells* angelegt (Abschnitt 22).
- **Schichtsimulator** (`/indicators/shifts`): zeigt die Auswirkung, wenn eine oder mehrere Schichten einer Maschine wegfallen, und wie viel die anderen Schichten übernehmen müssten, mit der Wahl, welche Schichten welcher Maschinen die Teile erhalten. Filter: **Ab dem Monat** und **Bis zum Monat** (ohne Auswahl die vollen Monate vor dem laufenden: Standard 2 in *Systemparameter › Schichtsimulator*; bis zu 12 Monate), Produktlinie und Prozess. Jeder Prozess hat seinen eigenen Block, und Teile, Ziele und OEE verschiedener Prozesse werden nie addiert.
- **Zahlen des Prozesses pro Produktionstag** (Tag mit Produktion im Prozess): **Gutteile pro Tag**, **OEE des Prozesses**, **Ziel pro Tag** (Mittel der Tagesziele aus *Stückzahlziele* an den Tagen mit Ziel), **Bedarf pro Tag (ERP)** und **Kapazität pro Tag**, mit dem Anteil von Ziel und Bedarf, den die Kapazität deckt. Der Bedarf ist der Monatsbedarf der ERP-Bedarfe (Abschnitt 10) der im Prozess gefertigten Teile, geteilt durch die Produktionstage jedes Monats oder durch die Tage mit Ziel, wenn es mehr sind (in einem Monat, der noch nicht zu Ende ist); ein Teil ohne Produktion im Zeitraum zählt für den Prozess seiner Maschine in *Materialien*, und die verwendeten Monate stehen unter der Zahl.
- **Kapazität, OEE-Grenze und Reserve:** Die Kapazität einer Schicht ist das, was sie bei ihrer **OEE-Grenze** in den schon gearbeiteten Stunden schaffen würde: die Teile bei 100 % (verfügbare Zeit ÷ Zykluszeit, wie im OEE-Blatt) × OEE-Grenze oder das schon Gefertigte, wenn es mehr ist. Die OEE-Grenze ist der höhere Wert aus *Systemparameter › Schichtsimulator* (Standard 85 %) und dem OEE-Ziel der Maschine; das Feld **OEE-Grenze (%)** ändert die Grenze nur für die offene Simulation. Die **Reserve** ist das, was die Schicht bis zu ihrer OEE-Grenze noch schaffen kann.
- **Schichten entfernen und wählen, wer übernimmt:** In den Zeilen der Tabelle **Schicht entfernen** ankreuzen; mehrere Schichten können auf einmal entfernt werden. Die Gutteile jeder entfernten Schicht gehen an die anderen Schichten desselben Prozesses mit Zykluszeit, jede im Verhältnis zu ihrer Reserve und nie über ihre OEE-Grenze; eine Reserve, die einer entfernten Schicht gegeben wurde, wird keiner anderen noch einmal gegeben. Um die Verantwortlichen zu wählen, bei den übernehmenden Schichten **Erhält Teile** ankreuzen: in einem Prozess mit einer markierten Schicht erhalten nur die markierten Schichten die Teile, auch die derselben Maschine wie die entfernte Schicht, und die anderen zeigen *Nicht markiert*; eine entfernte Schicht erhält keine Teile. In einem Prozess ohne markierte Schicht gilt **Wer übernimmt**: *Andere Maschinen des Prozesses* lässt die Schichten derselben Maschine weg, und *Alle Schichten des Prozesses* nimmt alle. Was nicht in die Reserve passt, ist die **Fehlmenge**. Ein Teil mit Zykluszeiten je MAE geht nur an die MAEs, die eine Zeit dafür haben oder es im Zeitraum schon gefertigt haben, und seine Stückzahl wird mit der Zykluszeit der aufnehmenden MAE umgerechnet: Die Reserve wird in der Zeit jeder Schicht gemessen, und ein Teil, das keine andere MAE fertigt, geht in die Fehlmenge.
- **Ergebnis der Simulation:** der Streifen mit den *In der Simulation entfernten Schichten* und den *Zum Übernehmen gewählten Schichten*; **Umzuverteilende Teile pro Tag**, **Übernommen pro Tag** (mit dem Anteil der Teile), **Fehlmenge pro Tag** (auch in Produktionsschichten pro Tag und mit den Teilen, die keine andere MAE fertigt) und **OEE der übernehmenden Schichten** vorher → nachher, mit der OEE, die alle Schichten, die übernehmen können (die unter **Erhält Teile** markierten, falls vorhanden), bräuchten, um alles zu übernehmen; Gutteile, Kapazität und die Deckung von Ziel und Bedarf erscheinen als vorher → nachher. In der Tabelle: Schicht mit den Arbeitstagen darunter, Gutteile pro Tag, Anteil am Tagesziel, OEE, OEE-Grenze, Reserve pro Tag, die Haken **Schicht entfernen** und **Erhält Teile** (entfernte Zeilen rot, zum Erhalten markierte blau), Änderung pro Tag, **Benötigte OEE** (Balken mit der aktuellen OEE, dem Zuwachs und der Marke der Grenze) und der **Status**: *Entfernt*, *Übernimmt*, *An der Grenze*, *Keine Reserve*, *Nicht markiert*, *Fertigt das Teil nicht*, *Gleiche Maschine*, *Ohne Zykluszeit* oder *Ohne Schicht*. Das Diagramm zeigt die Gutteile pro Tag jeder Maschine nach Schicht, das Übernommene oben und das Entfernte daneben.
- **Datenquellen des Simulators:** OEE-Blätter und importierte Historie (wie in den Produktionskennzahlen), *Stückzahlziele*, das OEE-Ziel der Maschinen und der Monatsbedarf der ERP-Bedarfe. Die Simulation speichert nichts: die Adresse der Seite behält die Filter und die Haken von **Schicht entfernen** und **Erhält Teile**, und **Simulation zurücksetzen** nimmt alle Haken weg.

## 20. Kennzahl Bedarfe

**Kennzahlen › Bedarfe** (`/indicators/requirements`) hat eine Seite je Familie, eingerichtet unter *Administration › Familien (Bedarfe)* (Name, Spalten, Familie der Materialien, Scheibenserie, verknüpfter Versorgungsbereich, Reihenfolge, aktiv und AD-Gruppen, die sie sehen).

- **Spalten:** Rückstand, KW, KW+1, KW+2 (Wochen von Montag bis Sonntag), Bestand in den Lagerorten der Familie, **Visual** (Unter, Innerhalb, Über oder Exot) gegen Minimum und Maximum und der Bestand entlang der Kette OSU1 bis OSU4 (behandelt, bearbeitet, gesägt, Rohmaterial), aufgebaut über die BoM und ergänzt durch die ERP_MD04.
- **Minimum und Maximum:** aus der Kanban-Berechnung jedes Loops im Monat seiner letzten Parametereinstellung (der Kopf nennt den Monat); ein aufgeteiltes Material addiert seine Teile. Die Filter Jahr und Monat filtern nur die Bedarfe.
- **Ohne Karten im Monat:** Summe = Rückstand + Rest des Monats + 2 Folgemonate; Durchschnitt = Summe ÷ 3; Tag = Durchschnitt ÷ 20; Minimum = 4 Tage und Maximum = 7 Tage, auf eine gerade Zahl aufgerundet. Erscheint mit **≈**. Unter 5 % der Seitensumme bleibt das Material Exot. Diese Zahlen sind die Standardwerte unter *Systemparameter › Bedarfskennzahl*, wo auch die Lagerorte der Spalten, die Positionen der Seiten und die ausgelassenen Beschreibungen und MRP-Elemente stehen.
- **Versorgungsbereich der Familie:** Mit Versorgungsbereich erscheinen nur die Materialien mit Regelkreis darin.
- **Zugriff:** Eine Familie ohne Gruppen sehen alle, die die Kennzahl öffnen; mit Gruppen nur deren Mitglieder.

## 21. Bestätigungen

**Kennzahlen › Bestätigungen** (`/indicators/confirmations`) vergleicht die in ERP rückgemeldeten Teile (ERP_MSEG) mit den OEE-Gutteilen je Maschine, Tag und Part Number (Differenz = ERP − OEE), die größten Differenzen zuerst. Die Maschine jeder ERP_MSEG-Zeile kommt aus der OEE (die Maschine, die das Material an dem Tag erfasste, sonst die, die es am häufigsten erfasste, sonst die angelegte); vorher die OEE-Historie laden.

## 22. Administration

**Administration** (`/admin`) ist nur für Superadministratoren. Jede Änderung geht ins Audit-Protokoll und gilt ohne neue Veröffentlichung.

| Registerkarte | Zweck |
|---|---|
| Übersicht | Gruppen, Werke, Regeln, letzte Änderungen und Verknüpfungen |
| Gruppen | Interne und angelegte Gruppen, Object ID, Rechte, Abteilungen, Familien, Werke und *AD-Gruppen ohne Verknüpfung* (Abschnitt 3) |
| Abteilungen und Familien | Abteilungen, Familien und MRP-Controller (Abschnitt 2) |
| Zugriff auf Seiten | Matrix Seite × Gruppe: Standard, Kein Zugriff, Ansehen oder Bearbeiten |
| Importberechtigungen | Matrix Karte × Gruppe der Importe; ohne Auswahl gilt die Standardregel |
| Filter je Feld | Erlaubte Werte und Anzeige jedes Filters (Familie, Lagerort, MRP-Controller, Kunde, Prozess, Produktlinie, Loop, Maschine, Dispositionselement), je Seite und Gruppe; gilt auch für Exporte |
| Familien (Bedarfe) | Seiten der Kennzahl Bedarfe (Abschnitt 20) |
| Maschinen und Prozesse | Prozess und PDCL jeder Maschine in den Kennzahlen, auch der Maschinen, die nur in der OEE-Historie vorkommen |
| Fertigmaterial | Regel, die festlegt, was Fertigmaterial ist (siehe unten) |
| Kisten je MRP | Für virtuelle Kisten freigegebene Controller (Abschnitt 15) |
| Spalte Typ je MRP | Controller, die die Spalte Typ zeigen (Abschnitt 14) |
| Werke | Werke, Standardwerk und Zeitzone |
| Werkszuordnung | Ordnet Materialien, Maschinen, Loops und Bereiche einem Werk zu |
| Systemparameter | Fachliche Grenzen, Zeiten, Listen und Wörter der Seiten (siehe unten) |
| Kennzahlen-Karussells | Folgen von Kennzahl-Folien für die Fernseher (siehe unten) |
| Terminal | Laufprotokoll live (Abschnitt 23) |
| Einstellungen | Hinweis oben, Fußzeile, Aufbewahrung, Datum und Uhrzeit |
| Gruppe simulieren | Zeigt die Plattform so, wie die Mitglieder einer Gruppe sie sehen; bis *Simulation beenden* lässt sich nichts ändern |

**Fertigmaterial** (`/admin/finished-materials`): die Regel, die festlegt, welche Materialien Fertigprodukte sind; sie gilt für Berechnungen, Sequenzierung, Maschinenverteilung, Zeitleiste und Fertigungsplan.

- **Felder:** Präfixe der Nummer (bis zu 30, durch Kommas getrennt), *Buchstaben am Anfang der Nummer ignorieren* (R902… wird als 902… gelesen), weitere Ausdrücke (bis zu 30, einer pro Zeile; `*` steht für beliebige Zeichen und `?` für genau eines, mit mindestens zwei Buchstaben oder Ziffern), Wörter für Material in Bearbeitung (bis zu 60; Groß- und Kleinschreibung sowie Akzente spielen keine Rolle) und die Listen der immer fertigen und der nie fertigen Materialien (je bis zu 500, mit oder ohne die Buchstaben am Anfang).
- **Reihenfolge:** Liste nie fertig › Liste immer fertig › Wort für Material in Bearbeitung in der Beschreibung (nicht fertig) › Präfix › Ausdruck; jedes andere Material ist nicht fertig.
- **Material prüfen** erklärt mit der gespeicherten Regel, warum eine Nummer fertig ist oder nicht; **Bekannte Materialien** zählt die fertigen im Materialstamm und in den Bedarfen (ERP_MD04).
- **Speichern:** Falsche Werte werden abgelehnt und nichts wird gespeichert; die Regel braucht mindestens ein Präfix, einen Ausdruck oder ein immer fertiges Material. Nach dem Speichern listet die Seite die Materialien, die jetzt fertig sind, und die, die nicht mehr fertig sind, und Maschinenverteilung und Berechnungen verwenden sofort die neue Regel.
- **Standardregel,** solange keine Regel gespeichert ist: Präfixe 90 und 91, Buchstaben am Anfang ignoriert und die Wörter für Material in Bearbeitung (UNFINISH, TRATAD, TREATED, PRÉ-USINAD, PRE MACH, MACH&…).

**Systemparameter** (`/admin/parameters`): Die fachlichen Werte, die die Seiten verwenden (Grenzen, Zeiten, Listen und Wörter), werden hier geändert, ohne den Code zu bearbeiten oder eine neue Version zu veröffentlichen. Die Übersicht zeigt die 10 Bereiche, wie viele Parameter jeder hat und wie viele einen eigenen Wert haben.

| Bereich | Was eingestellt wird |
|---|---|
| Kanbanberechnung | Anteil der Klasse Define, zulässiger Pareto-Bereich, Tage der OEE-Historie, größte Bedarfsabweichung, Arbeitstage ohne Kalender, Nennkapazität und OEE einer Maschine ohne eigenen Wert sowie POT und RT1 bis RT6 als Vorschlag für neue Parameter |
| Bedarfskennzahl | Monate, Tage und Grenzen der Schätzung (≈), MRP-Elemente, die kein Bedarf sind, ausgelassene Beschreibungen, Lagerorte der Spalten und des Rohmaterials, Positionen der Seiten Lackierung, Ventile, A2F-Motoren und A10-Pumpen, Segmente des Kreisdiagramms und Zeilen der Seitenliste |
| Fertigungsplan, Notizen und Kisten | Angebotene Horizonte und der Standardhorizont, MRP-Elemente der Montage- und Exportzeilen, Länge einer Notiz und Grenzen der virtuellen Kisten und des Wareneingangs |
| Sequenzierung, Rampen und Stufen | Tage für dringend und für Achtung, Wörter für vorbearbeitetes und behandeltes Material, nächste Karten einer Maschine, Ebenen und Komponenten der BoM auf einer Karte, Positionen einer Rutsche, Karten je Position und Ebenen des Saldos und der Familienführer |
| ERP-Daten und Größen | Kanban-Kategorien (PKHD-RKSTA), Versorgungsbereiche je Material, Ebenen und Komponenten der BoM eines Kanbans, Nenngrößen und ihre Entsprechungen und Wörter der Scheiben |
| Familienwörter | Wörter der Beschreibung, die die Familie eines Materials und der Bedarfe ergeben |
| OEE und Kennzahlen | OEE in Grün und in Gelb, Part Numbers je Stunde des OEE-Blatts, neuer Speicherversuch des Blatts, Monate der OEE-Statistik, Wörter der Montageprozesse, Prozesse mit eigenem Balken und Ziel und Grenzen der Datei der OEE-Historie |
| TV-Anzeige und Karussells | Abfrageintervall, vollständiges Neulesen, längste Wartezeit ohne Verbindung, Abstand zwischen Anmeldungen, ausgeblendeter Zeiger, Standardzeit einer Folie und Höhen der Diagramme |
| Schichtsimulator | Gelesene Monate, wenn kein Monat gewählt ist, und die OEE, bis zu der eine Schicht die Teile einer entfernten Schicht übernimmt (das OEE-Ziel der Maschine gilt, wenn es höher ist) |
| Listen und Grenzen | Zeilen je Seite der Stammdaten und der ERP-Listen, Zeilen von ERP-Kanbans, der Dateivorschau, der BoM, der SQL-Abfrage, der Werkszuordnung und der Bestätigungen, Kunden in den Filtern, in der oberen Leiste gehaltene Registerkarten und AD-Gruppen ohne Zuordnung |

- **Jeder Parameter** zeigt den verwendeten Wert, den Standard (*Standard:*), die Einheit und die Marke *Eigener Wert*, wenn er geändert wurde; jeder Bereich nennt die Seiten, auf denen die Werte verwendet werden (*Verwendet in:*), mit Links.
- **Listen:** ein Wert je Zeile (Kommas trennen ebenfalls); Paare als `Name = Wert`, eines je Zeile. Ein leeres Feld kehrt zum Standard zurück.
- **Parameter speichern** prüft alle Felder des Bereichs vor dem Speichern. Ein Wert, der keine Zahl ist, ganzzahlig sein muss oder außerhalb des Bereichs liegt, speichert nichts: Die Seite meldet *Es wurde nichts gespeichert. Korrigieren Sie die Felder unten.* und jedes Feld sagt, was zu korrigieren ist, mit dem eingegebenen Wert. Der Bereich prüft die Werte auch gegeneinander: Die OEE in Gelb beginnt unter der OEE in Grün, der standardmäßig geöffnete Horizont ist einer der angebotenen Horizonte und die unteren Grenzen überschreiten die oberen nicht.
- **Standardwerte wiederherstellen** setzt den ganzen Bereich auf die Standards zurück.
- **Wann es gilt:** Die Änderung erreicht alle Seiten innerhalb weniger Sekunden, ohne Neustart (jeder Service erhält die Parameter mit der Zugriffsrichtlinie, die alle 5 s erneuert wird); offene TV-Anzeigen und Karussells übernehmen die neuen Zeiten von selbst. Jedes Speichern geht ins Audit-Protokoll.
- **Zahlen in diesem Handbuch:** Die in den anderen Abschnitten für diese Punkte genannten Zahlen (zum Beispiel der Pareto-Bereich von 70 bis 90 %, die Rutschen mit 12 Fächern zu 5 Karten, die Notizen mit 2000 Zeichen, die 500 Kisten auf einmal, die OEE-Farben, die Bedarfsschätzung und die Zeiten der TV-Anzeige) sind die Standardwerte.
- **Außerhalb dieser Seite:** Kennwörter und Geheimnisse, die MySQL-Verbindung und TLS, die Anmeldung, die Object IDs der eingebauten Gruppen und die Infrastruktureinstellungen bleiben in den Umgebungsvariablen (Abschnitt 29); das Format der ERP-Dateien und Tabellenblätter, das SQL und der Aufbau der Seiten bleiben im Code.

**Kennzahlen-Karussells** (`/admin/carousels`): die Karussells, die die Fernseher unter *Kennzahlen › Karussells* zeigen.

- **Anlegen:** dem Karussell einen Namen geben (bis zu 80 Zeichen; ein schon vorhandener Name, auch in anderer Groß- und Kleinschreibung, wird abgelehnt) und die Folien hinzufügen, bis zu 40 je Karussell.
- **Karussell:** Name, *Zeit jeder Folie* (5 bis 600 s; leer = die Standardzeit unter *Systemparameter*, 20 s) und *Aktiv (erscheint unter Kennzahlen › Karussells)*. Ein ausgeschaltetes Karussell erscheint nicht in der Liste und öffnet sich nicht.
- **Folie:** Kennzahl, Titel auf dem Bildschirm (leer = der Name der Kennzahl), Bereich (Zerspanung oder Montage und Prüfung), Zeitraum, Zeit auf dem Bildschirm (5 bis 600 s; leer = die Zeit des Karussells) und die Filter für Produktlinie, Prozess und Maschine (leer = alle). Die Seite zeigt nur die Felder, die die Kennzahl verwendet.
- **Kennzahlen:** Komplette Anzeige (OEE je Maschine, Gutteile und die Produktion des Monats wie in der TV-Anzeige), Produktion pro Tag (Gutteile jedes Tages je Schicht oder je Prozess, mit der Ziellinie), OEE je Maschine (ein Instrument je Maschine und ein Gesamt je Prozess), Gutstück gegen das Ziel (ein Instrument je Prozess), OEE pro Tag (ein Diagramm je Prozess gegen das OEE-Ziel), Verluste je Maschine (Minuten geplanter Stillstände, Rüsten und technischer und organisatorischer Abweichungen), Zeitfenster je Maschine, Part Numbers, Produktion pro Monat (Zerspanung) und Rüsten pro Tag (Montage).
- **Zeiträume:** Laufender Monat, Letzte 7 Tage (innerhalb des Monats), Gestern und Heute. Produktion pro Tag und OEE pro Tag zeigen immer den laufenden Monat, Produktion pro Monat das Jahr.
- **Reihenfolge und Entfernen:** **Nach oben** und **Nach unten** ändern die Reihenfolge; **Folie entfernen** nimmt eine Folie heraus; **Karussell löschen** löscht das Karussell mit seinen Folien.
- **Karussell öffnen** öffnet die Fernsehansicht in einer neuen Registerkarte, und **Zeiten und Größen** führt zum Bereich *TV-Anzeige und Karussells* der Parameter. Jede Änderung erreicht die offenen Fernseher von selbst (Abschnitt 19).

## 23. Audit, Terminal und Aufbewahrung

- **Audit-Protokoll** (*Audit und Aufbewahrung*, nur Administratoren): jede Änderung, abgelehnte Anfrage (401/403) und jeder Datendownload, mit Zeitpunkt, Methode, Pfad und Ergebnis. Export nach Excel.
- **Terminal** (`/admin/terminal`): Jede Seite, Aktion, jeder Fehler und Programmstart wird zu einer Zeile (`app_log`), mit Filtern nach Stufe, Typ und Text. E-Mail-Adressen werden maskiert.
- **Aufbewahrung:** tägliche Routine des Activity-Service; Audit `RELOWISA_AUDIT_MONTHS` Monate (Standard 12), Terminal die Tage aus *Administration › Einstellungen* (Standard 90); Schaltfläche *Abgelaufene Daten jetzt löschen*.

## 24. Datenschutz: keine personenbezogenen Daten

- Kein Name, keine Anmeldung, keine E-Mail, keine EDV-Nummer, keine IP-Adresse und keine personenbezogene Einstellung wird gespeichert oder angezeigt. Die obere Leiste zeigt nur die Rollen aus den Gruppen.
- Der Zugriff kommt nur aus den AD-Gruppen: Seiten, Filter, Werke und Abteilungen werden Gruppen gewährt.
- Notizen, Gefertigt-Markierungen, Kisten, NPK-Regeln, Vorrichtungen, Rutschen, Maschinenprozesse und Importe speichern nur Datum und Uhrzeit.
- Codes von AD-Gruppen ohne Verknüpfung speichern nur den Code und den letzten Tag.
- Das OEE-Blatt speichert die Anzahl der Personen je Funktion, nie Namen.
- Bei jedem Start prüft jeder Service seine Tabellen und löscht alle gefundenen personenbezogenen Daten (`forget_people` in `schema.py`).
- Der Freitext der Notizen ist die einzige Stelle, an der jemand einen Namen eintippen könnte.
- `tests/integration/test_no_personal_data.py` nutzt das System als zwei Personen und prüft, dass nichts von ihnen in der Datenbank bleibt.

## 25. Sicherheit und Verschlüsselung

- **HTTPS:** In cloud provider erhält eine HTTP-Anfrage ein 301 auf HTTPS (außer `/health`), mit HSTS.
- **MySQL:** immer TLS, mit geprüftem Serverzertifikat und Hostnamen; jede neue Verbindung prüft `Ssl_version` und wird ohne TLS abgelehnt. `MYSQL_SSL_CA` verweist auf eine eigene CA-Datei. In cloud provider wird `MYSQL_SSL=0` ignoriert.
- **Gespeicherte Daten:** managed relational database verschlüsselt Daten, Sicherungen und Protokolle mit AES-256.
- **Karte Verschlüsselung:** *Administration › Datenbank* zeigt die Browserverbindung, TLS-Version und Chiffre von MySQL, ob der Server TLS verlangt, und die gespeicherten Daten.
- **Sicherheits-Header** in jeder Antwort: Content-Security-Policy, X-Content-Type-Options, X-Frame-Options, Referrer-Policy, Permissions-Policy, Cross-Origin-Opener-Policy und Strict-Transport-Security.
- **Zwischen den Services:** mit HMAC-SHA256 signierter Principal, 5 Minuten gültig (Abschnitt 27).
- **Anfragen von anderen Seiten:** Ein POST mit einem `Origin` einer anderen Domain wird abgelehnt.
- **Datenbankpasswort:** in cloud provider im Key Vault gespeichert und über die Referenz `@Microsoft.KeyVault(...)` gelesen (`docs/tecnica/DEPLOY.md`).
- **SQL-Abfrage:** nur Administratoren, ein einziges SELECT, in einer schreibgeschützten Transaktion, höchstens 2.000 Zeilen (Grenze unter *Systemparameter*).

## 26. Rex, der Hilfeassistent

**Rex** öffnet sich über die blaue Lasche am rechten Rand jeder Seite. Er beantwortet, wie das System bedient wird: zuerst mit den Schritt-für-Schritt-Anleitungen (etwa 30 Themen in den 4 Sprachen, beginnend mit der aktuellen Seite) und, wenn nichts passt, mit den Passagen dieser Dokumentation, die am besten zur Frage passen, mit Links zu den Seiten. Nichts wird generiert und nichts verlässt das Programm; Rex liest die Datenbank nicht. Grenze von 20 Fragen je Minute. Code in `services/assistant/`.

## 27. Microservice-Architektur und Gateway

Die Plattform hat sieben Microservices hinter einem Gateway. Nur das Gateway ist öffentlich.

| Service | Verantwortung | Datenbank |
|---|---|---|
| `gateway` | Einziger Eingang: statische Dateien, `/health`, HTTPS, Anmelde-Header, Routing nach Pfad, Sicherheits-Header, Anfrageprotokoll | keine |
| `identity` | Gruppen, Seiten, Filter, Werke, Abteilungen, Familien, MRP-Controller, Importberechtigungen, Einstellungen, Systemparameter, Simulation und die Zugriffsrichtlinie | `relowisa_identity` |
| `planning` | Stammdaten, ERP-Importe, BoM, Kanban-Berechnung, Verteilung, Sequenzierung, Fertigungsplan, Kisten, Zeitleiste und Kennzahl Bedarfe | `relowisa_planning` |
| `production` | OEE-Blätter, Ziele, Bereiche, Produktionskennzahlen, TV-Anzeige, Kennzahlen-Karussells, OEE-Historie und Bestätigungen | `relowisa_production` |
| `activity` | Audit, Terminal und Aufbewahrung | `relowisa_activity` |
| `assistant` | Rex | keine |
| `portal` | Start, Registerkarten, Über, Sprache, Fehlerseite, Datenbankübersicht und SQL-Abfrage | keine |

- **Weg einer Anfrage:** Das Gateway liest den Anmelde-Header, fragt identity, was die Gruppen dürfen (Antwort 15 s gespeichert), wählt den Service nach dem Pfad und leitet die Anfrage mit dem signierten Principal weiter (HMAC-SHA256 mit `RELOWISA_INTERNAL_SECRET`, 5 Minuten gültig). Der Service prüft die Signatur vor seinen eigenen Zugriffsregeln.
- **Schutz durch das Gateway:** Es entfernt die internen und Anmelde-Header, die vom Browser kommen, und beantwortet `/internal/*` mit 404.
- **Geschlossenes Versagen:** Ohne identity kommt niemand hinein. Fällt ein anderer Service aus, sind nur seine Seiten nicht erreichbar.
- **Daten:** Jeder Service mit Daten hat seine Datenbank und legt seine Tabellen selbst an; ein Service liest nie die Tabellen eines anderen und fragt, was er braucht, über die interne API ab. Production hält eine schreibgeschützte Kopie der Maschinen, Materialien und des Monatsbedarfs von planning (`ref_*`), innerhalb von 5 s aktualisiert; der Bedarf jedes Jahres bleibt in der Kopie, wenn planning zu einem anderen Jahr wechselt. Tabellennamen wiederholen sich nie, daher können alle Services auch eine einzige Datenbank nutzen.
- **Schichten jedes Service** (`services/<service>/<service>_service/`): `app.py` (baut den Service), `api/` (Routen), `services/` (Anwendungsfälle), `domain/` (reine Regeln), `repositories/` (SQL der eigenen Tabellen), `readers/` (Tabellenblätter), `presenters/` (Daten für die Seiten), `clients/` (Aufrufe anderer Services), `views/` (Vorlagen) und `schema.py` (Tabellen).
- **Gemeinsame Bibliothek** (`shared/relowisa_shared/`): `db` (MySQL mit der sqlite3-Schnittstelle, Pool und TLS), `security`, `http` (signierter interner Client), `web` (Seitenrahmen, statische Dateien, Diagramme), `i18n`, `timekeeping`, `spreadsheets`, `events`, `privacy` und `parameters` (Katalog der Systemparameter).
- **Systemparameter:** Der Service identity speichert nur die geänderten Werte (`app_settings`, Schlüssel `admin.param.*`) und liefert sie mit der Zugriffsrichtlinie aus; jeder Service liest sie über den Katalog von `relowisa_shared.parameters`, der Typ, Bereich und Standardwert jedes Parameters kennt. Ein fehlender oder ungültiger Wert fällt auf den Standard zurück.
- **Coderegeln**, durch die Tests geprüft: eine Verantwortung je Modul; kein zwischen Anfragen geteilter Zustand in Funktionsattributen, `global` oder Modulcontainern; SQL nur auf den eigenen Tabellen des Service; keine Kommentare im Code.
- **Betrieb:** In der managed web hosting platform laufen die sieben Services in einem gunicorn-Prozess (1 Worker, `RELOWISA_THREADS` Threads, Standard 8), mit denselben Signaturen und Regeln; in Docker Compose oder Container Apps ein Container je Service. Details in `docs/tecnica/ARQUITETURA.md`.

## 28. MySQL-Datenbank

- **Server:** managed relational database – Flexible Server (MySQL 8.4), `utf8mb4` mit Sortierung `utf8mb4_0900_as_cs`.
- **Modi:** eine Datenbank je Service (`relowisa_<Umgebung>_<Service>`, jede mit eigenem Benutzer) oder eine von allen Services gemeinsam genutzte Datenbank (`MYSQL_DATABASE` überall gleich), der Modus der Web App.
- **Verbindung:** `relowisa_shared.db` öffnet die Verbindungen (Pool, geprüftes TLS, Sitzungszeitzone = Zeitzone des Standardwerks) und übersetzt das SQL der Services für MySQL.
- **Schema:** Beim Start legt jeder Service die Tabellen und Spalten an, die in seiner Datenbank fehlen.
- **Aufteilung der Datenbanken:** `python -m tools.database_split --source <Datenbank>` zeigt den Plan; `--apply` kopiert die Tabellen einer einzelnen Datenbank in die Datenbanken der Services (`--replace` kopiert erneut darüber), und `--mode shared --apply` bereitet die einzelne Datenbank für alle Services vor. Die Quelldatenbank wird nie verändert.
- **Sicherung:** automatische Sicherungen und Point-in-Time-Wiederherstellung von cloud provider (*Backup and restore*); für eine einzelne Kopie `mysqldump --databases` von einem in der Firewall freigegebenen Rechner.
- **Netzwerk:** Die Firewall lässt nur die ausgehenden IPs der Web App (oder der Container-Apps-Umgebung) und berechtigte Rechner zu; die engere Alternative ist ein virtuelles Netzwerk mit privatem Endpunkt.
- Die einzige SQLite-Datei, die die Plattform öffnet, ist der unter Importe hochgeladene Monat der OEE-Historie, der nach dem Lesen gelöscht wird.

Schritt für Schritt in `docs/tecnica/MYSQL.md`.

## 29. Installation, Betrieb und Umgebungsvariablen

Mit Docker (ein Container je Service und ein MySQL 8.4 mit einer Datenbank je Service):

```bash
cp .env.example .env                  # Passwörter und RELOWISA_INTERNAL_SECRET ändern
docker compose up -d --build --wait   # http://localhost:8000
```

Ohne Docker (die sieben Services in einem Prozess, alle auf der Datenbank aus `MYSQL_DATABASE`):

```bash
pip install -r requirements.txt
MYSQL_HOST=127.0.0.1 MYSQL_DATABASE=demo_development MYSQL_USER=relo MYSQL_PASSWORD=relo MYSQL_SSL=0 python -m tools.dev_server   # http://127.0.0.1:8000
```

Wichtigste Abhängigkeiten: `bottle`, `gunicorn`, `PyMySQL`, `certifi`, `cryptography`, `pandas`, `openpyxl` und `python-calamine`.

| Variable | Bedeutung | Standard |
|---|---|---|
| `MYSQL_HOST`, `MYSQL_PORT` | MySQL-Server (Pflicht in den Services mit Datenbank) | —, `3306` |
| `MYSQL_DATABASE` | Datenbank des Service oder die gemeinsame Datenbank | `relowisa` |
| `MYSQL_USER`, `MYSQL_PASSWORD` | Anmeldung bei MySQL (in cloud provider das Passwort über die Key-Vault-Referenz) | — |
| `MYSQL_SSL`, `MYSQL_SSL_CA` | TLS (`1`; `0` nur außerhalb von cloud provider) und eigene CA-Datei | `1` |
| `MYSQL_TIMEZONE` | Sitzungszeitzone, nur wenn die des Standardwerks nicht gelesen werden kann | — |
| `RELOWISA_AUTH` | `azure`, `dev` oder `off` (Abschnitt 3) | `azure` in cloud provider, sonst `off` |
| `RELOWISA_DEV_GROUPS` | Gruppen des Modus `dev`, durch Komma getrennt | — |
| `RELOWISA_GROUP_IDS` | `NAME=object id;...` der internen Gruppen (identity) | — |
| `RELOWISA_TRUST_HEADER` | `1` im Gateway hinter der integrierten Authentifizierung von Container Apps | — |
| `RELOWISA_INTERNAL_SECRET` | Signaturgeheimnis, in allen Containern gleich (ein Prozess erzeugt sein eigenes) | — |
| `RELOWISA_<SERVICE>_URL` | Interne Adresse jedes Service | `http://<service>:8000` |
| `RELOWISA_THREADS` | gunicorn-Threads | `8` |
| `RELOWISA_AUDIT_MONTHS` | Aufbewahrung des Audit-Protokolls | `12` |
| `RELOWISA_POLICY_TTL`, `RELOWISA_MAPS_TTL` | Cache-Sekunden der Richtlinie und der Abteilungszuordnungen | `5`, `10` |
| `RELOWISA_WARMUP` | `0` schaltet das Vorwärmen der Caches beim Start ab | `1` |
| `RELOWISA_HOST`, `PORT`, `RELOWISA_DEBUG` | Entwicklungsserver | `127.0.0.1`, `8000`, `0` |

Die vollständige Liste steht in `docs/tecnica/DEPLOY.md`.

## 30. Bereitstellung in cloud provider

- **Web App (App Service), ein Prozess:** den **Inhalt** des Projektordners zippen (`wsgi.py`, `gunicorn.conf.py` und `requirements.txt` im Wurzelverzeichnis des Zips, ohne `node_modules`, `coverage` und `tests`) und über das Deployment Center veröffentlichen. Startbefehl: `gunicorn -c gunicorn.conf.py wsgi:app`. Die `wsgi.py` im Wurzelverzeichnis baut die sieben Services in einem Prozess (`tools/web_app`) auf der Datenbank aus `MYSQL_DATABASE`. Die Datenbank einmalig mit `python -m tools.database_split --source <Datenbank> --mode shared --apply` vorbereiten.
- **Container Apps, ein Container je Service:** Jeder Service ist ein Image aus demselben `Dockerfile` (`--build-arg SERVICE=<service>`); das Gateway mit externem Ingress und integrierter Authentifizierung, die anderen mit internem Ingress auf Port 8000, alle mit demselben `RELOWISA_INTERNAL_SECRET`.
- **Empfohlene Einstellungen:** HTTPS Only, mindestens TLS 1.2, Authentifizierung erforderlich (einzelner Mandant), Datenbankpasswort im Key Vault, FTP und SCM Basic Auth aus, MySQL-Firewall ohne persönliche IPs, Activity-Log-Warnungen.
- **Umgebungen:** zuerst in der Entwicklungs-Web-App veröffentlichen, prüfen, dann in der Produktion veröffentlichen.

Schritt für Schritt, Variablen und Rückkehr zu einer früheren Veröffentlichung: `docs/tecnica/DEPLOY.md`.

## 31. Tests und Qualität

- **Backend:** `MYSQL_HOST=… MYSQL_USER=… MYSQL_PASSWORD=… python tests/run_tests.py`. Jede Testdatei läuft in ihrem eigenen Prozess und ihrer eigenen Datenbank `relowisa_t_*`, die am Ende gelöscht wird; Abdeckung in `coverage/coverage.xml`, Minimum 75 %.
- **Integration:** Die Services starten in einem Prozess hinter dem echten Gateway (`tests/support/stack.py`), sodass jede Anfrage dasselbe Routing, dieselbe Signatur und denselben Zugriff durchläuft wie in der Produktion.
- **Regeln:** `tests/unit/test_code_rules.py` und `tests/unit/test_table_ownership.py`.
- **Frontend:** `npm ci && npm run coverage` (jsdom und c8, Minimum 25 %).
- **CI:** `.github/workflows/ci.yml` (Backend auf MySQL 8.4, Frontend, Ruff, Bandit, die sieben Services in Docker Compose und SonarCloud).

Details in `docs/tecnica/QUALIDADE.md`.

## 32. Fehlerbehebung

| Symptom | Ursache und Maßnahme |
|---|---|
| „Kein Zugriff“ | Das Konto ist in keiner erkannten Gruppe; Object ID der Gruppe prüfen und unter `/.auth/logout` abmelden |
| Neue Gruppe gibt keinen Zugriff | Die Object ID fehlt unter *Administration › Gruppen*; siehe *AD-Gruppen ohne Verknüpfung* |
| Seiten ohne Daten einer Abteilung | Der Gruppe fehlt die Abteilung, oder der Datensatz gehört zu einer anderen Abteilung (Abschnitt 2) |
| Leere BoM | Die fünf Pflichttabellen müssen geladen sein |
| Material ohne Nenngröße | Kein Arbeitsplan, oder weder es noch ein Vorfahr hat eine gültige Größe in der Beschreibung |
| Leerer Bedarf in einem Monat | Kein Bedarfselement in der ERP_MD04 in diesem Monat |
| Material ohne Maschine in der Verteilung | Keine Maschine nimmt Größe oder Unterkategorie an oder hat eine freie Vorrichtung; der Grund steht in der Zeile |
| Service startet nicht | `MYSQL_HOST` fehlt, oder Firewall oder TLS von MySQL lehnen die Verbindung ab; siehe Protokoll der Web App |
| „Service unavailable“ | Der Service der Seite ist ausgefallen; die anderen Seiten funktionieren weiter |
| Material fehlt in Berechnung, Fertigungsplan oder Zeitleiste | Die Regel für Fertigmaterial lässt es aus; prüfen unter *Administration › Fertigmaterial › Material prüfen* |
| TV-Anzeige zeigt *Keine Verbindung, neuer Versuch* | Der Fernseher hat kein Netz oder der Produktions-Service ist ausgefallen; die Zahlen bleiben stehen und die Anzeige kommt von selbst zurück |
| TV-Anzeige bleibt auf der Microsoft-Anmeldung stehen | Die Sitzung ist abgelaufen und die Anmeldung hat nach dem Konto gefragt; im Browser des Fernsehers erneut anmelden und *Angemeldet bleiben?* mit **Ja** beantworten |
| Parameter gespeichert, Seite unverändert | Die Änderung kommt innerhalb weniger Sekunden an; die Seite neu laden |
| *Es wurde nichts gespeichert. Korrigieren Sie die Felder unten.* unter Systemparameter | Ein Feld liegt außerhalb des Bereichs oder widerspricht einem anderen des Bereichs; die markierten Felder korrigieren und erneut speichern |
| Karussell fehlt in der Liste oder *Karussell nicht gefunden oder ausgeschaltet.* | Das Karussell ist unter *Administration › Kennzahlen-Karussells* nicht *Aktiv* |
| Folie mit *Für diese Folie gibt es noch keine Produktionsdaten* | Für Bereich, Zeitraum und Filter der Folie gibt es kein OEE-Blatt und keine Historie; die Zahlen erscheinen von selbst, sobald es sie gibt |

## 33. Technische Dokumentation

In `docs/tecnica/` (auf Portugiesisch): Anforderungen und User Stories (`REQUISITOS.md`), Architektur mit C4-Diagrammen (`ARQUITETURA.md`), Bereitstellung (`DEPLOY.md`), MySQL-Datenbank (`MYSQL.md`) sowie Qualität und Tests (`QUALIDADE.md`).
