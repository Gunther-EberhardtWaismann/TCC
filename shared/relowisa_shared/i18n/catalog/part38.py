ROWS = (
    ("Month {a} · distributed {b}. It is distributed again by itself whenever materials, demand, stock, nominal sizes, "
     "parameters or the POT calendar change. Work in progress left out: descriptions with {c}.",
     "Mês {a} · distribuído em {b}. A distribuição é refeita sozinha sempre que materiais, demanda, estoque, tamanhos "
     "nominais, parâmetros ou o calendário de POT mudam. WIP deixado de fora: descrições com {c}.",
     "Mes {a} · distribuido el {b}. Se vuelve a distribuir solo cuando cambian materiales, demanda, stock, tamaños "
     "nominales, parámetros o el calendario de POT. WIP excluido: descripciones con {c}.",
     "Monat {a} · verteilt am {b}. Die Verteilung erfolgt von selbst neu, wenn sich Materialien, Bedarf, Bestand, "
     "Nenngrößen, Parameter oder der POT-Kalender ändern. Ausgelassene Halbfabrikate: Beschreibungen mit {c}."),
    ("The need of each material is the net demand of the Calculations screen: the demand of the month plus the backlog "
     "minus the balance (own stock + WIP of the next levels of the flow). Only the net demand loads the machines; a "
     "material the balance covers keeps its machine for its cards, without load or set-up.",
     "A necessidade de cada material é a demanda líquida da tela de Cálculos: a demanda do mês mais o backlog menos o "
     "saldo (estoque próprio + WIP dos próximos níveis do fluxo). Só a demanda líquida carrega as máquinas; um material "
     "que o saldo cobre mantém a sua máquina para os seus cartões, sem carga nem setup.",
     "La necesidad de cada material es la demanda neta de la pantalla de Cálculos: la demanda del mes más el backlog "
     "menos el saldo (stock propio + WIP de los siguientes niveles del flujo). Solo la demanda neta carga las máquinas; "
     "un material que el saldo cubre conserva su máquina para sus tarjetas, sin carga ni cambio.",
     "Der Bedarf jedes Materials ist der Nettobedarf der Seite Berechnungen: der Bedarf des Monats plus Rückstand minus "
     "Saldo (eigener Bestand + WIP der nächsten Stufen des Flusses). Nur der Nettobedarf belastet die Maschinen; ein "
     "Material, das der Saldo deckt, behält seine Maschine für seine Karten, ohne Last und ohne Rüsten."),
    ("(Month + backlog) minus the balance, as on the Calculations screen: only this loads the machine.",
     "(Mês + backlog) menos o saldo, como na tela de Cálculos: só isso carrega a máquina.",
     "(Mes + backlog) menos el saldo, como en la pantalla de Cálculos: solo esto carga la máquina.",
     "(Monat + Rückstand) minus Saldo, wie auf der Seite Berechnungen: nur das belastet die Maschine."),
    ("Covered by the balance", "Coberto pelo saldo", "Cubierto por el saldo", "Vom Saldo gedeckt"),
    ("The balance covers all of the need of the month: the material keeps its machine for its cards, without load or "
     "set-up.",
     "O saldo cobre toda a necessidade do mês: o material mantém a sua máquina para os seus cartões, sem carga nem setup.",
     "El saldo cubre toda la necesidad del mes: el material conserva su máquina para sus tarjetas, sin carga ni cambio.",
     "Der Saldo deckt den ganzen Bedarf des Monats: das Material behält seine Maschine für seine Karten, ohne Last und "
     "ohne Rüsten."),
    ('Minimum and maximum: result of the kanban calculation (Calculations page) for the month chosen, or for the current month; an exotic (made to order) or a material outside a calculated loop has no limits and shows Exotic; a material split over more than one machine (Machine distribution) adds up the minimum and maximum of its parts. The chain of materials of each item (OSU1 to OSU4) comes from the bill of materials built from the imported SAP tables, completed with the MD04 (a reservation or dependent requirement shows the part that needs the material), the family from the description.',
     'Mínimos e máximos: resultado do cálculo de kanban (página Cálculos) para o mês escolhido ou para o mês atual; um exótico (make to order) ou um material fora de um loop calculado não tem limites e aparece como Exótico; um material dividido entre mais de uma máquina (Distribuição nas máquinas) soma o mínimo e o máximo das suas partes. A cadeia de materiais de cada item (OSU1 a OSU4) vem da lista técnica (BoM) montada a partir das tabelas SAP importadas, completada com a MD04 (uma reserva ou necessidade dependente mostra a peça que precisa do material) e a família, da descrição.',
     'Mínimos y máximos: resultado del cálculo de kanban (página Cálculos) para el mes elegido o el mes actual; un exótico (make to order) o un material fuera de un loop calculado no tiene límites y aparece como Exótico; un material dividido entre más de una máquina (Distribución en las máquinas) suma el mínimo y el máximo de sus partes. La cadena de materiales de cada ítem (OSU1 a OSU4) sale de la lista de materiales (BoM) construida con las tablas SAP importadas, completada con la MD04 (una reserva o necesidad dependiente muestra la pieza que necesita el material) y la familia, de la descripción.',
     'Minimum und Maximum: Ergebnis der Kanban-Berechnung (Seite Berechnungen) für den gewählten Monat oder den aktuellen Monat; ein exotisches Material (make to order) oder ein Material außerhalb eines berechneten Loops hat keine Grenzen und erscheint als Exotisch; ein auf mehrere Maschinen aufgeteiltes Material (Maschinenverteilung) addiert Minimum und Maximum seiner Teile. Die Materialkette jedes Artikels (OSU1 bis OSU4) stammt aus der Stückliste (BoM), die aus den importierten SAP-Tabellen aufgebaut wird, ergänzt durch die MD04 (eine Reservierung oder ein abhängiger Bedarf zeigt das Teil, das das Material braucht), die Familie aus der Beschreibung.'),
)
