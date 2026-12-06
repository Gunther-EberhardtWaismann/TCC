ROWS = (
    ("A person belongs to a group only through the security groups of the directory service. The cloud provider sign-in sends "
     "the Object ID of each AD group, and the group here with that Object ID gives the access. Nobody is added by hand.",
     "Uma pessoa pertence a um grupo só pelos grupos de segurança do directory service. O login do cloud provider envia o Object "
     "ID de cada grupo do AD, e o grupo daqui com esse Object ID dá o acesso. Ninguém é adicionado à mão.",
     "Una persona pertenece a un grupo solo por los grupos de seguridad del directory service. El inicio de sesión de "
     "cloud provider envía el Object ID de cada grupo del AD, y el grupo de aquí con ese Object ID da el acceso. Nadie se agrega "
     "a mano.",
     "Eine Person gehört einer Gruppe nur über die Sicherheitsgruppen des directory service an. Die cloud provider-Anmeldung "
     "sendet die Object ID jeder AD-Gruppe, und die Gruppe hier mit dieser Object ID gibt den Zugriff. Niemand wird "
     "von Hand hinzugefügt."),
    ("Object ID of the group in the directory service (optional)", "Object ID do grupo no directory service (opcional)",
     "Object ID del grupo en el directory service (opcional)", "Object ID der Gruppe im directory service (optional)"),
    ("Object ID of the group in the directory service", "Object ID do grupo no directory service",
     "Object ID del grupo en el directory service", "Object ID der Gruppe im directory service"),
    ("Copy the Object ID in the cloud provider portal: Example Identity Provider › Groups › the group › Overview › Object ID. You can "
     "also link it later, below, after a member of the AD group signs in.",
     "Copie o Object ID no portal do cloud provider: Example Identity Provider › Groups › o grupo › Overview › Object ID. Você também "
     "pode vincular depois, aqui embaixo, quando alguém do grupo do AD entrar.",
     "Copie el Object ID en el portal de cloud provider: Example Identity Provider › Groups › el grupo › Overview › Object ID. También "
     "puede vincularlo después, aquí abajo, cuando alguien del grupo del AD inicie sesión.",
     "Kopieren Sie die Object ID im cloud provider-Portal: Example Identity Provider › Groups › die Gruppe › Overview › Object ID. Sie "
     "können sie auch später unten verknüpfen, sobald sich ein Mitglied der AD-Gruppe anmeldet."),
    ("AD groups without a link", "Grupos do AD sem vínculo", "Grupos del AD sin vínculo", "AD-Gruppen ohne Verknüpfung"),
    ("Codes that came in someone's sign-in and belong to no group here. Choose the group and link it: whoever brought "
     "the code gets the access in up to 15 seconds, without signing in again.",
     "Códigos que vieram no login de alguém e não pertencem a nenhum grupo daqui. Escolha o grupo e vincule: quem "
     "trouxe o código ganha o acesso em até 15 segundos, sem entrar de novo.",
     "Códigos que llegaron en el inicio de sesión de alguien y no pertenecen a ningún grupo de aquí. Elija el grupo y "
     "vincúlelo: quien trajo el código obtiene el acceso en hasta 15 segundos, sin volver a iniciar sesión.",
     "Codes, die bei der Anmeldung von jemandem kamen und zu keiner Gruppe hier gehören. Wählen Sie die Gruppe und "
     "verknüpfen Sie sie: Wer den Code mitbrachte, erhält den Zugriff in höchstens 15 Sekunden, ohne neue Anmeldung."),
    ("Code of the AD group (Object ID)", "Código do grupo do AD (Object ID)", "Código del grupo del AD (Object ID)",
     "Code der AD-Gruppe (Object ID)"),
    ("Last seen", "Visto por último", "Visto por última vez", "Zuletzt gesehen"),
    ("Group that receives the AD group", "Grupo que recebe o grupo do AD", "Grupo que recibe el grupo del AD",
     "Gruppe, die die AD-Gruppe erhält"),
    ("Choose the group", "Escolha o grupo", "Elija el grupo", "Gruppe wählen"),
    ("Link to the group", "Vincular ao grupo", "Vincular al grupo", "Mit der Gruppe verknüpfen"),
    ("No AD group without a link: every group that came in the sign-ins belongs to a group here.",
     "Nenhum grupo do AD sem vínculo: todos os grupos que vieram nos logins pertencem a um grupo daqui.",
     "Ningún grupo del AD sin vínculo: todos los grupos que llegaron en los inicios de sesión pertenecen a un grupo de "
     "aquí.",
     "Keine AD-Gruppe ohne Verknüpfung: Jede Gruppe aus den Anmeldungen gehört zu einer Gruppe hier."),
    ("Web App setting", "Configuração do Web App", "Configuración del Web App", "Einstellung der Web App"),
    ("The cloud provider sign-in sends the Object ID of the group: paste it in the group or link it in AD groups without a link.",
     "O login do cloud provider envia o Object ID do grupo: cole no grupo ou vincule em Grupos do AD sem vínculo.",
     "El inicio de sesión de cloud provider envía el Object ID del grupo: péguelo en el grupo o vincúlelo en Grupos del AD sin "
     "vínculo.",
     "Die cloud provider-Anmeldung sendet die Object ID der Gruppe: Fügen Sie sie in der Gruppe ein oder verknüpfen Sie sie "
     "unter AD-Gruppen ohne Verknüpfung."),
    ("Without Object ID: not recognized at sign-in", "Sem Object ID: não reconhecido no login",
     "Sin Object ID: no reconocido al iniciar sesión", "Ohne Object ID: bei der Anmeldung nicht erkannt"),
    ("The cloud provider sign-in sends the Object ID of each AD group, not the name. Copy it in Example Identity Provider › Groups › "
     "the group › Overview › Object ID.",
     "O login do cloud provider envia o Object ID de cada grupo do AD, não o nome. Copie em Example Identity Provider › Groups › o "
     "grupo › Overview › Object ID.",
     "El inicio de sesión de cloud provider envía el Object ID de cada grupo del AD, no el nombre. Cópielo en Microsoft Entra "
     "ID › Groups › el grupo › Overview › Object ID.",
     "Die cloud provider-Anmeldung sendet die Object ID jeder AD-Gruppe, nicht den Namen. Kopieren Sie sie unter Microsoft "
     "Entra ID › Groups › die Gruppe › Overview › Object ID."),
    ("A built-in group can also take it from the Web App setting RELOWISA_GROUP_IDS.",
     "Um grupo interno também pode receber o código da configuração RELOWISA_GROUP_IDS do Web App.",
     "Un grupo interno también puede tomarlo de la configuración RELOWISA_GROUP_IDS del Web App.",
     "Eine integrierte Gruppe kann sie auch aus der Web-App-Einstellung RELOWISA_GROUP_IDS übernehmen."),
    ("Choose the code of the AD group.", "Escolha o código do grupo do AD.", "Elija el código del grupo del AD.",
     "Wählen Sie den Code der AD-Gruppe."),
    ("Choose the group that receives the AD group.", "Escolha o grupo que recebe o grupo do AD.",
     "Elija el grupo que recibe el grupo del AD.", "Wählen Sie die Gruppe, die die AD-Gruppe erhält."),
    ("The group {a} already has the Object ID {b}. To change it, open the group and edit the field.",
     "O grupo {a} já tem o Object ID {b}. Para trocar, abra o grupo e edite o campo.",
     "El grupo {a} ya tiene el Object ID {b}. Para cambiarlo, abra el grupo y edite el campo.",
     "Die Gruppe {a} hat bereits die Object ID {b}. Um sie zu ändern, öffnen Sie die Gruppe und bearbeiten Sie das "
     "Feld."),
)
