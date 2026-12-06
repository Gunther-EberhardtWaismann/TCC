ROWS = (
    ("Material without kanban cards in the month: minimum and maximum estimated from its demand, backlog + {months} "
     "months from the current one. The average of a month (that total ÷ {count}) ÷ {days} working days × {low} days is "
     "the minimum and × {high} days the maximum, both rounded up to an even number (marked ≈ in the table). A material "
     "with less than {share} % of that demand of its page stays Exotic. The filters do not change the estimate.",
     "Material sem cartões de kanban no mês: mínimo e máximo estimados pela demanda dele, backlog + {months} meses a "
     "partir do atual. A média de um mês (esse total ÷ {count}) ÷ {days} dias úteis × {low} dias é o mínimo e × {high} "
     "dias o máximo, os dois arredondados para cima até um número par (marcados com ≈ na tabela). Um material com menos "
     "de {share} % dessa demanda da sua página continua Exótico. Os filtros não mudam a estimativa.",
     "Material sin tarjetas de kanban en el mes: mínimo y máximo estimados por su demanda, backlog + {months} meses a "
     "partir del actual. La media de un mes (ese total ÷ {count}) ÷ {days} días hábiles × {low} días es el mínimo y × "
     "{high} días el máximo, ambos redondeados hacia arriba a un número par (marcados con ≈ en la tabla). Un material "
     "con menos del {share} % de esa demanda de su página sigue Exótico. Los filtros no cambian la estimación.",
     "Material ohne Kanbankarten im Monat: Minimum und Maximum aus seinem Bedarf geschätzt, Rückstand + {months} Monate "
     "ab dem laufenden. Der Durchschnitt eines Monats (diese Summe ÷ {count}) ÷ {days} Arbeitstage × {low} Tage ist das "
     "Minimum und × {high} Tage das Maximum, beide auf eine gerade Zahl aufgerundet (in der Tabelle mit ≈ markiert). Ein "
     "Material mit weniger als {share} % dieses Bedarfs seiner Seite bleibt Exot. Die Filter ändern die Schätzung "
     "nicht."),
    ("No minimum and maximum: no kanban cards in the month and less than {share} % of the demand of the page (backlog + "
     "{months} months from the current one).",
     "Sem mínimo e máximo: sem cartões de kanban no mês e menos de {share} % da demanda da página (backlog + {months} "
     "meses a partir do atual).",
     "Sin mínimo y máximo: sin tarjetas de kanban en el mes y menos del {share} % de la demanda de la página (backlog + "
     "{months} meses a partir del actual).",
     "Kein Minimum und Maximum: keine Kanbankarten im Monat und weniger als {share} % des Bedarfs der Seite (Rückstand + "
     "{months} Monate ab dem laufenden)."),
    ("No kanban cards in the month: the average of a month ÷ {days} working days × {low} days is the minimum and × "
     "{high} days the maximum, rounded up to an even number.",
     "Sem cartões de kanban no mês: a média de um mês ÷ {days} dias úteis × {low} dias é o mínimo e × {high} dias o "
     "máximo, arredondados para cima até um número par.",
     "Sin tarjetas de kanban en el mes: la media de un mes ÷ {days} días hábiles × {low} días es el mínimo y × {high} "
     "días el máximo, redondeados hacia arriba a un número par.",
     "Keine Kanbankarten im Monat: der Durchschnitt eines Monats ÷ {days} Arbeitstage × {low} Tage ist das Minimum und × "
     "{high} Tage das Maximum, auf eine gerade Zahl aufgerundet."),
    ("Materials without kanban cards in the month whose minimum and maximum come from their demand (backlog + {months} "
     "months from the current one); less than {share} % of the demand of the page stays Exotic.",
     "Materiais sem cartões de kanban no mês cujo mínimo e máximo vêm da demanda (backlog + {months} meses a partir do "
     "atual); com menos de {share} % da demanda da página o material continua Exótico.",
     "Materiales sin tarjetas de kanban en el mes cuyo mínimo y máximo salen de su demanda (backlog + {months} meses a "
     "partir del actual); con menos del {share} % de la demanda de la página el material sigue Exótico.",
     "Materialien ohne Kanbankarten im Monat, deren Minimum und Maximum aus ihrem Bedarf kommen (Rückstand + {months} "
     "Monate ab dem laufenden); unter {share} % des Bedarfs der Seite bleibt das Material Exot."),
    ("Backlog + {months} months from the current one", "Backlog + {months} meses a partir do atual",
     "Backlog + {months} meses a partir del actual", "Rückstand + {months} Monate ab dem laufenden"),
    ("Raw material stock in {raw} (blocked stock Q, S and R does not count).",
     "Estoque de matéria-prima no {raw} (estoque bloqueado Q, S e R não conta).",
     "Stock de materia prima en {raw} (el stock bloqueado Q, S y R no cuenta).",
     "Rohmaterialbestand in {raw} (gesperrter Bestand Q, S und R zählt nicht)."),
    ("Raw material balance: premise of the raw material view. \"Total balance\" in {raw}; balances blocked with \"S\", "
     "\"R\" or \"Q\" are not considered.",
     "Saldo de matéria-prima: premissa da visão de matéria-prima. \"Saldo total\" no {raw}; saldos com bloqueio \"S\", "
     "\"R\" ou \"Q\" não são considerados.",
     "Saldo de materia prima: premisa de la vista de materia prima. \"Saldo total\" en el {raw}; no se consideran saldos "
     "con bloqueo \"S\", \"R\" o \"Q\".",
     "Rohmaterialbestand: Annahme der Rohmaterialansicht. \"Gesamtbestand\" im {raw}; Bestände mit Sperre \"S\", \"R\" "
     "oder \"Q\" werden nicht berücksichtigt."),
)
