# PRD

## 1. Introducción

Aplicación web y móvil para la gestión de reservas de pistas de pádel de un club, orientada a jugadores y administradores para automatizar reservas, pagos online, cancelaciones, configuraciones de horarios, consulta de historial y bloqueo de pistas por mantenimiento.

## 2. Objetivos de la aplicación

- Digitalizar el proceso de reserva y pago de pistas de pádel del club.
- Facilitar la gestión de pistas, horarios fijos de 90 minutos, precios en hora punta y bloqueos por mantenimiento a los administradores.
- Mejorar la comunicación con los jugadores mediante recordatorios automáticos, opciones de cancelación y consulta de su historial de reservas.

## 3. Casos de uso

| Identificador | Nombre | Actor | Descripción |
|---|---|---|---|
| CU-01 | Reservar y pagar pista | Jugador | El jugador selecciona una pista y franja horaria disponible de 90 minutos y realiza el pago online para confirmar la reserva. |
| CU-02 | Cancelar reserva | Jugador | El jugador cancela una reserva existente con al menos 24 horas de antelación. |
| CU-03 | Recibir recordatorio | Jugador | El sistema envía un recordatorio automático al jugador sobre su próxima reserva. |
| CU-04 | Consultar historial de reservas | Jugador | El jugador visualiza su lista de reservas pasadas y futuras. |
| CU-05 | Configurar pistas y precios | Administrador | El administrador establece las pistas, las franjas horarias fijas de 90 minutos y los precios diferenciados para hora punta. |
| CU-06 | Bloquear pista por mantenimiento | Administrador | El administrador bloquea una pista temporalmente para evitar reservas debido a tareas de mantenimiento. |

## 4. Historias de usuario

### HU-01. Reserva con pago online

**Caso de uso asociado:** CU-01.

Como jugador, quiero seleccionar una pista y pagar online en el momento, para asegurar mi reserva de 90 minutos.

**Criterios de aceptación**

- El usuario puede ver las franjas de 90 minutos disponibles.
- Se muestra el precio diferenciado si es hora punta.
- El pago se procesa correctamente de forma online para confirmar la reserva.

### HU-02. Cancelación anticipada

**Caso de uso asociado:** CU-02.

Como jugador, quiero cancelar mi reserva hasta 24 horas antes, para liberar la pista y evitar perder mi dinero.

**Criterios de aceptación**

- El botón de cancelación está disponible si faltan más de 24 horas para la reserva.
- El sistema impide cancelar si faltan menos de 24 horas.

### HU-03. Aviso de recordatorio

**Caso de uso asociado:** CU-03.

Como jugador, quiero recibir un recordatorio de mi reserva, para no olvidar acudir al club.

**Criterios de aceptación**

- El sistema envía una notificación o aviso previo al partido de forma automática.

### HU-04. Historial de reservas

**Caso de uso asociado:** CU-04.

Como jugador, quiero consultar mi historial de reservas, para llevar un control de los partidos jugados y próximos.

**Criterios de aceptación**

- El usuario accede a una sección de historial en su perfil.
- Se listan las reservas diferenciando entre pasadas y futuras.

### HU-05. Configuración de horarios y precios

**Caso de uso asociado:** CU-05.

Como administrador, quiero configurar las pistas, franjas de 90 minutos y precios en hora punta, para gestionar correctamente la oferta del club.

**Criterios de aceptación**

- El administrador puede definir qué tramos horarios corresponden a la hora punta con su precio asociado.
- Las franjas se muestran correctamente en el calendario de reservas.

### HU-06. Bloqueo por mantenimiento

**Caso de uso asociado:** CU-06.

Como administrador, quiero bloquear una pista por mantenimiento, para evitar que los jugadores reserven cuando no esté disponible.

**Criterios de aceptación**

- El administrador puede seleccionar una pista y un rango de fechas u horas para bloquearla.
- La pista bloqueada aparece como no disponible en el calendario de reservas de los jugadores.

## 5. Aspectos pendientes de definir

- Definir pasarela de pago concreta a integrar.
- Establecer la política exacta de reembolso tras la cancelación.
- Determinar el canal específico para el envío de recordatorios (Push, SMS o Email).
