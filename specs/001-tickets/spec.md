# 001 · Crear y consultar tickets

Historia de origen: [MDA-1 — Crear y consultar tickets](../../README.md#historias-cargadas-en-jira).

Acuerdos aplicables: [constitución](../../constitution.md).
Orden y estado de las fases: [backlog](../backlog.md).
Estado: T01–T16 completadas y aprobadas; revisión humana de la fase aprobada
por el usuario el 23/12/2026. Fase integrada en `main` mediante el
[PR #2](https://github.com/ltorres-ultraip/harness-engineering-danaide-grupo-07/pull/2).
Evidencias en
[tareas](tasks.md) y [revisión humana](merge-request.md#revisión-humana).

## Contexto

El equipo de soporte necesita registrar solicitudes y encontrar tickets para
atenderlos. Esta fase establece la creación y consulta de tickets de la API
interna, con autenticación y permisos desde el inicio. Todos los datos son
sintéticos y no se permite ingresar información confidencial.

Los niveles 1, 2 y 3 representan niveles de soporte. Son independientes de la
prioridad: un ticket crítico también comienza en el nivel de soporte 1.

### Roles y permisos

| Rol autenticado | Crear | Consultar por identificador, listar y buscar |
| --- | --- | --- |
| Soporte y producto | Sí | Sí, sobre todos los tickets |
| Operaciones | No | Sí, sobre todos los tickets |
| Ingeniería | Sí | Sí, sobre todos los tickets |

### Identidades y credenciales sintéticas

Cada usuario de prueba tendrá una identidad sintética, uno de los tres roles
acordados y un token individual. Las identidades, sus roles y sus credenciales
se proveerán mediante configuración externa al repositorio. El rol se obtiene
de esa configuración; quien hace la solicitud no puede elegir sus permisos.
Las credenciales se usan para autenticarse, nunca como contenido de tickets ni
en los logs.

Los tokens tendrán una vigencia configurable, fijada en **24 horas desde su
emisión** para esta fase. Al cumplirse ese plazo, el token deja de ser válido.
Su uso y los reinicios del servicio no extienden ni reinician la vigencia
original. La precisión de minuto de las fechas de tickets no extiende el plazo
de las credenciales.

El reemplazo será manual: el operador emite y entrega un token nuevo, actualiza
la configuración y reinicia las instancias del servicio. El nuevo token tiene
su propio momento de emisión y plazo de vigencia. Para revocar anticipadamente
un token, el operador lo retira de la configuración y reinicia todas las
instancias; la revocación es efectiva después de ese reinicio. Reiniciar sin
retirar el token no lo revoca. Esta fase no incluye login, renovación automática
ni funcionalidades de administración de usuarios o roles.

### Campos del ticket

| Campo | Regla en esta fase |
| --- | --- |
| Cliente | Obligatorio; identificador sintético del cliente de hasta 255 caracteres. |
| Categoría | Obligatoria; texto libre de hasta 255 caracteres. |
| Prioridad | Obligatoria; uno de los valores `crítica`, `alta`, `media`, `baja`. Corresponden a P1, P2, P3 y P4, respectivamente. |
| Título | Obligatorio; texto no vacío de hasta 200 caracteres. |
| Descripción | Obligatoria; texto no vacío de hasta 32.767 caracteres. |
| Identificador | Único; generado al crear el ticket y utilizado para consultarlo. |
| Fecha de creación | Registrada por el sistema al crear el ticket, en la zona horaria argentina de Buenos Aires (`America/Argentina/Buenos_Aires`), con precisión de minuto. |
| Estado | Inicialmente abierto. |
| Nivel de soporte | Inicialmente 1, cualquiera sea la prioridad. |
| Asignación | Inicialmente sin asignar. |

Los campos de entrada obligatorios no pueden omitirse ni contener valores
vacíos. Para los campos de texto, un valor compuesto solo por espacios se
considera vacío. Identificador, fecha de creación y valores iniciales de estado,
nivel y asignación los establece el sistema.

Los límites se cuentan en caracteres del texto, no en bytes. Los textos que
superen su máximo se rechazan, sin truncarlos para que cumplan el límite.

El carácter NUL (`U+0000`) no es válido en ningún campo de entrada del ticket,
ni solo ni dentro de otro texto. Su presencia rechaza la creación con 422,
identificando el campo, sin registrar el ticket ni eliminar o sustituir el
carácter recibido. Esta regla se aplica con cualquier motor de persistencia.

### Consulta y búsqueda

Se puede consultar un ticket por su identificador o listar tickets. El listado
admite filtros combinables por cliente, categoría, prioridad y rango de fecha de
creación, además de búsqueda por texto en título o descripción.

Los filtros por cliente y categoría encuentran coincidencias parciales, sin
distinguir mayúsculas y minúsculas. Por ejemplo, `DEMO` encuentra al cliente
`cliente-demo-01`. La prioridad se filtra por uno de sus valores admitidos.

Los filtros por cliente, categoría y prioridad son opcionales e independientes:
omitir uno no impide consultar usando los otros. Si se envía alguno vacío o
compuesto solo por espacios, la consulta se rechaza indicando el parámetro.
Los filtros de texto no vacíos se usan tal como se reciben, sin recortarlos.
El carácter NUL (`U+0000`) tampoco es válido en los parámetros de consulta,
incluidos los filtros de cliente, categoría, prioridad y fechas y la búsqueda
`q`: se rechaza la consulta con 422, identificando el parámetro, antes de
consultar la persistencia y con la misma regla para cualquier motor.

Los filtros de fecha usan la misma zona horaria y precisión de minuto que la
fecha de creación. Los extremos desde y hasta son inclusivos y pueden usarse
por separado: solo desde incluye los tickets desde ese minuto en adelante;
solo hasta incluye los tickets hasta ese minuto inclusive. Si no se indica
ningún extremo, no se restringe por fecha. Un rango 10:30–11:00 incluye los
tickets de ambos minutos y excluye los de 10:29 y 11:01. Las fechas inválidas
y un desde posterior a hasta se rechazan.

Contrato de fechas aprobado para T11: los parámetros opcionales `desde` y
`hasta` reciben fecha y hora ISO 8601 con zona horaria explícita. Se convierten
a `America/Argentina/Buenos_Aires` y se normalizan al inicio del minuto antes
de filtrar o comparar los extremos. Omitir un parámetro no restringe ese extremo;
enviarlo vacío, con solo espacios, con una fecha inválida o sin zona produce
422 indicando el parámetro. Si `desde` supera `hasta` después de normalizar,
el error 422 identifica `hasta`. Dos instantes del mismo minuto normalizado
constituyen un rango válido, aunque sus segundos estén en orden inverso.

Las condiciones de distintos filtros se combinan con **Y**. La búsqueda textual
encuentra coincidencias parciales, sin distinguir mayúsculas y minúsculas, en el
título **o** en la descripción. Cuando se combina con filtros, debe cumplir
también todos esos filtros.

Contrato de búsqueda aprobado para T12: el parámetro opcional `q` contiene el
texto a buscar en título o descripción. Omitirlo no restringe por texto;
enviarlo vacío o compuesto solo por espacios produce 422 indicando `q`, igual
que los filtros de cliente y categoría. El texto no vacío se usa tal como se
recibe, sin recortarlo.

El listado se ordena del más reciente al más antiguo; cuando coincida la fecha
de creación, se desempata por identificador ascendente. El desempate establece
un orden estable para un conjunto fijo de tickets; no representa el orden real
de creación dentro del mismo minuto.

Las páginas se numeran desde 1 mediante `page`, cuyo valor por defecto es 1.
El tamaño se indica mediante `page_size`, con 20 tickets por defecto y valores
enteros admitidos entre 1 y 100. El número de página debe ser un entero mayor o
igual a 1. El listado informa siempre el total de resultados que cumplen la
consulta antes de paginar. Una página posterior a la última devuelve una lista
vacía como respuesta exitosa, conservando ese total.

Por ejemplo, con 45 coincidencias y páginas de 20, las páginas 1, 2 y 3 devuelven
20, 20 y 5 tickets; la página 4 devuelve cero tickets. Todas informan total 45.
Una consulta sin coincidencias devuelve una lista vacía y total cero. Estas
reglas pueden revisarse actualizando primero este spec.

## Historias de usuario

- **H1 · Crear:** como integrante de soporte y producto o de ingeniería, quiero
  crear un ticket con los datos obligatorios para registrar una solicitud.
- **H2 · Consultar:** como usuario de cualquiera de los tres roles, quiero
  consultar un ticket por su identificador para conocer sus datos y situación
  inicial.
- **H3 · Buscar:** como usuario de cualquiera de los tres roles, quiero combinar
  filtros y búsqueda textual y recorrer resultados paginados para localizar
  tickets.
- **H4 · Controlar el acceso:** como responsable del servicio, quiero que las
  operaciones exijan autenticación y respeten los permisos acordados.

Todas estas historias desarrollan el alcance de MDA-1.

## Criterios de aceptación en EARS

Cada criterio `R<n>` debe contar con al menos un test, escrito antes de su
implementación, según la constitución.

### Acceso

- **R1 — H4:** Cuando una solicitud de creación o consulta carezca de una
  autenticación válida, incluido un token ausente, inválido, vencido o revocado,
  el sistema deberá rechazarla con un error claro de autenticación, sin crear
  tickets ni revelar sus datos.
- **R2 — H4:** Cuando un usuario autenticado no tenga permiso para la operación
  solicitada según la matriz de roles, el sistema deberá rechazarla con un error
  claro de permisos, sin ejecutarla ni revelar datos del ticket.
- **R3 — H4:** Cuando un usuario de soporte y producto o de ingeniería solicite
  crear un ticket con datos válidos, el sistema deberá permitir la creación.
- **R4 — H2, H3, H4:** Cuando un usuario de cualquiera de los tres roles solicite
  consultar, listar o buscar tickets, el sistema deberá permitir la consulta
  sobre todos los tickets que cumplan sus condiciones de búsqueda.

### Creación y validación

- **R5 — H1:** Cuando un usuario autorizado solicite crear un ticket con cliente,
  categoría, prioridad, título y descripción válidos, el sistema deberá
  registrar el ticket y devolver sus campos de entrada y los campos generados.
- **R6 — H1:** Cuando se cree un ticket, el sistema deberá asignarle un
  identificador único y registrar su fecha de creación en la zona horaria
  argentina de Buenos Aires, con precisión de minuto.
- **R7 — H1:** Cuando se cree un ticket, el sistema deberá establecerlo como
  abierto, en el nivel de soporte 1 y sin asignar, independientemente de su
  prioridad.
- **R8 — H1:** Si falta un campo obligatorio, un campo obligatorio está vacío,
  un texto obligatorio contiene solo espacios o un campo de entrada contiene
  NUL (`U+0000`), el sistema deberá rechazar la creación, indicar el campo
  inválido y no registrar el ticket.
- **R9 — H1:** Si el cliente o la categoría superan 255 caracteres, el título
  supera 200 o la descripción supera 32.767, el sistema deberá rechazar la
  creación, indicar el campo y el límite incumplido y no registrar el ticket,
  sin truncar el contenido recibido.
- **R10 — H1:** Si la prioridad no pertenece a `crítica`, `alta`, `media` o
  `baja`, el sistema deberá rechazar la creación, indicar los valores admitidos y
  no registrar el ticket.

### Consulta por identificador

- **R11 — H2:** Cuando un usuario autorizado consulte el identificador de un
  ticket existente, el sistema deberá devolver sus campos registrados,
  incluidos identificador, fecha de creación, estado, nivel y asignación.
- **R12 — H2:** Cuando un usuario autorizado consulte un identificador
  inexistente, el sistema deberá devolver un error claro que indique que el
  ticket no existe.

### Listado, filtros y búsqueda

- **R13 — H3:** Cuando un usuario autorizado liste tickets sin filtros ni texto
  de búsqueda, el sistema deberá devolver los tickets según el orden y la
  paginación establecidos.
- **R14 — H3:** Cuando un usuario autorizado liste tickets con un filtro por
  cliente, categoría o prioridad, el sistema deberá devolver únicamente tickets
  cuyo campo cumpla el filtro solicitado: coincidencia parcial sin distinguir
  mayúsculas para cliente y categoría, e igualdad de valor para prioridad.
- **R15 — H3:** Cuando un usuario autorizado liste tickets con un rango de fecha
  de creación válido, el sistema deberá devolver únicamente tickets cuya fecha
  de creación pertenezca al rango solicitado, con zona horaria argentina de
  Buenos Aires y precisión de minuto, incluyendo los extremos indicados y
  admitiendo desde o hasta por separado.
- **R16 — H3:** Cuando un usuario autorizado busque texto, el sistema deberá
  devolver tickets cuyo título o descripción contenga ese texto como
  coincidencia parcial, sin distinguir mayúsculas y minúsculas.
- **R17 — H3:** Cuando un usuario autorizado combine filtros y búsqueda
  textual, el sistema deberá devolver únicamente tickets que cumplan todas las
  condiciones solicitadas, conservando la alternativa entre título y
  descripción para la coincidencia textual.
- **R18 — H3:** Cuando se devuelva un listado, el sistema deberá ordenar sus
  resultados por fecha de creación del más reciente al más antiguo y, cuando
  coincida esa fecha, por identificador ascendente.
- **R19 — H3:** Cuando se solicite un listado omitiendo el tamaño o el número de
  página, el sistema deberá aplicar a cada parámetro omitido su valor por
  defecto: tamaño de 20 tickets y número de página 1, respectivamente.
- **R20 — H3:** Cuando se solicite un tamaño de página válido entre 1 y 100, el
  sistema deberá respetar ese tamaño como máximo de tickets por página.
- **R21 — H3:** Cuando se devuelva una página de resultados, el sistema deberá
  informar el total de tickets que cumplen la consulta antes de paginar.
- **R22 — H3:** Cuando una consulta válida no tenga coincidencias, el sistema
  deberá devolver una lista vacía y un total de cero resultados.
- **R23 — H3:** Si una consulta incluye un parámetro de cliente, categoría,
  prioridad o búsqueda `q` vacío o compuesto solo por espacios, un parámetro
  con NUL (`U+0000`), una prioridad no admitida, un rango de
  fechas inválido (incluidos extremos vacíos, solo espacios o sin zona horaria),
  un tamaño de página no entero o fuera de 1 a 100, o un número
  de página no entero o menor que 1, el sistema deberá rechazar la consulta con
  un error claro que identifique el parámetro inválido.

### Confidencialidad de los logs

- **R24 — H4:** Cuando el sistema registre en logs una operación de creación o
  consulta, el sistema deberá omitir credenciales y descripciones de tickets.

### Página posterior a la última

- **R25 — H3:** Cuando un usuario autorizado solicite una página válida posterior
  a la última de la consulta, el sistema deberá devolver una respuesta exitosa
  con lista vacía y el total de coincidencias anterior a paginar, aunque ese
  total sea mayor que cero.

### Ciclo de vida de las credenciales

- **R26 — H4:** Cuando se utilice un token al cumplirse las 24 horas desde su
  emisión o después, el sistema deberá rechazar la operación por autenticación
  vencida, sin crear tickets ni revelar sus datos.
- **R27 — H4:** Cuando se utilice un token o se reinicie el servicio, el sistema
  deberá conservar el momento de emisión y vencimiento originales, sin
  prorrogar ni reiniciar su vigencia.
- **R28 — H4:** Cuando el operador retire un token de la configuración y reinicie
  todas las instancias del servicio, el sistema deberá rechazar las solicitudes
  posteriores que usen ese token como credencial revocada, sin crear tickets ni
  revelar sus datos.
- **R29 — H4:** Cuando el operador provea manualmente un nuevo token mediante
  configuración externa y reinicie las instancias, el sistema deberá reconocer
  la identidad sintética y el rol asociados a ese token, aplicar sus permisos y
  contar su vigencia desde su propia emisión, sin admitir permisos elegidos por
  quien hace la solicitud.

## Fuera de alcance

- Asignar responsables y registrar respuestas: MDA-2.
- Cerrar tickets: MDA-3.
- Escalar manualmente a los niveles 2 y 3: MDA-5.
- Calcular SLA y determinar sus vencimientos: MDA-4.
- Marcar incumplimientos de SLA de forma persistente y escalar automáticamente
  por SLA vencido: MDA-6.
- Reportes de abiertos por nivel y cumplimiento de SLA: MDA-7.
- Editar o eliminar tickets y administrar catálogos de clientes o categorías.
- Administrar usuarios o roles mediante funcionalidades propias de esta fase.
- Login y renovación automática de tokens.
- Detectar y rechazar automáticamente información confidencial en los textos.
