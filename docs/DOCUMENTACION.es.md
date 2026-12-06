# RELOWISA — Documentación (Español)

🌐 **Idiomas:** [English](DOCUMENTATION.en.md) · [Português](DOCUMENTACAO.pt.md) · [Español](DOCUMENTACION.es.md) · [Deutsch](DOKUMENTATION.de.md)

## 1. Visión general

RELOWISA es la plataforma web de **gestión de kanban** de Flowboard. Dimensiona los loops de kanban, ordena las tarjetas por necesidad de entrega, distribuye los materiales en las máquinas, programa el piso de producción, controla las cajas producidas, sigue la OEE y los indicadores de producción y los muestra en las TV de la fábrica (Panel de TV y carruseles). La lista de materiales (BoM) se monta a partir de las tablas ERP importadas.

- **Tecnología:** Python con Bottle, siete microservicios detrás de un gateway (sección 27) y managed relational database (sección 28).
- **Organización:** Planta › Departamento › Familia › Área › Máquina, todo registrado en pantalla (sección 2).
- **Acceso:** solo por los grupos de seguridad de Example Identity Provider; la plataforma no guarda ningún dato personal (secciones 3 y 24).
- **Idiomas:** portugués, inglés, español y alemán. Código, tablas, columnas y URLs están en inglés.
- **Parámetros del sistema:** los límites, plazos, listas y palabras de negocio se ajustan en pantalla, sin cambiar el código (sección 22).

Grupos del menú lateral:

| Grupo | Pantallas |
|---|---|
| Datos maestros | Departamentos, Materiales, Máquinas, Tamaños por máquina, NPK y lot size, Dispositivos, Loops, Parámetros |
| Piso de producción | Hojas de OEE, Objetivos de piezas, Áreas, Ajustes de OEE |
| Indicadores | Producción, Setup, Mensual, Necesidades, Confirmaciones |
| Planificación | Cálculos, Secuenciación, Distribución en las máquinas, Línea de tiempo, Programación, Lista de materiales, Centros de trabajo |
| Datos ERP | Stock de almacén, Necesidades, Calendario de necesidades, Kanbans en ERP |
| Herramientas | Importaciones, Consulta SQL, Auditoría y retención, Base de datos, Acerca de |
| Administración | Solo para superadministradores (sección 22) |

## 2. Organización: planta, departamento, familia, área y máquina

Cada nivel es un registro hecho en pantalla, sin nada fijo en el código. Una nueva planta, un nuevo departamento o una nueva familia entran solo con un registro.

| Nivel | Dónde se registra |
|---|---|
| Planta | *Administración › Plantas* (código, nombre, activa, huso horario y planta por defecto) |
| Departamento | *Administración › Departamentos y familias*; pertenece a una planta |
| Familia | *Administración › Departamentos y familias* o la pantalla **Departamentos**; pertenece a un departamento |
| Controlador MRP | *Administración › Departamentos y familias*; pertenece a un departamento |
| Área | **Áreas**; recibe un departamento o hereda el de la familia |
| Máquina | **Máquinas**; recibe un departamento o hereda el del área o del loop |

**Departamento de cada registro:**

- Material: el de la familia; sin familia, el del controlador MRP; sin los dos, el departamento por defecto.
- Loop: el de la familia; si no, el de los controladores MRP del loop.
- Máquina: el departamento elegido en su registro; vacío, el del área; si no, el del loop.
- Área: el departamento elegido en su registro; si no, el de la familia.
- Línea de la ERP_MD04: el del controlador MRP. Línea de la ERP_LQUA: el del material registrado; si no, el del controlador MRP del material en la ERP_MD04.
- Los controladores MRP sin departamento y los registros sin vínculo quedan en el departamento por defecto, que elige el administrador.

**Departamentos y familias** (`/admin/departments`):

- Departamentos: crear, renombrar, cambiar de planta, desactivar, marcar como por defecto y borrar. El código tiene de 1 a 20 letras, números, `-` o `_`. Solo se borra un departamento sin familias, fuera de todos los grupos y que no sea el por defecto.
- Familias: crear por nombre (el código sale del nombre; los nombres repetidos se rechazan), cambiar de departamento, ordenar, desactivar y borrar. Solo se borra la familia que ningún material, loop, área o grupo usa; en los demás casos, desactívela.
- Controladores MRP: vincular a un departamento (varios a la vez, separados por espacio, coma o punto y coma), mover y liberar. La pantalla lista los controladores en uso en la ERP_MD04 y en los materiales que todavía no tienen departamento.

**Pantalla Departamentos** (`/departments`, en Datos maestros): árbol Planta › Departamento › Familia con los loops, áreas, máquinas y controladores MRP de cada departamento y los recuentos de familias, áreas, máquinas y materiales. Cada uno ve solo los departamentos de sus grupos. El gestor del departamento crea, renombra y desactiva allí las familias del departamento; borrar una familia queda para los administradores.

**Qué ve y mantiene cada departamento:** quien está en un grupo de un departamento ve solo lo que es de ese departamento en todas las pantallas, indicadores y listas de filtro. Solo los miembros del departamento cambian sus materiales, tiempos de ciclo, máquinas, loops, objetivos, notas y marcas de la Programación. Abrir por la dirección una página de otro departamento (detalle de material, máquinas y materiales de un loop, setup por tamaño, calendario de producción, hoja de OEE, etiqueta de caja) se rechaza. Los administradores y los grupos con *Todos los departamentos* ven todo. La lista de materiales y los centros de trabajo son datos maestros comunes de ERP, solo de lectura para quien tiene acceso a la pantalla.

**Planta de la barra superior:** quien ve más de una planta tiene un selector junto al idioma. Las listas muestran la planta elegida, y los registros nuevos se crean en ella (o en la única planta de la cuenta, o en la planta por defecto).

## 3. Acceso y grupos del directory service

La plataforma no tiene pantalla de inicio de sesión propia. La autenticación integrada de cloud provider (App Service o Container Apps) inicia la sesión con la cuenta Microsoft, y la plataforma lee solo los **grupos de seguridad** del token de Example Identity Provider. No se guarda nada de la persona.

**Grupos internos** (reconocidos por los Object IDs del ajuste `RELOWISA_GROUP_IDS`):

| Grupo | Qué puede cambiar |
|---|---|
| `DEMO_PLATFORM_ADMIN` | Todo: importaciones, base de datos, consulta SQL, ajustes, reglas de cálculo, todos los departamentos y familias |
| `DEMO_FAMILY_ALPHA`, `_DISCS`, `_HOUSING`, `_PLATES`, `_SHAFTS` | Todo de su familia: materiales, tiempos de ciclo, máquinas, loops, parámetros, calendarios, cálculos, rampas, objetivos, hojas de OEE y las importaciones de la familia. Las demás familias quedan solo de lectura |
| `DEMO_OPERATORS` | Rellenar las hojas de OEE; el resto es solo lectura |

- Quien no está en ningún grupo ve la página "Sin acceso".
- Quien está en varios grupos recibe la suma de ellos.
- Lo que no se puede cambiar aparece atenuado, y el servidor lo rechaza de todos modos. Un cambio que ninguna regla cita es solo del administrador.
- Después de cambiar de grupo en Entra ID, cierre la sesión en `/.auth/logout` y vuelva a entrar.

**Grupos creados en la plataforma** (*Administración › Grupos*): el token trae el **Object ID** de cada grupo del AD, así que un grupo nuevo solo se reconoce con el Object ID rellenado.

1. Cree el grupo de seguridad en Example Identity Provider, añada los miembros y agréguelo en *Enterprise applications › (aplicación de RELOWISA) › Users and groups*.
2. Copie el Object ID en *Example Identity Provider › Groups › (grupo) › Overview*.
3. En *Administración › Grupos*, cree el grupo y pegue el código en **Object ID del grupo en el directory service**.

El cuadro **Grupos del AD sin vínculo** lista los códigos de grupos del AD que llegaron en el inicio de sesión y no pertenecen a ningún grupo, solo con el código y el último día. **Vincular al grupo** une el código a un grupo con un clic, y el acceso vale en hasta 15 segundos.

**Poderes de un grupo:** superadministrador; departamentos (uno o más, o *Todos los departamentos*); familias que gestiona; *Gestiona todas las familias de sus departamentos* (gestor del departamento); rellenar hojas de OEE; plantas; acceso a las pantallas; filtros por campo; permisos de importación. Un grupo sin departamento aparece como *Sin departamento* y sus miembros no ven datos de departamentos.

**Configuración en cloud provider** (una vez): *Authentication* › proveedor Microsoft con **Require authentication**; en el registro de la aplicación, *Token configuration* › **Add groups claim** › *Groups assigned to the application*; en *Enterprise applications › Users and groups*, añada los grupos; en la aplicación, el ajuste `RELOWISA_GROUP_IDS` con los pares `NOMBRE=object id` separados por `;`. La ruta `/health` queda fuera de la autenticación. Paso a paso en `docs/tecnica/DEPLOY.md`.

**Modos de autenticación** (`RELOWISA_AUTH`): `azure` (por defecto en cloud provider: exige la autenticación integrada y la cabecera de inicio de sesión), `dev` (grupos de `RELOWISA_DEV_GROUPS`, para pruebas) y `off` (sin inicio de sesión, todos son administradores; por defecto fuera de cloud provider, solo para desarrollo).

## 4. Interfaz

- **Estilo visual neutro:** franja de colores arriba, menú lateral oscuro (grupos que se abren y cierran, modo solo iconos), barra superior blanca con el título, el selector de idioma, los botones de tema, los roles que vienen de los grupos y el logotipo de Flowboard (`shared/relowisa_shared/web/static/img/notify-192.png`). Tarjetas y botones cuadrados, mensajes en una barra oscura en la parte inferior.
- **Temas:** claro, oscuro y alto contraste. La elección queda en el navegador; en la primera visita sigue al sistema operativo.
- **Fuente:** "Noto Sans" cuando está instalada; si no, Noto Sans (SIL Open Font License, en `static/fonts`). Nada se carga de internet.
- **Pie de página:** el texto y los enlaces legales vienen de *Administración › Ajustes* o de `FOOTER_TEXT` y `FOOTER_LINKS` en `shared/relowisa_shared/platform.py`.
- **Idioma:** Português (Brasil), Español (España), English (United Kingdom) y Deutsch (Deutschland), en la cookie `relowisa-lang`; sin ella vale el idioma del navegador. Los valores ERP y los datos propios (descripciones) no se traducen.
- **Fecha y hora:** cada planta tiene su huso horario (por defecto America/Sao_Paulo) y todo se registra en la hora local de la planta de la petición. El formato de fecha es uno para todo el sistema (por defecto DD.MM.AAAA), elegido en *Administración › Ajustes › Fecha y hora*. Los campos de fecha usan el calendario propio de la plataforma (flechas, Re Pág y Av Pág, Inicio, Fin, Enter, Esc, Alt+↓; acepta 19.11.2026, 19/11/26 o 01122026). Direcciones y formularios usan AAAA-MM-DD.
- **Filtros:** listas al estilo del filtro de columna de Excel, con búsqueda, *Seleccionar todo*, *Limpiar* y **OK**. En los indicadores, los filtros actualizan solo el contenido, sin recargar la página, y la dirección sigue la selección.
- **Gráficos:** ayudas con los valores al pasar el ratón; hacer clic en un elemento filtra la página (Ctrl/Mayús suma elementos). Tablas con cabecera ordenable por clic, Enter o espacio.
- **Diálogos y listas:** las confirmaciones y avisos usan la ventana del sitio, con botones que dicen la acción; en las acciones sin vuelta atrás el botón es rojo y el foco empieza en cancelar. Toda lista de selección y todo campo con sugerencias usa el menú del sitio.
- **Pestañas y botón Volver:** Ctrl+clic, botón central o *Abrir en nueva pestaña* abre una pestaña de la plataforma (`/tabs`; **+** o Ctrl+T abre, × o Ctrl+W cierra). Toda pantalla, menos Inicio, tiene el botón **Volver**.
- **Archivos estáticos:** la dirección de cada script y estilo lleva un sello del contenido (`?v=…`), así que el navegador nunca mezcla archivos de publicaciones diferentes.

## 5. Flujo de trabajo típico

1. Registre plantas, departamentos, familias y controladores MRP (sección 2) y vincule los grupos del AD (sección 3).
2. En **Importaciones**, cargue las tablas ERP de la lista de materiales, la MAKT, la T001L, la PVBE, la PKHD, la ERP_MD04 y la ERP_LQUA (sección 6). La BoM, los tamaños nominales y la demanda se recalculan solos.
3. Registre **máquinas**, **loops**, **áreas**, **tamaños por máquina**, **dispositivos** y las **reglas de NPK y lot size**; importe los tiempos de ciclo.
4. Defina los **parámetros** de capacidad y el **calendario de producción** de cada máquina.
5. Revise la **Distribución en las máquinas**, ejecute los **Cálculos** y ordene las tarjetas en la **Secuenciación**.
6. En el piso de producción, use la **Programación**, las **cajas virtuales**, la **recepción** y las **hojas de OEE**.
7. Siga los **Indicadores**.

## 6. Importaciones

**Importaciones** (`/imports`) es la única página de carga de archivos: una tarjeta por archivo, un archivo por carga. Cada tarjeta muestra lo que hace la carga, la última carga correcta (fecha, archivo, filas), el último error y el botón de envío, y tiene **Descargar plantilla** (un .xlsx con las cabeceras, una fila de ejemplo y la hoja *Instructions*). El historial lista todas las cargas. Cada cuenta ve solo las tarjetas que puede cargar.

| Tarjeta | Contenido |
|---|---|
| Necesidades (ERP_MD04) | Exportación de la ERP_MD04. Obligatorias: Material, Elemento MRP, Entrada/Necesidad, Fecha de reprogr./fin base y MRP controller; cabeceras en portugués o inglés; las demás columnas se ignoran. La fila de total sin material se descarta, las cantidades pierden el signo, las fechas ISO se leen con el año primero y las fechas en texto con el día primero |
| Stock de almacén (ERP_LQUA) | `LGNUM, LQNUM, MATNR, WERKS, LGORT, CHARG, BESTQ, GESME, VERME, MEINS, LGTYP, LGPLA` (o los nombres en inglés) |
| Tablas ERP | Una tarjeta por tabla: `ERP_MAPL, ERP_PLKO, ERP_PLAS, ERP_PLMZ, ERP_STPO` (obligatorias), `ERP_PLPO, ERP_CRHD` (operaciones y centros de trabajo), `ERP_MAST`, `MAKT` (descripciones), `T001L` (almacenes), `PVBE` (áreas de abastecimiento). Cada carga sustituye la anterior de la tabla; la MAKT se fusiona |
| PKHD y PKPS | Ciclos de control y tarjetas kanban de ERP (secciones 8 y 16) |
| Atributos de materiales | Abre una ventana de revisión antes de grabar |
| Tiempos de ciclo | Columnas `Material` y `TC` (minutos por pieza, coma decimal aceptada) y, opcional, `MAE`: con MAE la fila guarda el tiempo de ciclo del material en esa máquina, y un material con tiempo por MAE solo se fabrica en esas máquinas |
| Historial de OEE | Un archivo SQLite (.db) por mes (sección 17) |
| Objetivos diarios por proceso | Hoja *Metas MAP - Power BI* o *METAS* (sección 18) |
| Confirmaciones ERP (ERP_MSEG) | Extracción en bruto de la ERP_MSEG (sección 21) |

- Los archivos grandes se leen en segundo plano (`python-calamine`); el progreso queda en la tabla `import_jobs`, así que cualquier hilo responde el estado.
- La lista de materiales se reconstruye sola cuando una carga completa las cinco tablas obligatorias.
- Los campos de usuario de ERP (`AENAM*`, `ERNAM`, `ANNAM`, `USNAM`, `UNAME`, `VERAN`) se descartan antes de grabar.

**Qué sustituye cada grupo:**

| Quién importa | Qué se sustituye |
|---|---|
| Administrador o grupo con *Todos los departamentos* | La tabla entera |
| Grupo de departamento sin familias marcadas, o gestor del departamento | Las filas de su departamento: ERP_MD04 por los controladores MRP del departamento, ERP_LQUA por los materiales, el resto por material o máquina. Las filas de otros departamentos en el archivo se ignoran y se cuentan en el registro. El archivo debe traer todos los controladores del departamento |
| Grupo de familias | Solo las filas de los materiales de sus familias y de sus componentes en la lista de materiales |
| Grupo sin departamento | Nada |

En la importación de atributos de materiales y de tiempos de ciclo, las filas de materiales de otro departamento se rechazan con el motivo. *Administración › Permisos de importación* define qué grupos cargan cada tarjeta (sección 22).

## 7. Lista de materiales (BoM)

La BoM se monta solo a partir de las tablas ERP importadas; la plataforma no llama a ninguna interfaz de ERP.

- **Camino:** material → `ERP_MAPL` → hoja de ruta (tipo **N**) → `ERP_PLAS` → `ERP_PLMZ` (operación → posición) → `ERP_STPO` (componente, cantidad y unidad; solo categoría **L**). El centro de trabajo viene de `ERP_PLPO` → `ERP_CRHD`. Los planes de inspección (tipo Q) se ignoran.
- **Materiales sin hoja de ruta:** con la **ERP_MAST** (`MATNR, WERKS, STLAN, STLNR, STLAL`) y la ERP_STPO completa, los materiales sin hoja de ruta (disco "R", piezas tratadas y premecanizadas) se unen a los componentes de la lista de la ERP_MAST (uso 1 primero, luego 3, luego la menor alternativa), sin operación. Quien tiene hoja de ruta mantiene los vínculos de la hoja de ruta.
- **Vínculos de la ERP_MD04:** una necesidad dependiente (NecDep) o reserva (ResOrd) con "PIEZA /orden" une la pieza al componente. Esos vínculos aparecen con la marca **ERP_MD04** y sin cantidad, en la lista de materiales, en la pantalla del material, en los Kanbans en ERP y en el flujo de stock.
- **Validez:** solo valen las versiones válidas en la fecha elegida (por defecto: hoy) y sin marca de borrado; **Reconstruir** con otra fecha muestra la BoM de ese momento.
- **Pantalla** (`/bom`): abre vacía; busque uno o más materiales (código o palabras de la descripción) o elija la serie del disco. *Descendente* lista padre → componentes; *Ascendente* lista dónde se usa el material. 10 árboles o 50 relaciones por página.
- **Descripciones:** material registrado > MAKT (texto en portugués; otro idioma solo sin ningún texto) > necesidades > texto de la hoja de ruta. `/materials/missing-descriptions` lista lo que falta y exporta a Excel.
- **Pantalla del material** (`/material/<código>`): datos registrados, stock (libre y bloqueado), demanda, hojas de ruta, operaciones, componentes y dónde se usa. **Centros de trabajo** (`/work-centers`): centros de la ERP_CRHD y las operaciones que los usan.

## 8. Tamaño nominal, serie de los componentes y área de abastecimiento

**Tamaño nominal.** Tamaños válidos: 18, 28, 45, 60, 71, 72, 85 y 100.

1. Primer número después de `A10V`, `A10F` o `A10C` (`A10V63 LH` → 60, `A10V O 45 DFR` → 45).
2. Si no, el número antes de la `/` (`A10V O 60/52R` → 60).
3. En descripciones A10 sin resultado, cualquier número válido del texto.
4. Las descripciones con `VNO` o `CNO` usan la tabla 100→85, 63→45, 60→45, 85→60, 45→28, 72→45, 71→45, 28→18, 41→28; sin ellas, 63 vale 60.
5. Solo se clasifican los materiales con hoja de ruta; quien no tiene tamaño en la descripción hereda el del material más cercano por encima en la BoM (también por los vínculos de la ERP_MD04).

**Serie de los componentes (Disco 5X y Disco 3X).** Decide el primer número después de la "/" de la descripción (`A10V 71/32R` → 3X, `A10VNO 45/52L` → 5X). La serie baja por la BoM al tratado, al premecanizado y a la materia prima (no a pasadores, tornillos y arandelas) y sube a la pieza sin serie hecha del disco. Una materia prima de las dos series muestra `3X/5X`. El sello aparece en todas las pantallas que muestran componentes; el borde continuo indica la serie escrita en la descripción y el borde discontinuo, la serie que viene de la BoM. No se graba nada: la serie se calcula y queda en memoria hasta que la base de datos cambia.

**Área de abastecimiento de producción.** Todo material con hoja de ruta muestra el área de abastecimiento (campo `PRVBE`) en un sello junto al tamaño nominal. La **PKHD** une cada material a su área (`material_supply_area`), la **PVBE** da el nombre del área, el almacén y el planificador MRP, y la **T001L** da el nombre del almacén. Las áreas con ciclo kanban van primero; se escriben dos sellos y el resto se convierte en `+n`.

## 9. Datos maestros

- **Materiales** (`/materials`): descripción, controlador MRP, familia, tiempo de ciclo (min/pieza), piezas por tarjeta, lot size, demanda mensual. Filtros por tamaño nominal, área de abastecimiento, serie, máquina, loop y controlador MRP. Exportación a Excel. Al editar el material, la sección **Tiempo de ciclo por MAE** guarda un tiempo para cada MAE en la que se fabrica la pieza: cuando está rellenada, la pieza solo se fabrica en esas MAE, cada una con su tiempo, y la hoja de OEE, los indicadores, el simulador de turnos, la distribución en las máquinas y el cálculo kanban usan el tiempo de la MAE; sin ella, el tiempo de ciclo del material vale en cualquier MAE. Las filas de MAE de otro departamento son solo de lectura.
- **Máquinas** (`/machines`): loop, área, departamento, OEE base (objetivo de OEE de la máquina) y estado.
- **Tamaños por máquina** (`/machine-sizes`): los tamaños nominales que ejecuta cada máquina, las etiquetas 3X/5X de las máquinas de componentes (sin etiqueta acepta todas) y, en `/machine-sizes/<máquina>/setup`, los minutos de setup de cada cambio de tamaño. Guardar redistribuye en el acto los materiales del mes en las máquinas.
- **NPK y lot size** (`/npk-rules`): reglas por familia, tamaño nominal opcional y subcategoría opcional (3X/5X). Vale la regla más específica: tamaño + subcategoría, tamaño, subcategoría, familia. Las reglas se graban en los materiales al guardar y antes de cada distribución, cálculo y secuenciación. Un material marcado **NPK y lot size propios** nunca se cambia. El lot size no puede ser menor que el NPK.
- **Dispositivos** (`/devices`): familia, tamaño nominal, cantidad y máquinas opcionales. Un tamaño funciona como máximo en tantas máquinas como dispositivos libres tiene; cantidad 0 bloquea el tamaño; un tamaño sin dispositivos no está limitado.
- **Loops** (`/loops`): número, descripción, familia y controladores MRP (varios, separados por coma).
- **Parámetros** (`/parameters`): por máquina, loop y mes: POT, RT1 a RT6, setup y fluctuación de la demanda. La **OEE (%)** y el **tirón máximo** se compilan de los datos de OEE de los últimos 3 meses (sección 17): OEE = piezas buenas de los intervalos con objetivo ÷ suma de los objetivos; tirón máximo por turno y total = el mayor número de piezas buenas en un turno y en un día. Una máquina sin datos de OEE usa la OEE base.
- **Calendario de producción** (`/pot-calendar/<máquina>/<loop>/<mes>`): días y minutos productivos de la máquina.

## 10. Demanda y saldo

- **Demanda mensual:** la sincronización suma los elementos MRP **ResOrd, NecDep, SolCnt, OrdCli, SolOpl, PrgRem** de la ERP_MD04 por mes del año elegido en `materials.demand_01..12` y crea el material cuando aún no existe. Se ejecuta después de cada importación de la ERP_MD04 o con *Actualizar demanda desde los requirements*. Los meses sin demanda quedan vacíos.
- **Material terminado:** solo el material terminado entra en el cálculo, la distribución, las tarjetas, la Programación y la Línea de tiempo. La regla se define en *Administración › Material terminado* (sección 22); la regla estándar toma los números que empiezan por **90 o 91** (las letras iniciales se ignoran) y deja fuera las piezas cuya descripción indica material en proceso (UNFINISHED, TRATADO, TREATED, PRÉ-USINADO, PRE MACH&…).
- **Stock libre:** solo cuenta el quant con *Tipo de stock* (BESTQ) vacío; Q, S y R quedan bloqueados y fuera de todos los cálculos.
- **Saldo:** stock libre del material más el stock libre de los materiales **tratados y premecanizados por debajo de él en la BoM** (hasta 2 niveles por debajo, solo componentes con descripción de tratado o premecanizado). La cantidad en la lista de materiales convierte las piezas, y un componente que sirve a varios terminados del mismo cálculo se divide a partes iguales.
- **Demanda neta:** demanda del mes evaluado + backlog (necesidades abiertas con fecha anterior, hasta el primer día del mes evaluado) − saldo. El saldo cubre las necesidades por orden de fecha: backlog, líneas hasta el mes, después el mes. Solo se produce lo que el saldo no cubre.

## 11. Cálculo de kanban

La pantalla **Cálculos** (`/calculations`) calcula por loop o por máquina, siguiendo la *Implementation Guideline Consumption Control*. Glosario: **NPK** piezas por tarjeta · **TC** tiempo de ciclo · **POT** tiempo de operación planificado · **TT** takt time = POT ÷ necesidad del período · **RT** tiempo de reposición · **WA** mayor retirada dentro de un RTloop.

- **Clasificación:** Pareto del tiempo planificado (demanda × TC): los materiales que juntos ocupan el 80 % (70 a 90 %, en *Regla de runner*) son Runners, los demás Exóticos, y sin demanda es *Sin demanda*. También se puede elegir la regla de participación mínima (≥ 3 % de la demanda). Un runner tiene siempre una tarjeta llena de NPK; un material cuya demanda neta es menor que el NPK pasa a Exótico.
- **RTloop** = RT1 + … + RT6, con RT5 = paso de la primera pieza + (NPK − 1) × TC.
- **RE** = RTloop ÷ (TT × NPK) · **LO** = LS ÷ NPK − 1 (nunca negativo).
- **WA** = mayor retirada planificada dentro de un RTloop (demanda con fecha, solo días productivos), nunca por debajo del tirón máximo total × días productivos de un RTloop × parte del material, limitada a la demanda del mes. **WI** = WA ÷ NPK − RE − LO, nunca negativo.
- **SA1** = RTloop-delta ÷ (TT × NPK), con RTloop-delta = la mayor pérdida de OEE acumulada en un RTloop en el historial (últimos 60 días, mínimo 10, sin setup); sin historial, (1 − OEE) × RTloop. **SA2** = desviación × WA ÷ NPK, con la desviación del parámetro *Fluctuación de la demanda* o la desviación mes a mes (limitada al 30 %).
- **K** = RE + LO + WI + SA, redondeado hacia arriba, mínimo 1. **MAX** = K tarjetas; **MIN** = tarjetas de SA (mínimo 1).
- **Capacidad:** uso = (demanda × TC + setups) ÷ (POT × OEE). El cálculo nunca planifica más del 100 %: las demandas se reducen en proporción y la pantalla avisa de la necesidad real.
- **Exótico (MTO):** una tarjeta por NPK de demanda, sin mínimo ni máximo; si la tarjeta quedara al 70 % o menos, tarjeta y lote se reducen a la demanda.
- **En pantalla:** columnas *Mes*, *Backlog*, *Saldo*, *WIP* y *Demanda neta*; debajo de cada material, la BoM descendente con el stock libre de cada componente (en verde lo que entró en el saldo). Un material dividido entre máquinas muestra la fracción. La ayuda de la columna WA dice si vino del plan o del tirón máximo.

## 12. Distribución en las máquinas

**Distribución en las máquinas** (`/allocation`) reparte los materiales entre las máquinas, sin vínculo manual.

- **Grupo:** una familia y un controlador MRP; las máquinas son las activas de los loops de esa familia con ese controlador.
- **Capacidad:** POT del mes × OEE sin setup. **Carga:** demanda neta × tiempo de ciclo (sin TC, la media del grupo). Un material con tiempo de ciclo por MAE solo va a esas máquinas, y la carga en cada una usa su tiempo.
- **Colocación:** primero los materiales que caben en menos máquinas y los de mayor carga, en la máquina que acepta el tamaño nominal y la subcategoría, tiene dispositivo libre y termina con el menor uso, contando un setup cuando el tamaño es nuevo.
- **División:** cuando ninguna máquina tiene espacio para el material entero, las máquinas con más capacidad libre reciben tarjetas enteras (múltiplos del NPK); cada parte cuenta su setup y aparece con la etiqueta **Dividido**.
- **Nunca por encima del 100 %:** lo que no cabe aparece como "no planificado"; todo material con necesidad recibe al menos una tarjeta.
- **Cubierto por el saldo:** cuando el saldo cubre toda la necesidad, el material mantiene una máquina, sin carga, sin setup y sin dispositivo.
- **Sin máquina:** el material que ninguna máquina acepta aparece con el motivo.
- La distribución se rehace sola cuando cambian materiales, demanda, stock, listas de materiales, tamaños, parámetros, el calendario o la regla de material terminado.

## 13. Secuenciación

**Secuenciación** (`/sequencing`) muestra las tarjetas de cada familia en un tablero de gestión de producción. No se calcula nada antes de elegir la familia.

- **Fecha de necesidad:** el saldo cubre las primeras piezas de la demanda acumulada; la tarjeta *j* se necesita en la primera fecha en que la demanda acumulada supera `saldo + j × NPK`. Las tarjetas sin necesidad en el horizonte van al final.
- **Buzón:** cada familia tiene un buzón kanban arriba; toda tarjeta empieza en él y se arrastra a la rampa de cualquier máquina de la familia que acepte el tamaño y la subcategoría y tenga dispositivo libre. *Devolver todas las tarjetas al buzón* limpia el tablero del mes.
- **Rampas:** cada máquina tiene una rampa de 12 casillas (rojo = MAX, amarillo = MIN); cada casilla lleva hasta 5 tarjetas. Donde cambia el tamaño nominal, una marca naranja muestra el setup en minutos.
- **Tarjeta:** miniatura de la tarjeta VDA 4902 (runner amarillo, exótico rosa) con los campos de la hoja *Tarjeta Kanban*. El campo **(4) Cliente** es el código del supermercado, por familia y etapa. Hacer clic en la tarjeta abre el cajón con el código de barras, la necesidad, el saldo, el desglose RE/LO/WI/SA y el **BoM down** (hasta 4 niveles).
- **Navegación:** resumen de la selección, filtros por estado, búsqueda (atajo `/`), *Próximos en salir*, flechas del teclado y Esc. Las animaciones respetan la petición de movimiento reducido del sistema.

## 14. Línea de tiempo y Programación

**Línea de tiempo** (`/timeline`): demanda por material y día, con las columnas de retraso. Hacer clic en una fecha muestra solo los materiales con demanda en ella; hacer clic en una celda abre el detalle del día con las notas.

**Programación** (`/schedule`): por controlador MRP, las demandas por orden de necesidad (atrasadas primero), como *Montaje* (ResOrd, NecDep, SolCnt, OrdCli, SolOpl) o *Exportación* (PrgRem). El saldo cubre las primeras piezas; el resto es *A producir*.

- **Producido:** cada línea tiene el campo de la cantidad producida, guardado al salir del campo o con Enter. La columna **Falta** muestra *A producir* − producido; en 0 la línea queda tachada y sale de los totales. Un campo vacío o 0 borra la marca. La marca se guarda para la línea (controlador, material, fecha y tipo) y solo desaparece cuando la línea deja de existir.
- **Excedente:** un producido por encima de *A producir* cubre las siguientes líneas del mismo material (por fecha; en el mismo día, montaje antes que exportación), con las marcas "Cubierta por el excedente de …" y "Excedente: …".
- **Notas:** cada línea tiene notas de hasta 2000 caracteres con motivo opcional (falta de materia prima, máquina parada, herramienta o dispositivo, calidad, mano de obra, prioridad cambiada, otros). La nota queda unida al material y a la fecha y aparece también en la Línea de tiempo. Quien puede cambiar la Programación cambia o borra las notas.
- **Columna Tipo:** aparece solo para los controladores marcados en *Administración › Columna Tipo por MRP*.

## 15. Cajas virtuales y recepción

- **Cajas virtuales** (`/schedule/boxes`): por material, las líneas con piezas para poner en cajas (lo producido en la línea, lo cubierto por el excedente y lo producido por encima de toda la demanda), menos lo que ya está en cajas. Marque las líneas, indique las **piezas por caja** y revise la vista previa ("3 cajas (2 × 25 + 1 × 10)"). *Juntar materiales diferentes en la misma caja* pone las piezas de varios materiales en la misma caja. Hasta 500 cajas a la vez.
- **Número de serie:** 10 dígitos, el año más una secuencia anual de 6 dígitos (ORDER-DEMO-001), reservado en la misma transacción y con índice único; nunca se repite.
- **Etiqueta:** código de barras Code 128 del número de serie, el número en letras grandes, materiales, piezas, controlador MRP y líneas.
- **Cancelar:** una caja que espera recepción puede cancelarse; las piezas vuelven al resto.
- **Recepción de cajas** (`/schedule/receiving`): confirma las cajas una a una, varias marcadas o leyendo la etiqueta con un lector de código de barras, con una observación opcional. Quien puede confirmar una recepción puede deshacerla.
- **Notas de la caja:** la ventana muestra las notas de las líneas de la Programación de los materiales de la caja y la observación de la recepción (*Nota de la caja*), solo de lectura.
- **Liberación por controlador:** las pestañas de cajas aparecen solo para los controladores marcados en *Administración › Cajas por MRP* (nunca guardado = todos), y el servidor rechaza las acciones de los demás.
- **Acceso:** *Administración › Acceso a las pantallas* tiene el grupo *Pestañas de la programación* con una fila para notas, cajas virtuales y recepción.

## 16. Kanbans en ERP

**Kanbans en ERP** (`/ERP-kanbans`) compara los kanbans calculados con los parametrizados en ERP. La **PKHD** trae los ciclos de control (BEHAZ = número de kanbans, BEHMG = piezas por kanban; solo categorías K e I) y la **PKPS** las tarjetas y su estado. El resultado por material es: igual que ERP, añadir o quitar kanbans, cambiar las piezas por kanban, no está en ERP o no calculado. Debajo de cada material aparece la BoM descendente con los componentes que tienen hoja de ruta. No se compara nada antes de elegir una familia, un loop, un área de abastecimiento o un material. Exporta a Excel.

## 17. Hojas de OEE

**Hojas de OEE** (`/oee`) sustituyen la hoja de cálculo de OEE por máquina y mes.

1. Elija la máquina y el mes y abra el día (`/oee/<máquina>/<AAAA-MM-DD>`); *Hoja de hoy* va directo.
2. La hoja tiene los tres turnos (3.º, 1.º y 2.º) en intervalos horarios (por defecto: 22:10–05:05, 05:00–14:48, 14:40–00:09).
3. En cada intervalo: hasta cinco part numbers (cantidad de *Administración › Parámetros del sistema*) con piezas buenas y no conformes, parada programada y motivo, minutos de setup, técnicos y organizativos con motivo, herramienta rota y observación. Al final, la cantidad de personas por cargo y turno y las observaciones. El Proceso de la cabecera viene del área de la máquina.
4. Cada cambio se guarda justo después de que el operador deja de escribir ("Guardado hh:mm:ss"); si la conexión falla, el texto queda en pantalla y el guardado se reintenta a los 5 segundos.

**Cálculos:** TC ponderado = Σ(TC × piezas) ÷ piezas (sin piezas, la media simple de los part numbers) · Objetivo = (minutos del intervalo − parada programada) ÷ TC ponderado · OEE = piezas buenas ÷ objetivo · Rendimiento = 1 − (minutos perdidos + Σ TC × piezas) ÷ minutos disponibles. Un intervalo con part number cuenta aunque no tenga piezas. Colores: verde ≥ 85 %, ámbar ≥ 60 %, rojo por debajo (límites de *Parámetros del sistema › OEE e indicadores*). La línea, el total del turno y los indicadores del día se recalculan mientras se escribe. El TC de cada part number es el de la MAE de la hoja cuando el material tiene tiempo de ciclo por MAE.

**Ajustes de OEE** (`/oee/settings`): intervalos de cada turno (para todas las máquinas o para una) y listas de motivos. La vista del mes muestra la OEE por turno y día; *Exportar el mes* descarga un Excel.

**Historial de OEE:** en Importaciones, un archivo SQLite (.db) por mes con las tablas de una fila por máquina, día, intervalo y part number (`oee_consolidado_unificado` y `oee_consolidado_<máquina>`). Cargar un mes de nuevo sustituye el mes entero; un archivo con dos meses se rechaza. Las filas repetidas cuentan una vez. El archivo se lee, los datos van al MySQL y el archivo se borra. Un archivo puede tener hasta 200 MB y 2.000.000 de filas.

## 18. Objetivos de piezas y áreas

- **Áreas** (`/areas`): agrupan máquinas (una máquina en como máximo un área), dan el Proceso y el PDCL a los indicadores y a la hoja de OEE y reciben un departamento.
- **Objetivos de piezas** (`/oee/goals`): el objetivo de piezas buenas por día de un área. Elija área, año y mes y escriba cada día; *Rellenar los días* (lunes a viernes, lunes a sábado, fin de semana) y *Vaciar el mes* ayudan. Un día vacío no tiene objetivo; 0 es un objetivo de cero piezas.
- **Importar desde Excel:** hoja *Metas MAP - Power BI* (Fecha + una columna por área) o *METAS* (Fecha, Proceso, Objetivo diario). Cada columna se asocia al área por las palabras, sin distinguir mayúsculas ni acentos; los nombres ambiguos o desconocidos se guardan como están escritos y el registro avisa. Una celda vacía no cambia el objetivo.
- El administrador cambia todas las áreas, el gestor solo las de su departamento o familia, y los operadores solo ven.

## 19. Indicadores de producción

Las pestañas de los indicadores están en la barra superior: Producción (Mecanizado), Producción (Montaje y Prueba), Producción mensual, Setup (Montaje), Necesidades, Confirmaciones, Simulador de turnos, Panel de TV y Carruseles.

- **Producción:** filtros de mes, días, línea de producto (PDCL), proceso y máquina, en cascada. Medidores de **OEE por máquina** (aguja en la OEE, marca en la OEE base de la máquina; hacer clic filtra la página), con un **Total** ponderado por proceso antes de las máquinas del proceso: con dos procesos en la selección hay dos medidores de OEE total (un proceso con una sola máquina no tiene Total, y las máquinas sin proceso comparten un *Total*) y de **Piezas buenas** frente al objetivo hasta ayer. Gráfico diario de piezas buenas con las no conformes y la línea discontinua del objetivo uniendo todos los días, con el día de hoy resaltado. Tabla por part number y matriz Hora × máquina con piezas, OEE, setup y pérdidas.
- **Un proceso:** barras apiladas por turno, con las piezas buenas del turno escritas dentro de cada color (cuando caben), y la línea del objetivo del proceso. Con el ratón sobre el color de un turno, la ayuda muestra las piezas buenas del turno, el objetivo del día y la **parte del turno** en el objetivo del día (piezas buenas del turno ÷ objetivo del día); en un día sin objetivo, la ayuda avisa *Sin objetivo para este día.* La ayuda del día muestra también la parte de cada turno y del total.
- **Varios procesos en la selección (2 a 6, límite de *Parámetros del sistema*):** cada proceso tiene su barra de piezas buenas, su barra estrecha de no conformes y su línea discontinua de objetivo, todas en el color del proceso; el medidor pasa a ser **Piezas buenas por proceso**, uno por proceso frente a su propio objetivo hasta ayer. Las piezas y los objetivos de procesos distintos nunca se suman. La ayuda de cada día muestra las piezas y el objetivo de cada proceso.
- **Más de 6 procesos:** el gráfico suma las piezas, la línea de objetivo usa el mayor objetivo entre los procesos del día (un proceso sin objetivo en el día cuenta 0) y un aviso pide elegir hasta 6 procesos en el filtro.
- **Mensual:** abre en el mes de la página; otros meses entran por la lista. Gráfico del año con las sumas por día hechas por la base de datos.
- **Setup (Montaje):** setup total, número de cambios y tiempo medio por día.
- **Origen de los datos:** hojas de OEE e historial importado; una máquina y día con hoja usan solo la hoja. El proceso de cada máquina viene del área, del archivo cargado o de *Administración › Máquinas y procesos*, que prevalece sobre los dos.
- **Panel de TV** (`/indicators/tv`): la producción del mecanizado o del montaje a pantalla completa, sin el menú, para dejarla encendida en una TV las 24 horas. Se abre con el botón **Panel de TV** de las páginas de producción, que lleva el filtro consigo, o desde la pestaña superior. Muestra los medidores de OEE y de piezas buenas y el gráfico del mes en curso.
- **Tiempo real en el panel:** cada 10 segundos el panel pregunta al servidor si cambió algo en las hojas de OEE, el historial de OEE, los objetivos, las áreas, las máquinas o los procesos; si cambió, sustituye solo los números, los medidores y el gráfico, sin recargar la página y sin perder el filtro. Cada 5 minutos, y al cambiar el día, se actualiza de todos modos. *En vivo* muestra la hora de la última actualización; sin red, los números quedan en pantalla, el estado pasa a *Sin conexión, reintentando* y el panel vuelve a intentarlo con intervalos más largos, hasta 1 minuto.
- **Filtros y botones del panel:** **Filtros** abre área, línea de producto, proceso y máquina; el filtro queda en la dirección de la página, así que guarde la página como favorito en el navegador de la TV. Los botones vuelven a Indicadores, cambian el tema y activan la **Pantalla completa**; ellos y el puntero del ratón desaparecen tras 6 segundos sin movimiento. La hora y la fecha son las de la planta. Donde el navegador lo permite, la pantalla no se apaga sola.
- **Inicio de sesión de la TV:** cuando la sesión vence, el panel recarga la página solo para iniciar sesión de nuevo (como mucho una vez cada 10 minutos). En el navegador de la TV, responda **Sí** a *¿Quiere mantener la sesión iniciada?* en el inicio de sesión de Microsoft para que esto ocurra sin pedir la contraseña.
- **Tiempos del panel:** los 10 segundos, 5 minutos, 1 minuto, 6 segundos y 10 minutos de arriba y la altura del gráfico son los valores estándar de *Administración › Parámetros del sistema › Panel de TV y carruseles*; las TV abiertas toman los valores nuevos en la siguiente actualización, sin que nadie las toque.
- **Carruseles** (`/indicators/carousels`): la lista de los carruseles activos con su número de diapositivas; **Abrir el carrusel** lleva a la pantalla de la TV (`/indicators/carousel/<n>`), a pantalla completa como el Panel de TV. Las diapositivas pasan una tras otra, cada una durante su tiempo, con una barra que muestra el tiempo que falta; los puntos de abajo muestran la diapositiva actual y llevan a cualquiera, y **Anterior**, **Pausar**/**Continuar**, **Siguiente** y las flechas del teclado también cambian la diapositiva. Los números se actualizan como en el Panel de TV: la página pregunta al servidor si cambió algo, sustituye los números en su sitio y sigue en la misma diapositiva. Cuando el administrador cambia el carrusel (diapositivas, orden, filtros o tiempos), la TV recarga la página sola. La hora de la planta, *En vivo*, el tema, la pantalla completa, el puntero oculto y el inicio de sesión de la TV funcionan como en el panel. Una diapositiva sin datos en su período avisa *Todavía no hay datos de producción para esta diapositiva* y muestra los números sola en cuanto se rellenan las hojas de OEE. Los carruseles se montan en *Administración › Carruseles de indicadores* (sección 22).
- **Simulador de turnos** (`/indicators/shifts`): muestra el impacto de quitar uno o más turnos de una máquina y cuánto tendrían que absorber los otros turnos, con la elección de qué turnos de qué máquinas reciben las piezas. Filtros: **Desde el mes** y **Hasta el mes** (sin elección, los meses completos antes del actual: 2 por defecto en *Parámetros del sistema › Simulador de turnos*; hasta 12 meses), línea de producto y proceso. Cada proceso tiene su bloque, y piezas, objetivos y OEE de procesos diferentes nunca se suman.
- **Números del proceso, por día productivo** (día con producción en el proceso): **Piezas buenas por día**, **OEE del proceso**, **Objetivo por día** (media de los objetivos diarios de *Objetivos de piezas* en los días con objetivo), **Demanda por día (ERP)** y **Capacidad por día**, con cuánto cubre la capacidad del objetivo y de la demanda. La demanda es la demanda mensual de las necesidades de ERP (sección 10) de las piezas hechas en el proceso, dividida por los días productivos de cada mes, o por los días con objetivo cuando son más (en un mes que todavía no terminó); una pieza sin producción en el período cuenta para el proceso de su máquina en *Materiales*, y los meses usados aparecen debajo del número.
- **Capacidad, OEE límite y holgura:** la capacidad de un turno es lo que haría con su **OEE límite** en las horas que ya trabajó: las piezas al 100 % (tiempo disponible ÷ tiempo de ciclo, como en la hoja de OEE) × OEE límite, o lo que ya hizo, si es más. El OEE límite es el mayor entre el valor de *Parámetros del sistema › Simulador de turnos* (85 % por defecto) y el OEE objetivo de la máquina; el campo **OEE límite (%)** cambia el límite solo en la simulación abierta. La **holgura** es lo que el turno todavía puede hacer hasta su OEE límite.
- **Quitar turnos y elegir quién absorbe:** marque **Quitar turno** en las filas de la tabla; se pueden quitar varios turnos a la vez. Las piezas buenas de cada turno quitado van a los otros turnos del mismo proceso con tiempo de ciclo, cada uno en proporción a su holgura y sin pasar de su OEE límite; la holgura dada a un turno quitado no se da de nuevo a otro. Para elegir los responsables, marque **Recibe piezas** en los turnos que van a absorber: en un proceso con algún turno marcado, solo los turnos marcados reciben las piezas, también los de la misma máquina del turno quitado, y los demás aparecen como *No marcado*; un turno quitado no recibe piezas. En un proceso sin turno marcado vale **Quién absorbe**: *Otras máquinas del proceso* deja fuera los turnos de la misma máquina y *Todos los turnos del proceso* los incluye a todos. Lo que no cabe en la holgura es el **déficit**. Una pieza con tiempo de ciclo por MAE solo va a las MAE que tienen tiempo para ella o que ya la hicieron en el período, y sus piezas se convierten por el tiempo de ciclo de la MAE que las recibe: la holgura se mide en el tiempo de cada turno, y una pieza que ninguna otra MAE hace entra en el déficit.
- **Resultado de la simulación:** la franja con los *Turnos quitados en la simulación* y los *Turnos elegidos para absorber*; **Piezas a redistribuir por día**, **Absorbidas por día** (con la parte de las piezas), **Déficit por día** (también en turnos de producción por día y con las piezas que ninguna otra MAE hace) y **OEE de los turnos que absorben** antes → después, con el OEE que todos los turnos que pueden absorber (los marcados en **Recibe piezas**, cuando los haya) necesitarían para absorber todo; piezas buenas, capacidad y cobertura del objetivo y de la demanda aparecen como antes → después. En la tabla: turno con los días trabajados debajo, piezas buenas por día, parte del objetivo del día, OEE, OEE límite, holgura por día, las marcas **Quitar turno** y **Recibe piezas** (filas quitadas en rojo y marcadas para recibir en azul), cambio por día, **OEE necesario** (barra con el OEE actual, el aumento y la marca del límite) y la **Situación**: *Quitado*, *Absorbe*, *En el límite*, *Sin holgura*, *No marcado*, *No hace la pieza*, *Misma máquina*, *Sin tiempo de ciclo* o *Sin turno*. El gráfico muestra las piezas buenas por día de cada máquina por turno, lo absorbido encima y lo quitado al lado.
- **Origen de los datos del simulador:** hojas de OEE e historial importado (como en los indicadores de producción), *Objetivos de piezas*, OEE objetivo de las máquinas y demanda mensual de las necesidades de ERP. La simulación no guarda nada: la dirección de la página guarda los filtros y las marcas de **Quitar turno** y **Recibe piezas**, y **Borrar la simulación** las quita todas.

## 20. Indicador de necesidades

**Indicadores › Necesidades** (`/indicators/requirements`) tiene una página por familia, configurada en *Administración › Familias (necesidades)* (nombre, columnas, familia de los materiales, serie del disco, área de abastecimiento vinculada, orden, activa y grupos del AD que la ven).

- **Columnas:** Backlog, CW, CW+1, CW+2 (semanas de lunes a domingo), stock en los almacenes de la familia, **Visual** (Debajo, Dentro, Encima o Exótico) frente a Mínimo y Máximo y el stock a lo largo de la cadena OSU1 a OSU4 (tratado, mecanizado, serrado, materia prima), montada por la BoM y completada por la ERP_MD04.
- **Mínimo y máximo:** del cálculo de kanban de cada loop en el mes de su última configuración de parámetros (la cabecera dice el mes); un material dividido suma las partes. Los filtros de año y mes solo filtran las necesidades.
- **Sin tarjetas en el mes:** suma = backlog + resto del mes + 2 meses siguientes; media = suma ÷ 3; día = media ÷ 20; mínimo = 4 días y máximo = 7 días, redondeados hacia arriba hasta par. Aparece con **≈**. Por debajo del 5 % de la suma de la página, el material queda Exótico. Estos números son los valores estándar de *Parámetros del sistema › Indicador de necesidades*, donde también están los almacenes de las columnas, las posiciones de las páginas y las descripciones y elementos MRP que se dejan fuera.
- **Área de abastecimiento de la familia:** con área, solo aparecen los materiales con ciclo de control en ella.
- **Acceso:** una familia sin grupos la ven todos los que abren el indicador; con grupos, solo sus miembros.

## 21. Confirmaciones

**Indicadores › Confirmaciones** (`/indicators/confirmations`) compara las piezas confirmadas en ERP (ERP_MSEG) con las piezas buenas del OEE, por máquina, día y part number (diferencia = ERP − OEE), con las mayores diferencias primero. La máquina de cada fila de la ERP_MSEG viene del OEE (la máquina que registró el material en el día, si no la que más lo registró, si no la registrada); cargue antes el historial de OEE.

## 22. Administración

**Administración** (`/admin`) es solo para superadministradores. Todo cambio va al registro de auditoría y vale sin nueva publicación.

| Pestaña | Función |
|---|---|
| Resumen | Grupos, plantas, reglas, últimos cambios y accesos directos |
| Grupos | Grupos internos y creados, Object ID, poderes, departamentos, familias, plantas y *Grupos del AD sin vínculo* (sección 3) |
| Departamentos y familias | Departamentos, familias y controladores MRP (sección 2) |
| Acceso a las pantallas | Matriz pantalla × grupo: Estándar, Sin acceso, Ver o Editar |
| Permisos de importación | Matriz tarjeta × grupo de las Importaciones; sin elección vale la regla estándar |
| Filtros por campo | Valores permitidos y visualización de cada filtro (familia, almacén, controlador MRP, cliente, proceso, línea de producto, loop, máquina, elemento MRP), por pantalla y grupo; vale también para las exportaciones |
| Familias (necesidades) | Páginas del indicador de necesidades (sección 20) |
| Máquinas y procesos | Proceso y PDCL de cada máquina en los indicadores, incluidas las que solo existen en el historial de OEE |
| Material terminado | Regla que decide qué es material terminado (vea abajo) |
| Cajas por MRP | Controladores liberados para las cajas virtuales (sección 15) |
| Columna Tipo por MRP | Controladores que muestran la columna Tipo (sección 14) |
| Plantas | Plantas, planta por defecto y huso horario |
| Vínculos con planta | Pone materiales, máquinas, loops y áreas en una planta |
| Parámetros del sistema | Límites, plazos, listas y palabras de negocio usados por las pantallas (vea abajo) |
| Carruseles de indicadores | Secuencias de diapositivas de indicadores para las TV (vea abajo) |
| Terminal | Registro de ejecución en vivo (sección 23) |
| Ajustes | Aviso arriba, pie de página, retención, fecha y hora |
| Simular un grupo | Muestra la plataforma como la ven los miembros de un grupo; no se puede cambiar nada hasta *Terminar la simulación* |

**Material terminado** (`/admin/finished-materials`): la regla que decide qué materiales son productos terminados, usada en Cálculos, Secuenciación, Distribución en las máquinas, Línea de tiempo y Programación.

- **Campos:** prefijos del número (hasta 30, separados por comas), *Ignorar las letras al inicio del código* (R902… se lee como 902…), otras expresiones (hasta 30, una por línea; `*` vale por cualquier carácter y `?` por exactamente uno, con al menos dos letras o dígitos), palabras de material en proceso (hasta 60; mayúsculas, minúsculas y acentos no importan) y las listas de materiales siempre terminados y nunca terminados (hasta 500 cada una, con o sin las letras iniciales).
- **Orden:** lista nunca terminado › lista siempre terminado › palabra de material en proceso en la descripción (no terminado) › prefijo › expresión; cualquier otro material no es terminado.
- **Comprobar un material** explica, con la regla guardada, por qué un código es terminado o no; **Materiales conocidos** cuenta los terminados del maestro de materiales y de las necesidades (ERP_MD04).
- **Guardar:** los valores erróneos se rechazan y no se guarda nada; la regla necesita al menos un prefijo, una expresión o un material siempre terminado. Tras guardar, la pantalla lista los materiales que pasaron a ser terminados y los que dejaron de serlo, y la distribución y los cálculos usan la nueva regla al momento.
- **Regla estándar,** mientras no se guarde ninguna regla: prefijos 90 y 91, letras iniciales ignoradas y las palabras de material en proceso (UNFINISH, TRATAD, TREATED, PRÉ-USINAD, PRE MACH, MACH&…).

**Parámetros del sistema** (`/admin/parameters`): los valores de negocio que usan las pantallas (límites, plazos, listas y palabras) se cambian aquí, sin editar el código ni publicar una versión nueva. La vista general muestra las 10 secciones, cuántos parámetros tiene cada una y cuántos tienen valor propio.

| Sección | Qué ajusta |
|---|---|
| Cálculo de kanban | Parte de la clase Define, rango aceptado del Pareto, días del historial de OEE, mayor desviación de la demanda, días laborables sin calendario, capacidad nominal y OEE de una máquina sin valor propio, y POT y RT1 a RT6 propuestos para parámetros nuevos |
| Indicador de necesidades | Meses, días y límites de la estimación (≈), elementos MRP que no son demanda, descripciones que se dejan fuera, almacenes de las columnas y de la materia prima, posiciones de las páginas de Pintura, válvulas, motores A2F y bombas A10, porciones del gráfico circular y filas de la lista lateral |
| Programación, notas y cajas | Horizontes ofrecidos y el horizonte por defecto, elementos MRP de las líneas de montaje y de exportación, longitud de la nota y límites de las cajas virtuales y de la recepción |
| Secuenciación, rampas y etapas | Días de urgente y de atención, palabras de material premecanizado y tratado, próximas tarjetas de una máquina, niveles y componentes de la BoM en una tarjeta, posiciones de la rampa, tarjetas por posición y niveles del saldo y de los líderes de familia |
| Datos de ERP y tamaños | Categorías de kanban (PKHD-RKSTA), áreas de abastecimiento por material, niveles y componentes de la BoM de un kanban, tamaños nominales y sus equivalencias y palabras de los componentes |
| Palabras de familia | Palabras de la descripción que dan la familia de un material y de las necesidades |
| OEE e indicadores | OEE en verde y en amarillo, part numbers por hora de la hoja de OEE, nuevo intento de guardar la hoja, meses de las estadísticas de OEE, palabras de los procesos de montaje, procesos con barra y objetivo propios y límites del archivo del historial de OEE |
| Panel de TV y carruseles | Intervalo de la consulta, lectura completa, mayor espera sin conexión, intervalo entre inicios de sesión, puntero oculto, tiempo estándar de una diapositiva y alturas de los gráficos |
| Simulador de turnos | Meses leídos cuando no se elige ningún mes y el OEE hasta el cual un turno absorbe las piezas de un turno quitado (vale el OEE objetivo de la máquina cuando es mayor) |
| Listas y límites | Filas por página de los datos maestros y de las listas de ERP, filas de Kanbans en ERP, de la vista previa de archivos, de la BoM, de la consulta SQL, de los vínculos con planta y de las confirmaciones, clientes en los filtros, pestañas guardadas en la barra superior y grupos del AD sin vínculo |

- **Cada parámetro** muestra el valor en uso, el estándar (*Estándar:*), la unidad y la marca *Valor propio* cuando se cambió; cada sección dice en qué pantallas se usan los valores (*Se usa en:*), con los enlaces.
- **Listas:** un valor por línea (las comas también separan); pares con el formato `nombre = valor`, uno por línea. Un campo vacío vuelve al estándar.
- **Guardar parámetros** comprueba todos los campos de la sección antes de grabar. Un valor que no es número, que debe ser entero o que está fuera del rango no guarda nada: la pantalla avisa *No se guardó nada. Corrija los campos de abajo.* y cada campo dice qué corregir, con el valor escrito. La sección también compara los valores entre sí: la OEE en amarillo empieza por debajo de la OEE en verde, el horizonte abierto por defecto es uno de los horizontes ofrecidos y los límites mínimos no superan los máximos.
- **Restaurar los valores estándar** devuelve la sección entera a los estándares.
- **Cuándo vale:** el cambio llega a todas las pantallas en pocos segundos, sin reiniciar nada (cada servicio recibe los parámetros con la política de acceso, renovada cada 5 s); el Panel de TV y los carruseles abiertos toman los tiempos nuevos solos. Cada grabación va al registro de auditoría.
- **Números de este manual:** los números citados en las otras secciones para estos elementos (el rango de 70 a 90 % del Pareto, las rampas de 12 casillas con 5 tarjetas, las notas de 2000 caracteres, las 500 cajas a la vez, los colores de la OEE, la estimación de las necesidades y los tiempos del Panel de TV, por ejemplo) son los valores estándar.
- **Fuera de esta pantalla:** contraseñas y secretos, la conexión con el MySQL y el TLS, el inicio de sesión, los Object IDs de los grupos internos y los ajustes de infraestructura quedan en las variables de entorno (sección 29); el formato de los archivos de ERP y de las hojas de cálculo, el SQL y la disposición de las pantallas quedan en el código.

**Carruseles de indicadores** (`/admin/carousels`): los carruseles que las TV muestran en *Indicadores › Carruseles*.

- **Crear:** dé un nombre al carrusel (hasta 80 caracteres; un nombre que ya existe, aunque cambien las mayúsculas, se rechaza) y añada las diapositivas, hasta 40 por carrusel.
- **Carrusel:** nombre, *Tiempo de cada diapositiva* (5 a 600 s; vacío = el tiempo estándar de *Parámetros del sistema*, 20 s) y *Activo (aparece en Indicadores › Carruseles)*. Un carrusel desactivado no aparece en la lista y no se abre.
- **Diapositiva:** indicador, título en pantalla (vacío = el nombre del indicador), área (Mecanizado o Montaje y prueba), período, tiempo en pantalla (5 a 600 s; vacío = el tiempo del carrusel) y los filtros de línea de producto, proceso y máquina (vacío = todos). La pantalla muestra solo los campos que usa el indicador.
- **Indicadores:** Panel completo (OEE por máquina, piezas buenas y la producción del mes, como en el Panel de TV), Producción por día (piezas buenas de cada día por turno, o por proceso, con la línea del objetivo), OEE por máquina (un medidor por máquina y un total por proceso), Piezas buenas frente al objetivo (un medidor por proceso), OEE por día (un gráfico por proceso frente al objetivo de OEE), Pérdidas por máquina (minutos de parada programada, preparación y desvíos técnicos y organizativos), Hora por máquina, Part numbers, Producción por mes (mecanizado) y Preparación por día (montaje).
- **Períodos:** Mes actual, Últimos 7 días (dentro del mes), Ayer y Hoy. Producción por día y OEE por día muestran siempre el mes actual, y Producción por mes, el año.
- **Orden y eliminación:** **Subir** y **Bajar** cambian el orden; **Quitar diapositiva** retira una diapositiva; **Eliminar carrusel** borra el carrusel con sus diapositivas.
- **Abrir el carrusel** abre la pantalla de la TV en una pestaña nueva, y **Tiempos y tamaños** lleva a la sección *Panel de TV y carruseles* de los parámetros. Todo cambio llega solo a las TV abiertas (sección 19).

## 23. Auditoría, terminal y retención

- **Registro de auditoría** (*Auditoría y retención*, solo administradores): todo cambio, petición rechazada (401/403) y descarga de datos, con cuándo, método, ruta y resultado. Exporta a Excel.
- **Terminal** (`/admin/terminal`): cada pantalla, acción, error e inicio del programa se convierte en una fila (`app_log`), con filtros por nivel, tipo y texto. Las direcciones de correo electrónico se enmascaran.
- **Retención:** rutina diaria del servicio de actividad; auditoría `RELOWISA_AUDIT_MONTHS` meses (12 por defecto), terminal los días de *Administración › Ajustes* (90 por defecto); botón *Borrar ahora los datos vencidos*.

## 24. Privacidad: ningún dato personal

- No se graba ni se muestra ningún nombre, inicio de sesión, correo electrónico, EDV, dirección IP o ajuste por persona. La barra superior muestra solo los roles que vienen de los grupos.
- El acceso viene solo de los grupos del AD: pantallas, filtros, plantas y departamentos se conceden a grupos.
- Notas, marcas de Producido, cajas, reglas de NPK, dispositivos, rampas, procesos de las máquinas e importaciones guardan solo la fecha y la hora.
- Los códigos de grupos del AD sin vínculo guardan solo el código y el último día.
- La hoja de OEE guarda la cantidad de personas por cargo, nunca nombres.
- En cada arranque cada servicio revisa y borra cualquier dato personal encontrado en sus tablas (`forget_people` en `schema.py`).
- El texto libre de las notas es el único lugar donde alguien podría escribir un nombre.
- `tests/integration/test_no_personal_data.py` usa el sistema como dos personas y comprueba que nada de ellas queda en la base de datos.

## 25. Seguridad y cifrado

- **HTTPS:** en cloud provider, una petición en HTTP recibe 301 a HTTPS (menos `/health`), con HSTS.
- **MySQL:** TLS siempre, con el certificado y el nombre del servidor comprobados; cada conexión nueva comprueba `Ssl_version` y se rechaza sin TLS. `MYSQL_SSL_CA` indica un archivo de CA propio. En cloud provider, `MYSQL_SSL=0` se ignora.
- **Datos almacenados:** managed relational database cifra datos, copias de seguridad y registros con AES-256.
- **Cuadro Cifrado:** *Administración › Base de datos* muestra la conexión del navegador, la versión de TLS y el cifrado del MySQL, si el servidor exige TLS y los datos almacenados.
- **Cabeceras de seguridad** en toda respuesta: Content-Security-Policy, X-Content-Type-Options, X-Frame-Options, Referrer-Policy, Permissions-Policy, Cross-Origin-Opener-Policy y Strict-Transport-Security.
- **Entre servicios:** principal firmado con HMAC-SHA256, válido durante 5 minutos (sección 27).
- **Peticiones de otro sitio:** un POST con `Origin` de otro dominio se rechaza.
- **Contraseña de la base de datos:** en cloud provider, guardada en Key Vault y leída por la referencia `@Microsoft.KeyVault(...)` (`docs/tecnica/DEPLOY.md`).
- **Consulta SQL:** solo administradores, un único SELECT, en una transacción de solo lectura, como máximo 2.000 filas (límite de *Parámetros del sistema*).

## 26. Rex, el asistente de ayuda

**Rex** se abre desde la pestaña azul del borde derecho de todas las páginas. Responde cómo usar el sistema: primero con las guías paso a paso (unos 30 temas, en los 4 idiomas, empezando por la página actual) y, si no encuentra nada, con los pasajes de esta documentación que mejor coinciden con la pregunta, con enlaces a las páginas. No se genera nada y nada sale del programa; Rex no lee la base de datos. Límite de 20 preguntas por minuto. Código en `services/assistant/`.

## 27. Arquitectura de microservicios y gateway

La plataforma tiene siete microservicios detrás de un gateway. Solo el gateway es público.

| Servicio | Responsabilidad | Base de datos |
|---|---|---|
| `gateway` | Entrada única: estáticos, `/health`, HTTPS, cabecera de inicio de sesión, enrutamiento por ruta, cabeceras de seguridad, registro de las peticiones | ninguna |
| `identity` | Grupos, pantallas, filtros, plantas, departamentos, familias, controladores MRP, permisos de importación, ajustes, parámetros del sistema, simulación y la política de acceso | `relowisa_identity` |
| `planning` | Datos maestros, importaciones ERP, BoM, cálculo de kanban, distribución, secuenciación, programación, cajas, línea de tiempo e indicador de necesidades | `relowisa_planning` |
| `production` | Hojas de OEE, objetivos, áreas, indicadores de producción, Panel de TV, carruseles de indicadores, historial de OEE y confirmaciones | `relowisa_production` |
| `activity` | Auditoría, terminal y retención | `relowisa_activity` |
| `assistant` | Rex | ninguna |
| `portal` | Inicio, pestañas, acerca de, idioma, página de error, vista de las bases de datos y consulta SQL | ninguna |

- **Camino de una petición:** el gateway lee la cabecera de inicio de sesión, pregunta a identity qué pueden hacer los grupos (respuesta guardada 15 s), elige el servicio por la ruta y reenvía la petición con el principal firmado (HMAC-SHA256 con `RELOWISA_INTERNAL_SECRET`, válido durante 5 minutos). El servicio comprueba la firma antes de sus propias reglas de acceso.
- **Protecciones del gateway:** borra las cabeceras internas y de inicio de sesión que llegan del navegador y responde 404 a `/internal/*`.
- **Fallo cerrado:** sin identity, nadie entra. Cuando otro servicio se detiene, solo sus pantallas quedan fuera.
- **Datos:** cada servicio con datos tiene su base de datos y crea sus propias tablas; un servicio nunca lee las tablas de otro y pide lo que necesita por la API interna. Production guarda una copia de solo lectura de las máquinas, los materiales y la demanda mensual de planning (`ref_*`), actualizada en hasta 5 s; la demanda de cada año sigue en la copia cuando planning pasa a otro año. Los nombres de las tablas no se repiten, así que todos los servicios también pueden usar una sola base de datos.
- **Capas de cada servicio** (`services/<servicio>/<servicio>_service/`): `app.py` (monta el servicio), `api/` (rutas), `services/` (casos de uso), `domain/` (reglas puras), `repositories/` (SQL de sus propias tablas), `readers/` (hojas de cálculo), `presenters/` (datos para las pantallas), `clients/` (llamadas a otros servicios), `views/` (plantillas) y `schema.py` (tablas).
- **Biblioteca común** (`shared/relowisa_shared/`): `db` (MySQL con la interfaz de sqlite3, pool y TLS), `security`, `http` (cliente interno firmado), `web` (marco, estáticos, gráficos), `i18n`, `timekeeping`, `spreadsheets`, `events`, `privacy` y `parameters` (catálogo de los parámetros del sistema).
- **Parámetros del sistema:** el servicio identity guarda solo los valores cambiados (`app_settings`, claves `admin.param.*`) y los entrega con la política de acceso; cada servicio los lee con el catálogo de `relowisa_shared.parameters`, que tiene el tipo, el rango y el valor estándar de cada parámetro. Un valor ausente o no válido vale el estándar.
- **Reglas del código**, comprobadas por las pruebas: una responsabilidad por módulo; ningún estado compartido entre peticiones en atributos de función, `global` o contenedores de módulo; SQL solo en las tablas del propio servicio; sin comentarios en el código.
- **Ejecución:** en el managed web hosting platform los siete servicios funcionan en un proceso gunicorn (1 worker, `RELOWISA_THREADS` hilos, 8 por defecto), con las mismas firmas y reglas; en Docker Compose o Container Apps, un contenedor por servicio. Detalles en `docs/tecnica/ARQUITETURA.md`.

## 28. Base de datos MySQL

- **Servidor:** managed relational database – servidor flexible (MySQL 8.4), `utf8mb4` con intercalación `utf8mb4_0900_as_cs`.
- **Modos:** una base de datos por servicio (`relowisa_<entorno>_<servicio>`, cada una con su usuario) o una base de datos compartida por todos los servicios (`MYSQL_DATABASE` igual en todos), que es el modo del Web App.
- **Conexión:** `relowisa_shared.db` abre las conexiones (pool, TLS comprobado, huso de la sesión = huso de la planta por defecto) y traduce el SQL de los servicios al MySQL.
- **Esquema:** al arrancar, cada servicio crea las tablas y columnas que faltan en su base de datos.
- **Organización de las bases de datos:** `python -m tools.database_split --source <base>` muestra el plan; `--apply` copia las tablas de una base única a las bases de los servicios (`--replace` vuelve a copiar encima), y `--mode shared --apply` prepara la base única para todos los servicios. La base de origen nunca se cambia.
- **Copia de seguridad:** copias automáticas y restauración a un punto en el tiempo de cloud provider (*Backup and restore*); para una copia suelta, `mysqldump --databases` desde un ordenador permitido en el firewall.
- **Red:** el firewall permite solo las IPs de salida del Web App (o del entorno de Container Apps) y los ordenadores autorizados; la alternativa más cerrada es la red virtual con punto de conexión privado.
- El único archivo SQLite que abre la plataforma es el mes del historial de OEE enviado en Importaciones, borrado después de la lectura.

Paso a paso en `docs/tecnica/MYSQL.md`.

## 29. Instalación, ejecución y variables de entorno

Con Docker (un contenedor por servicio y un MySQL 8.4 con una base de datos por servicio):

```bash
cp .env.example .env                  # cambie las contraseñas y el RELOWISA_INTERNAL_SECRET
docker compose up -d --build --wait   # http://localhost:8000
```

Sin Docker (los siete servicios en un proceso, todos en la base de datos de `MYSQL_DATABASE`):

```bash
pip install -r requirements.txt
MYSQL_HOST=127.0.0.1 MYSQL_DATABASE=demo_development MYSQL_USER=relo MYSQL_PASSWORD=relo MYSQL_SSL=0 python -m tools.dev_server   # http://127.0.0.1:8000
```

Dependencias principales: `bottle`, `gunicorn`, `PyMySQL`, `certifi`, `cryptography`, `pandas`, `openpyxl` y `python-calamine`.

| Variable | Significado | Por defecto |
|---|---|---|
| `MYSQL_HOST`, `MYSQL_PORT` | Servidor MySQL (obligatorio en los servicios con base de datos) | —, `3306` |
| `MYSQL_DATABASE` | Base de datos del servicio, o la base compartida | `relowisa` |
| `MYSQL_USER`, `MYSQL_PASSWORD` | Inicio de sesión en MySQL (en cloud provider, la contraseña por la referencia de Key Vault) | — |
| `MYSQL_SSL`, `MYSQL_SSL_CA` | TLS (`1`; `0` solo fuera de cloud provider) y archivo de CA propio | `1` |
| `MYSQL_TIMEZONE` | Huso de la sesión, solo cuando el de la planta por defecto no se puede leer | — |
| `RELOWISA_AUTH` | `azure`, `dev` u `off` (sección 3) | `azure` en cloud provider, si no `off` |
| `RELOWISA_DEV_GROUPS` | Grupos del modo `dev`, separados por coma | — |
| `RELOWISA_GROUP_IDS` | `NOMBRE=object id;...` de los grupos internos (identity) | — |
| `RELOWISA_TRUST_HEADER` | `1` en el gateway detrás de la autenticación integrada de Container Apps | — |
| `RELOWISA_INTERNAL_SECRET` | Secreto de las firmas, igual en todos los contenedores (un proceso genera el suyo) | — |
| `RELOWISA_<SERVICIO>_URL` | Dirección interna de cada servicio | `http://<servicio>:8000` |
| `RELOWISA_THREADS` | Hilos de gunicorn | `8` |
| `RELOWISA_AUDIT_MONTHS` | Retención del registro de auditoría | `12` |
| `RELOWISA_POLICY_TTL`, `RELOWISA_MAPS_TTL` | Segundos de caché de la política y de los mapas de departamento | `5`, `10` |
| `RELOWISA_WARMUP` | `0` desactiva la preparación de las cachés al arrancar | `1` |
| `RELOWISA_HOST`, `PORT`, `RELOWISA_DEBUG` | Servidor de desarrollo | `127.0.0.1`, `8000`, `0` |

La lista completa está en `docs/tecnica/DEPLOY.md`.

## 30. Despliegue en cloud provider

- **Web App (App Service), un proceso:** comprima el **contenido** de la carpeta del proyecto (`wsgi.py`, `gunicorn.conf.py` y `requirements.txt` en la raíz del zip, sin `node_modules`, `coverage` ni `tests`) y publíquelo por el Deployment Center. Comando de inicio: `gunicorn -c gunicorn.conf.py wsgi:app`. El `wsgi.py` de la raíz monta los siete servicios en un proceso (`tools/web_app`) sobre la base de datos de `MYSQL_DATABASE`. Prepare la base una vez con `python -m tools.database_split --source <base> --mode shared --apply`.
- **Container Apps, un contenedor por servicio:** cada servicio es una imagen del mismo `Dockerfile` (`--build-arg SERVICE=<servicio>`); el gateway con entrada externa y autenticación integrada, los demás con entrada interna en el puerto 8000, todos con el mismo `RELOWISA_INTERNAL_SECRET`.
- **Ajustes recomendados:** HTTPS Only, TLS mínimo 1.2, autenticación exigida (inquilino único), contraseña de la base de datos en Key Vault, FTP y SCM Basic Auth desactivados, firewall del MySQL sin IPs personales, alertas del Activity Log.
- **Entornos:** publique primero en el Web App de desarrollo, compruebe y después publique en el de producción.

Paso a paso, variables y cómo volver a una publicación anterior: `docs/tecnica/DEPLOY.md`.

## 31. Pruebas y calidad

- **Backend:** `MYSQL_HOST=… MYSQL_USER=… MYSQL_PASSWORD=… python tests/run_tests.py`. Cada archivo de prueba se ejecuta en su proceso y en su base de datos `relowisa_t_*`, borrada al final; cobertura en `coverage/coverage.xml`, con un mínimo del 75 %.
- **Integración:** los servicios arrancan en un proceso detrás del gateway real (`tests/support/stack.py`), así que cada petición pasa por el mismo enrutamiento, firma y acceso que en producción.
- **Reglas:** `tests/unit/test_code_rules.py` y `tests/unit/test_table_ownership.py`.
- **Frontend:** `npm ci && npm run coverage` (jsdom y c8, mínimo del 25 %).
- **CI:** `.github/workflows/ci.yml` (backend en MySQL 8.4, frontend, Ruff, Bandit, los siete servicios en Docker Compose y SonarCloud).

Detalles en `docs/tecnica/QUALIDADE.md`.

## 32. Solución de problemas

| Síntoma | Causa y acción |
|---|---|
| "Sin acceso" | La cuenta no está en ningún grupo reconocido; revise el Object ID del grupo y cierre la sesión en `/.auth/logout` |
| Un grupo nuevo no da acceso | Falta el Object ID en *Administración › Grupos*; vea *Grupos del AD sin vínculo* |
| Pantallas sin datos de un departamento | El grupo no tiene el departamento, o el registro está en otro departamento (sección 2) |
| BoM vacía | Las cinco tablas obligatorias deben estar cargadas |
| Material sin tamaño nominal | Sin hoja de ruta, o ni él ni un ascendiente tiene un tamaño válido en la descripción |
| Demanda vacía en un mes | Ningún elemento de demanda en la ERP_MD04 ese mes |
| Material sin máquina en la distribución | Ninguna máquina acepta el tamaño o la subcategoría o tiene dispositivo libre; el motivo aparece en la línea |
| Un servicio no arranca | Falta `MYSQL_HOST`, o el firewall o el TLS del MySQL rechazan la conexión; vea el registro del Web App |
| "Service unavailable" | El servicio de la pantalla está detenido; las demás pantallas siguen funcionando |
| Material fuera del cálculo, de la Programación o de la Línea de tiempo | La regla de material terminado lo deja fuera; revíselo en *Administración › Material terminado › Comprobar un material* |
| Panel de TV con *Sin conexión, reintentando* | La TV perdió la red o el servicio de producción está detenido; los números quedan en pantalla y el panel vuelve solo |
| Panel de TV detenido en el inicio de sesión de Microsoft | La sesión venció y el inicio de sesión pidió la cuenta; inicie sesión de nuevo en el navegador de la TV y responda **Sí** a *¿Quiere mantener la sesión iniciada?* |
| Parámetro guardado y la pantalla igual | El cambio llega en pocos segundos; recargue la página |
| *No se guardó nada. Corrija los campos de abajo.* en Parámetros del sistema | Un campo está fuera del rango o contradice otro de la sección; corrija los campos marcados y guarde de nuevo |
| Carrusel fuera de la lista o *Carrusel no encontrado o desactivado.* | El carrusel no está *Activo* en *Administración › Carruseles de indicadores* |
| Diapositiva con *Todavía no hay datos de producción para esta diapositiva* | No hay hoja de OEE ni historial para el área, el período y los filtros de la diapositiva; los números aparecen solos cuando los haya |

## 33. Documentación técnica

En `docs/tecnica/` (en portugués): requisitos e historias de usuario (`REQUISITOS.md`), arquitectura con diagramas C4 (`ARQUITETURA.md`), despliegue (`DEPLOY.md`), base de datos MySQL (`MYSQL.md`) y calidad y pruebas (`QUALIDADE.md`).
