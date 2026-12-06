ROWS = (
    ("Shift simulator", "Simulador de turnos", "Simulador de turnos", "Schichtsimulator"),
    ("Indicators · Shift simulator", "Indicadores · Simulador de turnos", "Indicadores · Simulador de turnos",
     "Kennzahlen · Schichtsimulator"),
    ("From the month", "Do mês", "Desde el mes", "Ab dem Monat"),
    ("To the month", "Até o mês", "Hasta el mes", "Bis zum Monat"),
    ("Without a choice: {a} to {b}, the {n} complete months before the current one.",
     "Sem escolha: {a} a {b}, os {n} meses completos antes do atual.",
     "Sin elección: {a} a {b}, los {n} meses completos antes del actual.",
     "Ohne Auswahl: {a} bis {b}, die {n} vollen Monate vor dem laufenden."),
    ("Without a choice: {a}, the last complete month.", "Sem escolha: {a}, o último mês completo.",
     "Sin elección: {a}, el último mes completo.", "Ohne Auswahl: {a}, der letzte volle Monat."),
    ("Who absorbs", "Quem absorve", "Quién absorbe", "Wer übernimmt"),
    ("Other machines of the process", "Outras máquinas do processo", "Otras máquinas del proceso",
     "Andere Maschinen des Prozesses"),
    ("Every shift of the process", "Todos os turnos do processo", "Todos los turnos del proceso",
     "Alle Schichten des Prozesses"),
    ("OEE limit (%)", "OEE limite (%)", "OEE límite (%)", "OEE-Grenze (%)"),
    ("OEE limit", "OEE limite", "OEE límite", "OEE-Grenze"),
    ("Empty: {a}, or the OEE goal of the machine when it is higher.",
     "Vazio: {a}, ou o OEE meta da máquina quando ele for maior.",
     "Vacío: {a}, o el OEE objetivo de la máquina cuando sea mayor.",
     "Leer: {a} oder das OEE-Ziel der Maschine, wenn es höher ist."),
    ("Clear the simulation", "Limpar a simulação", "Borrar la simulación", "Simulation zurücksetzen"),
    ("Tick the shifts to remove in Remove shift and, to choose who takes over their pieces, the shifts in Receives "
     "pieces. The pieces of a removed shift go to the shifts ticked in Receives pieces of the same process or, without "
     "a tick, to the other shifts of the process given by Who absorbs, each one in proportion to its slack: what it can "
     "still make up to its OEE limit in the days and hours it already worked. What does not fit is the shortfall. A part with a cycle time per MAE "
     "only goes to those MAEs, and its pieces are converted by the cycle time of the MAE that receives them.",
     "Marque os turnos a retirar em Retirar turno e, para escolher quem assume as peças deles, os turnos em Recebe "
     "peças. As peças de um turno retirado vão para os turnos marcados em Recebe peças do mesmo processo ou, sem "
     "marcação, para os outros turnos do processo definidos em Quem absorve, cada um na proporção da sua folga: o que "
     "ele ainda consegue fazer até o OEE limite nos dias e horas em que já trabalhou. O que não couber é o déficit. Uma peça com tempo de "
     "ciclo por MAE só vai para essas MAEs, e as peças são convertidas pelo tempo de ciclo da MAE que as recebe.",
     "Marque los turnos a quitar en Quitar turno y, para elegir quién asume sus piezas, los turnos en Recibe piezas. "
     "Las piezas de un turno quitado van a los turnos marcados en Recibe piezas del mismo proceso o, sin marca, a los "
     "otros turnos del proceso definidos en Quién absorbe, cada uno en proporción a su holgura: lo que todavía puede "
     "hacer hasta su OEE límite en los días y horas que ya trabajó. Lo que no cabe es el déficit. Una pieza con tiempo de ciclo por MAE solo "
     "va a esas MAE, y sus piezas se convierten por el tiempo de ciclo de la MAE que las recibe.",
     "Markieren Sie unter „Schicht entfernen“ die Schichten, die wegfallen sollen, und, wenn Sie selbst wählen "
     "möchten, wer deren Teile übernimmt, unter „Erhält Teile“ die übernehmenden Schichten. Die Teile einer entfernten "
     "Schicht gehen an die unter „Erhält Teile“ markierten Schichten desselben Prozesses oder, ohne Markierung, an die "
     "anderen Schichten des Prozesses gemäß „Wer übernimmt“, jede im Verhältnis zu ihrer Reserve: was sie bis zu ihrer "
     "OEE-Grenze in den Tagen und Stunden, die sie schon gearbeitet hat, noch schaffen kann. Was nicht hineinpasst, ist "
     "die Fehlmenge. Ein Teil mit Zykluszeit je MAE geht nur an diese MAEs, und seine Stückzahl wird mit der "
     "Zykluszeit der aufnehmenden MAE umgerechnet."),
    ("The capacity is what each shift makes at its OEE limit in those hours. The goal comes from Piece goals and the "
     "demand from the monthly demand of the SAP requirements of the parts made in the process. Pieces, goals and OEE "
     "of different processes are not added up.",
     "A capacidade é o que cada turno faz no seu OEE limite nessas horas. A meta vem de Metas de peças e a demanda, da "
     "demanda mensal das necessidades do SAP das peças feitas no processo. Peças, metas e OEE de processos diferentes "
     "não são somados.",
     "La capacidad es lo que cada turno hace con su OEE límite en esas horas. El objetivo viene de Objetivos de piezas "
     "y la demanda, de la demanda mensual de las necesidades de SAP de las piezas hechas en el proceso. Piezas, "
     "objetivos y OEE de procesos diferentes no se suman.",
     "Die Kapazität ist das, was jede Schicht bei ihrer OEE-Grenze in diesen Stunden schafft. Das Ziel kommt aus den "
     "Stückzahlzielen und der Bedarf aus dem Monatsbedarf der SAP-Bedarfe der im Prozess gefertigten Teile. Teile, "
     "Ziele und OEE verschiedener Prozesse werden nicht addiert."),
    ("Shifts removed in the simulation:", "Turnos retirados na simulação:", "Turnos quitados en la simulación:",
     "In der Simulation entfernte Schichten:"),
    ("1 day", "1 dia", "1 día", "1 Tag"),
    ("{n} days", "{n} dias", "{n} días", "{n} Tage"),
    ("Good pieces per day", "Peças boas por dia", "Piezas buenas por día", "Gutteile pro Tag"),
    ("Slack per day", "Folga por dia", "Holgura por día", "Reserve pro Tag"),
    ("Remove shift", "Retirar turno", "Quitar turno", "Schicht entfernen"),
    ("Remove this shift", "Retirar este turno", "Quitar este turno", "Diese Schicht entfernen"),
    ("Receives pieces", "Recebe peças", "Recibe piezas", "Erhält Teile"),
    ("Choose this shift to absorb", "Escolher este turno para absorver", "Elegir este turno para absorber",
     "Diese Schicht zum Übernehmen wählen"),
    ("Shifts chosen to absorb:", "Turnos escolhidos para absorver:", "Turnos elegidos para absorber:",
     "Zum Übernehmen gewählte Schichten:"),
    ("Not ticked", "Não marcado", "No marcado", "Nicht markiert"),
    ("Used in the processes without a shift ticked in Receives pieces.",
     "Vale nos processos sem turno marcado em Recebe peças.",
     "Vale en los procesos sin turno marcado en Recibe piezas.",
     "Gilt in Prozessen ohne eine unter „Erhält Teile“ markierte Schicht."),
    ("Change per day", "Mudança por dia", "Cambio por día", "Änderung pro Tag"),
    ("OEE needed", "OEE necessário", "OEE necesario", "Benötigte OEE"),
    ("Situation", "Situação", "Situación", "Status"),
    ("OEE of the process", "OEE do processo", "OEE del proceso", "OEE des Prozesses"),
    ("Goal per day", "Meta por dia", "Objetivo por día", "Ziel pro Tag"),
    ("Demand per day (SAP)", "Demanda por dia (SAP)", "Demanda por día (SAP)", "Bedarf pro Tag (SAP)"),
    ("Capacity per day", "Capacidade por dia", "Capacidad por día", "Kapazität pro Tag"),
    ("Pieces to move per day", "Peças a redistribuir por dia", "Piezas a redistribuir por día",
     "Umzuverteilende Teile pro Tag"),
    ("Absorbed per day", "Absorvidas por dia", "Absorbidas por día", "Übernommen pro Tag"),
    ("Shortfall per day", "Déficit por dia", "Déficit por día", "Fehlmenge pro Tag"),
    ("OEE of the shifts that absorb", "OEE dos turnos que absorvem", "OEE de los turnos que absorben",
     "OEE der übernehmenden Schichten"),
    ("Average per production day", "Média por dia produtivo", "Media por día productivo",
     "Durchschnitt pro Produktionstag"),
    ("All machines and shifts of the process", "Todas as máquinas e turnos do processo",
     "Todas las máquinas y turnos del proceso", "Alle Maschinen und Schichten des Prozesses"),
    ("No goal in the period", "Sem meta no período", "Sin objetivo en el período", "Kein Ziel im Zeitraum"),
    ("Capacity covers {a} of the goal", "A capacidade cobre {a} da meta", "La capacidad cubre {a} del objetivo",
     "Die Kapazität deckt {a} des Ziels"),
    ("Capacity covers {a} of the demand", "A capacidade cobre {a} da demanda", "La capacidad cubre {a} de la demanda",
     "Die Kapazität deckt {a} des Bedarfs"),
    ("No SAP demand in the period", "Sem demanda do SAP no período", "Sin demanda de SAP en el período",
     "Kein SAP-Bedarf im Zeitraum"),
    ("No SAP demand for the parts of this process", "Sem demanda do SAP para as peças deste processo",
     "Sin demanda de SAP para las piezas de este proceso", "Kein SAP-Bedarf für die Teile dieses Prozesses"),
    ("At the OEE limit, in the hours already worked", "No OEE limite, nas horas já trabalhadas",
     "Con el OEE límite, en las horas ya trabajadas", "Bei der OEE-Grenze, in den schon gearbeiteten Stunden"),
    ("1 shift removed", "1 turno retirado", "1 turno quitado", "1 Schicht entfernt"),
    ("{n} shifts removed", "{n} turnos retirados", "{n} turnos quitados", "{n} Schichten entfernt"),
    ("{a} of the pieces", "{a} das peças", "{a} de las piezas", "{a} der Teile"),
    ("Everything is absorbed", "Tudo é absorvido", "Todo se absorbe", "Alles wird übernommen"),
    ("≈ {n} shifts of production per day", "≈ {n} turnos de produção por dia", "≈ {n} turnos de producción por día",
     "≈ {n} Produktionsschichten pro Tag"),
    ("To absorb everything: {a}", "Para absorver tudo: {a}", "Para absorber todo: {a}", "Um alles zu übernehmen: {a}"),
    ("No shift can absorb", "Nenhum turno pode absorver", "Ningún turno puede absorber", "Keine Schicht kann übernehmen"),
    ("1 production day", "1 dia produtivo", "1 día productivo", "1 Produktionstag"),
    ("{n} production days", "{n} dias produtivos", "{n} días productivos", "{n} Produktionstage"),
    ("Removed", "Retirado", "Quitado", "Entfernt"),
    ("Absorbs", "Absorve", "Absorbe", "Übernimmt"),
    ("At the limit", "No limite", "En el límite", "An der Grenze"),
    ("No slack", "Sem folga", "Sin holgura", "Keine Reserve"),
    ("No cycle time", "Sem tempo de ciclo", "Sin tiempo de ciclo", "Ohne Zykluszeit"),
    ("Same machine", "Mesma máquina", "Misma máquina", "Gleiche Maschine"),
    ("Absorbed", "Absorvido", "Absorbido", "Übernommen"),
    ("Pieces per day", "Peças por dia", "Piezas por día", "Teile pro Tag"),
    ("Months read by the shift simulator and the OEE up to which a shift absorbs the pieces of a removed shift.",
     "Meses lidos pelo simulador de turnos e o OEE até o qual um turno absorve as peças de um turno retirado.",
     "Meses leídos por el simulador de turnos y el OEE hasta el cual un turno absorbe las piezas de un turno quitado.",
     "Vom Schichtsimulator gelesene Monate und die OEE, bis zu der eine Schicht die Teile einer entfernten Schicht "
     "übernimmt."),
    ("Months of history of the simulator", "Meses de histórico do simulador", "Meses de historial del simulador",
     "Monate Verlauf des Simulators"),
    ("Complete months before the current one that the simulator reads when no month is chosen.",
     "Meses completos antes do atual que o simulador lê quando nenhum mês é escolhido.",
     "Meses completos antes del actual que el simulador lee cuando no se elige ningún mes.",
     "Volle Monate vor dem laufenden, die der Simulator liest, wenn kein Monat gewählt ist."),
    ("OEE up to which a shift absorbs pieces", "OEE até o qual um turno absorve peças",
     "OEE hasta el cual un turno absorbe piezas", "OEE, bis zu der eine Schicht Teile übernimmt"),
    ("A shift takes pieces of a removed shift up to this OEE, or up to the OEE goal of its machine when the goal is "
     "higher.",
     "Um turno recebe peças de um turno retirado até este OEE, ou até o OEE meta da máquina quando a meta for maior.",
     "Un turno recibe piezas de un turno quitado hasta este OEE, o hasta el OEE objetivo de su máquina cuando el "
     "objetivo sea mayor.",
     "Eine Schicht übernimmt Teile einer entfernten Schicht bis zu dieser OEE oder bis zum OEE-Ziel ihrer Maschine, "
     "wenn das Ziel höher ist."),
)
