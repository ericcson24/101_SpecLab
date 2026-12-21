# Conversación de prueba (app desplegada)

Recorrido: idea vaga → aclaraciones → PRD v1 → corrección → PRD v2 → preferencias técnicas → documento técnico con RAG.

**SpecLab:** Soy SpecLab, tu asistente para definir productos de software. Cuéntame qué aplicación quieres crear.

**Usuario:** Quiero crear una aplicación para reservar pistas de pádel en mi club

**SpecLab:** ¡Hola! Qué gran idea para digitalizar la gestión del club. Para enfocar bien la aplicación desde el principio, ¿quiénes serían los principales usuarios que van a interactuar con ella?

A) Solo los socios o jugadores del club (para buscar y reservar pistas). B) Jugadores y también los administradores del club (para gestionar horarios, tarifas y mantenimiento). C) Jugadores, administradores y profesores o entrenadores (para reservar clases particulares además de las pistas).

**Usuario:** B, jugadores y administradores del club. Los jugadores reservan y pagan la pista, el administrador gestiona pistas, horarios y precios

**SpecLab:** ¡Perfecto! Ya tenemos claro el alcance básico para ambos tipos de usuario.

Para definir mejor cómo funcionará el proceso de reserva y pago para los jugadores, ¿cómo prefieres que se gestione el pago de la pista en la aplicación?

A) Pago online obligatorio en el momento de hacer la reserva (con tarjeta o pasarela de pago). B) El jugador puede elegir entre pagar online al reservar o dejar la reserva pendiente de pago en el club. C) Reserva gratuita en la app y el pago se realiza íntegramente de forma presencial en las instalaciones.

**Usuario:** A, pago online al reservar. También quiero que puedan cancelar hasta 24 horas antes y que les llegue un recordatorio

**SpecLab:** ¡Anotado! Pago online obligatorio y gestión de cancelaciones con reembolso o saldo hasta 24 horas antes, además de recordatorios automáticos.

Para afinar la parte de administración, ¿cómo imaginas que el administrador del club configure las pistas y los horarios?

A) Configuración fija y estándar (por ejemplo, franjas de 90 minutos todos los días de la semana por igual). B) Configuración avanzada y flexible (diferentes duraciones de partido -60, 90 min-, precios dinámicos según hora punta/valle o días laborables/festivos). C) El administrador solo sube una parrilla básica y las reservas se hacen por llamadas o avisos manuales complementarios.

**Usuario:** A, franjas de 90 minutos, pero con precio distinto en hora punta. Con eso creo que ya está

**SpecLab:** ¡Entendido! Franjas fijas de 90 minutos con diferenciación de precio para las horas punta.

Aquí tienes el resumen con lo que hemos definido hasta ahora para tu aplicación de reservas de pádel:

Confirmado:

- Usuarios: Jugadores (reservan y pagan online) y Administradores (gestionan pistas, horarios y precios).
- Modelo de pago y reservas: Pago online obligatorio al reservar.
- Cancelaciones y avisos: Posibilidad de cancelar hasta 24 horas antes y envío de recordatorios automáticos.
- Configuración de pistas: Franjas fijas de 90 minutos con precios diferenciados para hora punta.

Pendiente:

- No hay elementos pendientes críticos. La información clave está completa.

Si estás de acuerdo con este resumen, ya puedes pulsar «Generar PRD» para que redactemos el documento de definición del producto.

*(Se pulsa «Generar PRD»)*

**SpecLab:** He generado PRD.md (versión 1) con 4 casos de uso y 4 historias. Revísalo en la pestaña PRD. Puedes pedirme correcciones o pasar a las preferencias técnicas.

**Usuario:** Una corrección: añade que el jugador pueda ver su historial de reservas y que el administrador pueda bloquear una pista por mantenimiento

**SpecLab:** ¡Anotado! Incorporaremos que el jugador pueda consultar su historial de reservas y que el administrador tenga la opción de bloquear pistas por motivos de mantenimiento.

Confirmado:

- Añadir el historial de reservas para los jugadores.
- Añadir el bloqueo de pistas por mantenimiento para los administradores.

Pendiente:

- Actualizar los casos de uso, historias de usuario y criterios de aceptación con estas dos nuevas funcionalidades.

Recuerda que debes pulsar «Generar PRD» para incorporar estas correcciones y actualizar el documento.

*(Se pulsa «Generar PRD»)*

**SpecLab:** He generado PRD.md (versión 2) con 6 casos de uso y 6 historias. Revísalo en la pestaña PRD. Puedes pedirme correcciones o pasar a las preferencias técnicas.

*(Se pulsa «Pasar a preferencias técnicas»)*

**SpecLab:** Pasamos al documento técnico. ¿Qué tecnologías, restricciones o preferencias tienes para el desarrollo (lenguaje, framework, base de datos, despliegue...)?

**Usuario:** Quiero el backend en Python con Flask y base de datos PostgreSQL, el frontend en React. Lo desplegaríamos con Docker

**SpecLab:** ¡Perfecto! Python con Flask y PostgreSQL para el backend, React para el frontend y despliegue mediante Docker.

¿Tienes alguna preferencia o restricción específica sobre qué pasarela de pago integrar (por ejemplo, Stripe o Redsys) y qué canal utilizar para el envío de los recordatorios (como Email, SMS o notificaciones Push)?

*(Se pulsa «Generar documento técnico»)*

**SpecLab:** He consultado el corpus (6 documentos recuperados) y he generado docu_tech.md (versión 1). Lo tienes en la pestaña Documento técnico y las fuentes en «Fuentes RAG».

Consultas RAG y documentos recuperados: ver la sección «Fuentes y decisiones pendientes» de `docu_tech.md`.
