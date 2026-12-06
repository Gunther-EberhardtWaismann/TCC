ROWS = (
    ("Execution log of the platform, kept in the database for {a} days (Settings), without the name of the person. New "
     "lines appear by themselves.",
     "Log de execução da plataforma, guardado no banco por {a} dias (Configurações), sem o nome da pessoa. As linhas "
     "novas aparecem sozinhas.",
     "Registro de ejecución de la plataforma, guardado en la base de datos {a} días (Ajustes), sin el nombre de la "
     "persona. Las líneas nuevas aparecen solas.",
     "Ausführungsprotokoll der Plattform, {a} Tage in der Datenbank gespeichert (Einstellungen), ohne den Namen der "
     "Person. Neue Zeilen erscheinen von selbst."),
    ("What was changed and when. The platform keeps no personal data: no name, sign-in, e-mail or IP address.",
     "O que foi alterado e quando. A plataforma não guarda dados pessoais: nenhum nome, login, e-mail ou endereço IP.",
     "Qué se cambió y cuándo. La plataforma no guarda datos personales: ningún nombre, inicio de sesión, correo "
     "electrónico ni dirección IP.",
     "Was wann geändert wurde. Die Plattform speichert keine personenbezogenen Daten: keinen Namen, keine Anmeldung, "
     "keine E-Mail und keine IP-Adresse."),
    ("The audit log (method, address and result of every change, refusal and download; no name, no sign-in, no IP "
     "address and no form content) is erased after",
     "O log de auditoria (método, endereço e resultado de cada alteração, recusa e download; sem nome, sem login, sem "
     "endereço IP e sem conteúdo de formulários) é apagado após",
     "El registro de auditoría (método, dirección y resultado de cada cambio, rechazo y descarga; sin nombre, sin "
     "inicio de sesión, sin dirección IP y sin contenido de formularios) se borra tras",
     "Das Audit-Log (Methode, Adresse und Ergebnis jeder Änderung, Ablehnung und jedes Downloads; kein Name, keine "
     "Anmeldung, keine IP-Adresse und kein Formularinhalt) wird gelöscht nach"),
    ("months, the execution log of the terminal after", "meses, o log de execução do terminal após",
     "meses, el registro de ejecución del terminal tras", "Monaten, das Ausführungsprotokoll des Terminals nach"),
    ("days. The job runs once a day; you can run it now.", "dias. A rotina roda uma vez por dia; você pode executá-la agora.",
     "días. La rutina se ejecuta una vez al día; puede ejecutarla ahora.",
     "Tagen. Der Job läuft einmal täglich; Sie können ihn jetzt ausführen."),
    ("The periods are set on Administration › Settings (or with the application setting RELOWISA_AUDIT_MONTHS). Stored "
     "audit rows: {a}.",
     "Os prazos são definidos em Administração › Configurações (ou pela configuração RELOWISA_AUDIT_MONTHS). Linhas de "
     "auditoria guardadas: {a}.",
     "Los plazos se definen en Administración › Ajustes (o con el ajuste RELOWISA_AUDIT_MONTHS). Filas de auditoría "
     "guardadas: {a}.",
     "Die Fristen werden unter Administration › Einstellungen festgelegt (oder mit der Einstellung "
     "RELOWISA_AUDIT_MONTHS). Gespeicherte Audit-Zeilen: {a}."),
    ("Limit the values a group may use in a filter field, on every screen or on one screen. The pages and the lists show "
     "only those values (also in the Excel exports), and the filter can be hidden. Without a restriction everybody uses "
     "every value. Between groups the values add up.",
     "Limite os valores que um grupo pode usar num campo de filtro, em todas as telas ou numa tela. As páginas e listas "
     "mostram só esses valores (também nas exportações Excel) e o filtro pode ser ocultado. Sem restrição todos usam "
     "todos os valores. Entre grupos os valores se somam.",
     "Limite los valores que un grupo puede usar en un campo de filtro, en todas las pantallas o en una. Las páginas y "
     "las listas muestran solo esos valores (también en las exportaciones a Excel) y el filtro se puede ocultar. Sin "
     "restricción todos usan todos los valores. Entre grupos los valores se suman.",
     "Begrenzen Sie die Werte, die eine Gruppe in einem Filterfeld verwenden darf, auf allen Seiten oder auf einer "
     "Seite. Seiten und Listen zeigen nur diese Werte (auch in den Excel-Exporten), und der Filter kann ausgeblendet "
     "werden. Ohne Einschränkung nutzt jeder alle Werte. Zwischen Gruppen addieren sich die Werte."),
    ("No value chosen = every value may be used (useful to only hide the filter).",
     "Nenhum valor escolhido = todos os valores podem ser usados (útil para só ocultar o filtro).",
     "Ningún valor elegido = se pueden usar todos los valores (útil para solo ocultar el filtro).",
     "Kein Wert gewählt = alle Werte dürfen verwendet werden (nützlich, um den Filter nur auszublenden)."),
    ("Codes that came in a sign-in and belong to no group here. Choose the group and link it: the members of the AD "
     "group get the access in up to 15 seconds, without signing in again. Only the code and the last day are kept, "
     "never who signed in.",
     "Códigos que vieram num login e não pertencem a nenhum grupo daqui. Escolha o grupo e vincule: os membros do grupo "
     "do AD ganham o acesso em até 15 segundos, sem entrar de novo. Só o código e o último dia são guardados, nunca quem "
     "entrou.",
     "Códigos que llegaron en un inicio de sesión y no pertenecen a ningún grupo de aquí. Elija el grupo y vincúlelo: "
     "los miembros del grupo del AD obtienen el acceso en hasta 15 segundos, sin volver a iniciar sesión. Solo se guardan "
     "el código y el último día, nunca quién inició sesión.",
     "Codes, die bei einer Anmeldung kamen und zu keiner Gruppe hier gehören. Wählen Sie die Gruppe und verknüpfen Sie "
     "sie: Die Mitglieder der AD-Gruppe erhalten den Zugriff in höchstens 15 Sekunden, ohne neue Anmeldung. Gespeichert "
     "werden nur der Code und der letzte Tag, nie wer sich angemeldet hat."),
    ("Last sign-in", "Último acesso", "Último acceso", "Letzte Anmeldung"),
    ("Put materials, machines, loops and areas in a plant, one by one or everything the filter finds.",
     "Coloque materiais, máquinas, loops e áreas numa planta, um a um ou tudo o que o filtro encontrar.",
     "Ponga materiales, máquinas, loops y áreas en una planta, uno a uno o todo lo que encuentre el filtro.",
     "Ordnen Sie Materialien, Maschinen, Loops und Bereiche einem Werk zu, einzeln oder alles, was der Filter findet."),
    ("Groups, screen access, filters per field and plants of the platform. Access comes only from the groups of the "
     "directory service: the platform keeps no personal data.",
     "Grupos, acesso às telas, filtros por campo e plantas da plataforma. O acesso vem só dos grupos do Active "
     "Directory: a plataforma não guarda dados pessoais.",
     "Grupos, acceso a las pantallas, filtros por campo y plantas de la plataforma. El acceso viene solo de los grupos "
     "del directory service: la plataforma no guarda datos personales.",
     "Gruppen, Seitenzugriff, Filter je Feld und Werke der Plattform. Der Zugriff kommt nur aus den Gruppen des Active "
     "Directory: Die Plattform speichert keine personenbezogenen Daten."),
    ("Materials, machines, loops and areas belong to one plant. Groups see only the plants given to them (none given: "
     "every plant).",
     "Materiais, máquinas, loops e áreas pertencem a uma planta. Os grupos veem só as plantas dadas a eles (nenhuma "
     "dada: todas as plantas).",
     "Materiales, máquinas, loops y áreas pertenecen a una planta. Los grupos ven solo las plantas que se les asignan "
     "(ninguna asignada: todas las plantas).",
     "Materialien, Maschinen, Loops und Bereiche gehören zu einem Werk. Gruppen sehen nur die ihnen zugeordneten Werke "
     "(keines zugeordnet: alle Werke)."),
    ("For every screen and group: no access (hidden from the menu and refused), view (read only) or edit. Standard rules "
     "= what the platform does without a grant: everybody reads, the managers change the data of their families, the "
     "administrators everything. Between several groups the highest level wins.",
     "Para cada tela e grupo: sem acesso (oculta no menu e recusada), ver (só leitura) ou editar. Regras padrão = o que "
     "a plataforma faz sem permissão: todos leem, os gestores alteram os dados das suas famílias, os administradores "
     "tudo. Entre vários grupos vale o nível mais alto.",
     "Para cada pantalla y grupo: sin acceso (oculta en el menú y rechazada), ver (solo lectura) o editar. Reglas "
     "estándar = lo que hace la plataforma sin permiso: todos leen, los responsables cambian los datos de sus familias, "
     "los administradores todo. Entre varios grupos gana el nivel más alto.",
     "Für jede Seite und Gruppe: kein Zugriff (im Menü ausgeblendet und abgelehnt), ansehen (nur lesen) oder "
     "bearbeiten. Standardregeln = was die Plattform ohne Freigabe tut: alle lesen, die Verantwortlichen ändern die "
     "Daten ihrer Familien, die Administratoren alles. Bei mehreren Gruppen gilt die höchste Stufe."),
    ("Everything recorded for the plant (imports, audit, OEE sheets, parameters, calculations) is written in its local "
     "time, not in the time of the server. Without a zone: America/Sao_Paulo.",
     "Tudo o que é registrado para a planta (importações, auditoria, folhas de OEE, parâmetros, cálculos) é gravado no "
     "horário local dela, não no horário do servidor. Sem fuso: America/Sao_Paulo.",
     "Todo lo que se registra para la planta (importaciones, auditoría, hojas de OEE, parámetros, cálculos) se guarda en "
     "su hora local, no en la hora del servidor. Sin huso: America/Sao_Paulo.",
     "Alles, was für das Werk erfasst wird (Importe, Audit, OEE-Blätter, Parameter, Berechnungen), wird in seiner "
     "Ortszeit gespeichert, nicht in der Zeit des Servers. Ohne Zeitzone: America/Sao_Paulo."),
    ("Simulate a group", "Simular um grupo", "Simular un grupo", "Gruppe simulieren"),
    ("See the platform exactly as the members of a group see it: menu, pages, greyed-out buttons, filters and plants. "
     "Nothing can be changed during the simulation; a bar at the top stops it.",
     "Veja a plataforma exatamente como os membros de um grupo a veem: menu, páginas, botões desativados, filtros e "
     "plantas. Nada pode ser alterado durante a simulação; uma barra no topo a encerra.",
     "Vea la plataforma exactamente como la ven los miembros de un grupo: menú, páginas, botones desactivados, filtros "
     "y plantas. Durante la simulación no se puede cambiar nada; una barra arriba la termina.",
     "Sehen Sie die Plattform genau so, wie die Mitglieder einer Gruppe sie sehen: Menü, Seiten, ausgegraute "
     "Schaltflächen, Filter und Werke. Während der Simulation kann nichts geändert werden; eine Leiste oben beendet sie."),
    ("Access given by your groups", "Acesso dado pelos seus grupos", "Acceso dado por sus grupos",
     "Zugriff durch Ihre Gruppen"),
    ("The platform does not keep your name, sign-in or e-mail: only the groups of the directory service decide what you "
     "can do.",
     "A plataforma não guarda seu nome, login ou e-mail: só os grupos do directory service decidem o que você pode fazer.",
     "La plataforma no guarda su nombre, inicio de sesión ni correo electrónico: solo los grupos del directory service "
     "deciden lo que puede hacer.",
     "Die Plattform speichert weder Ihren Namen noch Ihre Anmeldung oder E-Mail: Nur die Gruppen des directory service "
     "entscheiden, was Sie tun dürfen."),
    ("Manages everything of the cylinders: areas, cylinder loops, materials and ramps.",
     "Gerencia tudo dos cilindros: áreas, loops de cilindros, materiais e rampas.",
     "Gestiona todo lo de los cilindros: áreas, loops de cilindros, materiales y rampas.",
     "Verwaltet alles der Zylinder: Bereiche, Zylinder-Loops, Materialien und Rampen."),
    ("Create areas and assign the machines.", "Criar áreas e atribuir as máquinas.", "Crear áreas y asignar las máquinas.",
     "Bereiche anlegen und die Maschinen zuordnen."),
    ("The manager assigns the machines to the area.", "O gestor atribui as máquinas à área.",
     "El responsable asigna las máquinas al área.", "Der Verantwortliche ordnet dem Bereich die Maschinen zu."),
    ("The process and the product line (PDCL) under which each machine counts in the production indicators. Automatic: "
     "the area of the machine (Shop floor › Areas) or, for the loaded OEE history, the file. A process chosen here wins "
     "over both, in every month already loaded and in the next ones, also for a machine that is not registered on the "
     "platform.",
     "O processo e a linha de produto (PDCL) em que cada máquina entra nos indicadores de produção. Automático: a área "
     "da máquina (Chão de fábrica › Áreas) ou, no histórico de OEE carregado, o arquivo. Um processo escolhido aqui vale "
     "mais que os dois, em todos os meses já carregados e nos próximos, também para uma máquina que não está cadastrada "
     "na plataforma.",
     "El proceso y la línea de producto (PDCL) en que cada máquina entra en los indicadores de producción. Automático: "
     "el área de la máquina (Piso de producción › Áreas) o, en el histórico de OEE cargado, el archivo. Un proceso "
     "elegido aquí prevalece sobre ambos, en todos los meses ya cargados y en los próximos, también para una máquina que "
     "no está registrada en la plataforma.",
     "Der Prozess und die Produktlinie (PDCL), unter denen jede Maschine in den Produktionskennzahlen zählt. "
     "Automatisch: der Bereich der Maschine (Fertigung › Bereiche) oder, in der geladenen OEE-Historie, die Datei. Ein "
     "hier gewählter Prozess hat Vorrang vor beiden, in allen bereits geladenen Monaten und in den nächsten, auch für "
     "eine Maschine, die nicht in der Plattform angelegt ist."),
    ("Only the machines whose choice changed are saved. A new process is created as an area on Areas.",
     "Só as máquinas cuja escolha mudou são gravadas. Um processo novo é criado como área em Áreas.",
     "Solo se guardan las máquinas cuya elección cambió. Un proceso nuevo se crea como área en Áreas.",
     "Nur die Maschinen, deren Auswahl sich geändert hat, werden gespeichert. Ein neuer Prozess wird als Bereich unter "
     "Bereiche angelegt."),
    ("An area groups machines (for example a process). The OEE sheet takes its process from here. No people are "
     "registered: the platform keeps no personal data.",
     "Uma área agrupa máquinas (por exemplo, um processo). A folha de OEE pega o processo daqui. Nenhuma pessoa é "
     "cadastrada: a plataforma não guarda dados pessoais.",
     "Un área agrupa máquinas (por ejemplo, un proceso). La hoja de OEE toma el proceso de aquí. No se registra a "
     "ninguna persona: la plataforma no guarda datos personales.",
     "Ein Bereich fasst Maschinen zusammen (z. B. einen Prozess). Das OEE-Blatt übernimmt den Prozess von hier. Es "
     "werden keine Personen erfasst: Die Plattform speichert keine personenbezogenen Daten."),
    ("No areas yet. Create the first one above, then assign the machines.",
     "Ainda não há áreas. Crie a primeira acima e depois atribua as máquinas.",
     "Aún no hay áreas. Cree la primera arriba y luego asigne las máquinas.",
     "Noch keine Bereiche. Legen Sie oben den ersten an und ordnen Sie dann die Maschinen zu."),
    ("This machine is not in any area, so the process cannot be filled automatically.",
     "Esta máquina não está em nenhuma área, então o processo não pode ser preenchido automaticamente.",
     "Esta máquina no está en ningún área, por lo que el proceso no se puede completar automáticamente.",
     "Diese Maschine gehört zu keinem Bereich, daher kann der Prozess nicht automatisch gefüllt werden."),
    ("Staffing and notes", "Efetivo e observações", "Dotación y notas", "Besetzung und Notizen"),
    ("Only the number of people per role, no names", "Só a quantidade de pessoas por cargo, sem nomes",
     "Solo la cantidad de personas por función, sin nombres", "Nur die Anzahl der Personen je Rolle, keine Namen"),
    ("Areas saved.", "Áreas salvas.", "Áreas guardadas.", "Bereiche gespeichert."),
    ("Move the materials, machines, loops and areas of this plant to another plant first.",
     "Mova antes os materiais, máquinas, loops e áreas desta planta para outra planta.",
     "Mueva antes los materiales, máquinas, loops y áreas de esta planta a otra planta.",
     "Verschieben Sie zuerst die Materialien, Maschinen, Loops und Bereiche dieses Werks in ein anderes Werk."),
    ("Choose a group.", "Escolha um grupo.", "Elija un grupo.", "Wählen Sie eine Gruppe."),
    ("Identity and access", "Identidade e acesso", "Identidad y acceso", "Identität und Zugriff"),
    ("Activity and audit", "Atividade e auditoria", "Actividad y auditoría", "Aktivität und Audit"),
    ("Slot min", "Min do slot", "Min del slot", "Slot-Min."),
    ("Setup min", "Min de setup", "Min de preparación", "Rüsten Min."),
    ("Programmed reason", "Motivo programado", "Motivo programado", "Grund geplant"),
    ("Setup reason", "Motivo do setup", "Motivo de la preparación", "Grund Rüsten"),
    ("Technical reason", "Motivo técnico", "Motivo técnico", "Grund technisch"),
    ("Organizational reason", "Motivo organizacional", "Motivo organizativo", "Grund organisatorisch"),
)
