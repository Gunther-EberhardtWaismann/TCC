_ERRORS = (
    ("The file is not a SQLite database (.db).", "O arquivo não é um banco de dados SQLite (.db).",
     "El archivo no es una base de datos SQLite (.db).", "Die Datei ist keine SQLite-Datenbank (.db)."),
    ("The file is larger than {mb} MB: load one month per file.", "O arquivo tem mais de {mb} MB: carregue um mês por arquivo.",
     "El archivo supera los {mb} MB: cargue un mes por archivo.", "Die Datei ist größer als {mb} MB: einen Monat pro Datei laden."),
    ("The file is not a readable SQLite database ({a}).", "O arquivo não é um banco SQLite legível ({a}).",
     "El archivo no es una base de datos SQLite legible ({a}).", "Die Datei ist keine lesbare SQLite-Datenbank ({a})."),
    ("The SQLite file is damaged ({a}).", "O arquivo SQLite está corrompido ({a}).", "El archivo SQLite está dañado ({a}).",
     "Die SQLite-Datei ist beschädigt ({a})."),
    ("The file has no table oee_consolidado_unificado (columns MAE, Data, Hora, Tipo_PN, Qtd_Peca_Boa …).",
     "O arquivo não tem a tabela oee_consolidado_unificado (colunas MAE, Data, Hora, Tipo_PN, Qtd_Peca_Boa …).",
     "El archivo no tiene la tabla oee_consolidado_unificado (columnas MAE, Data, Hora, Tipo_PN, Qtd_Peca_Boa …).",
     "Die Datei hat keine Tabelle oee_consolidado_unificado (Spalten MAE, Data, Hora, Tipo_PN, Qtd_Peca_Boa …)."),
    ("The file has {a} rows; one month has far fewer: load one month per file.",
     "O arquivo tem {a} linhas; um mês tem bem menos: carregue um mês por arquivo.",
     "El archivo tiene {a} filas; un mes tiene muchas menos: cargue un mes por archivo.",
     "Die Datei hat {a} Zeilen; ein Monat hat weit weniger: einen Monat pro Datei laden."),
    ("The file has no rows with machine and date.", "O arquivo não tem linhas com máquina e data.",
     "El archivo no tiene filas con máquina y fecha.", "Die Datei hat keine Zeilen mit Maschine und Datum."),
    ("The file has rows of more than one month ({a}): load one .db per month.",
     "O arquivo tem linhas de mais de um mês ({a}): carregue um .db por mês.",
     "El archivo tiene filas de más de un mes ({a}): cargue un .db por mes.",
     "Die Datei enthält Zeilen aus mehr als einem Monat ({a}): einen .db je Monat laden."),
)

ROWS = (
    ("OEE history (consolidated .db)", "Histórico de OEE (.db consolidado)", "Histórico de OEE (.db consolidado)",
     "OEE-Historie (konsolidierte .db)"),
    ("Hourly OEE of the plant: one SQLite file (.db) per month, with the table oee_consolidado_unificado and the tables "
     "oee_consolidado_<machine> of the test benches and the assembly. Loading a month again deletes the previous load of that "
     "month and keeps the new one.",
     "OEE por hora da planta: um arquivo SQLite (.db) por mês, com a tabela oee_consolidado_unificado e as tabelas "
     "oee_consolidado_<máquina> das bancadas de teste e da montagem. Carregar um mês de novo apaga a carga anterior desse mês "
     "e mantém a nova.",
     "OEE por hora de la planta: un archivo SQLite (.db) por mes, con la tabla oee_consolidado_unificado y las tablas "
     "oee_consolidado_<máquina> de los bancos de prueba y del montaje. Cargar de nuevo un mes borra la carga anterior de ese "
     "mes y mantiene la nueva.",
     "Stündliche OEE des Werks: eine SQLite-Datei (.db) je Monat, mit der Tabelle oee_consolidado_unificado und den Tabellen "
     "oee_consolidado_<Maschine> der Prüfstände und der Montage. Wird ein Monat erneut geladen, wird der vorherige Import "
     "dieses Monats gelöscht und der neue behalten."),
    ("The only place where data files are loaded: Excel sheets, and the SQLite file (.db) of each month of the OEE history. "
     "One card per file, one file at a time: download the template of the card, fill it in and load it.",
     "O único lugar onde os arquivos de dados são carregados: planilhas Excel e o arquivo SQLite (.db) de cada mês do "
     "histórico de OEE. Um card por arquivo, um arquivo por vez: baixe o modelo do card, preencha e carregue.",
     "El único lugar donde se cargan los archivos de datos: hojas Excel y el archivo SQLite (.db) de cada mes del histórico "
     "de OEE. Una tarjeta por archivo, un archivo cada vez: descargue la plantilla de la tarjeta, rellénela y cárguela.",
     "Der einzige Ort, an dem Datendateien geladen werden: Excel-Tabellen und die SQLite-Datei (.db) jedes Monats der "
     "OEE-Historie. Eine Karte pro Datei, eine Datei auf einmal: Vorlage der Karte herunterladen, ausfüllen und laden."),
    ("Months loaded ({a})", "Meses carregados ({a})", "Meses cargados ({a})", "Geladene Monate ({a})"),
    ("{a} machines", "{a} máquinas", "{a} máquinas", "{a} Maschinen"),
    ("loaded before the .db files (Excel)", "carregado antes dos arquivos .db (Excel)", "cargado antes de los archivos .db (Excel)",
     "vor den .db-Dateien geladen (Excel)"),
    ("SQLite file (.db)", "Arquivo SQLite (.db)", "Archivo SQLite (.db)", "SQLite-Datei (.db)"),
    ("Please choose the SQLite file (.db) of the month.", "Escolha o arquivo SQLite (.db) do mês.",
     "Elija el archivo SQLite (.db) del mes.", "Bitte die SQLite-Datei (.db) des Monats wählen."),
    ("{f}: the OEE history is loaded from the SQLite file (.db) of the month.",
     "{f}: o histórico de OEE é carregado pelo arquivo SQLite (.db) do mês.",
     "{f}: el histórico de OEE se carga desde el archivo SQLite (.db) del mes.",
     "{f}: Die OEE-Historie wird aus der SQLite-Datei (.db) des Monats geladen."),
    ("Month {a}: {b} machines, {c} rows ({d}); {e} repeated rows and {g} rows without hour slot left out",
     "Mês {a}: {b} máquinas, {c} linhas ({d}); {e} linhas repetidas e {g} linhas sem faixa horária deixadas de fora",
     "Mes {a}: {b} máquinas, {c} filas ({d}); {e} filas repetidas y {g} filas sin franja horaria omitidas",
     "Monat {a}: {b} Maschinen, {c} Zeilen ({d}); {e} wiederholte Zeilen und {g} Zeilen ohne Stundenzeitraum ausgelassen"),
)
ROWS += _ERRORS + tuple(("{f}: " + en, "{f}: " + pt, "{f}: " + es, "{f}: " + de)
                        for en, pt, es, de in _ERRORS)
