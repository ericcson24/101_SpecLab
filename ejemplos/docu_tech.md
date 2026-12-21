# Documento técnico

## 1. Contexto y restricciones

Aplicación web y móvil para la gestión de reservas de pistas de pádel de un club, orientada a jugadores y administradores para automatizar reservas, pagos online, cancelaciones, configuraciones de horarios, consulta de historial y bloqueo de pistas por mantenimiento. El backend se desarrolla en Python con Flask y la base de datos es PostgreSQL. El frontend se implementa en React y la aplicación se despliega utilizando Docker.

## 2. Tecnologías seleccionadas

### Python con Flask

**Estado:** confirmada.

**Función:** Framework web y de API para el backend de la aplicación

**Justificación:** Permite desarrollar una base web y APIs sencillas seleccionando componentes de persistencia y validación a medida.

### PostgreSQL

**Estado:** confirmada.

**Función:** Gestor de bases de datos relacional para la persistencia

**Justificación:** Mantiene entidades, relaciones, restricciones verificables y operaciones coordinadas mediante transacciones para el sistema de reservas.

### React

**Estado:** confirmada.

**Función:** Biblioteca de JavaScript para construir la interfaz de usuario en el frontend

**Justificación:** Adecuado para interfaces con interacción frecuente, formularios y componentes reutilizables como calendarios de reservas y perfiles de usuario.

### Docker

**Estado:** confirmada.

**Función:** Empaquetado y ejecución de la aplicación mediante contenedores

**Justificación:** Reduce diferencias de empaquetado y facilita la ejecución coordinada de los distintos servicios (backend, frontend y base de datos).

### Pasarela de pago online

**Estado:** pendiente.

**Función:** Procesamiento de pagos online para confirmar las reservas de 90 minutos

**Justificación:** Requerido por los casos de uso para asegurar la reserva mediante pago.

### Servicio de notificaciones

**Estado:** pendiente.

**Función:** Envío de recordatorios automáticos a los jugadores sobre sus próximas reservas

**Justificación:** Requerido para mejorar la comunicación con los jugadores.

## 3. Organización e integración de componentes

La aplicación se estructura separando el frontend en React y el backend en Python con Flask. El backend expone una API para la gestión de pistas, reservas, pagos y bloqueos, comunicándose con una base de datos PostgreSQL para la persistencia. El despliegue de los componentes se realiza de forma coordinada utilizando Docker.

## 4. Reglas de desarrollo

- Separar funciones del dominio de rutas y plantillas en Flask.
- Validar entradas y comprobar permisos en operaciones protegidas en el backend.
- Mantener configuración de desarrollo y producción diferenciada.
- Definir claves, restricciones y transacciones breves en PostgreSQL.
- Respetar las reglas de React y Rules of Hooks en el desarrollo del frontend.
- Mostrar estados de carga, error y ausencia de resultados en la interfaz.
- Seleccionar imágenes base mantenidas en Docker y separar los datos persistentes del ciclo de vida del contenedor.

## 5. Fuentes y decisiones pendientes

- **02_backend/flask.md:** Definición del uso de Flask como framework backend de Python.
- **04_persistencia_y_modelado/postgresql.md:** Definición de PostgreSQL como gestor de base de datos relacional y transaccional.
- **04_persistencia_y_modelado/acceso_a_datos_orm_y_migraciones.md:** Criterios para el acceso a datos y operaciones persistentes.
- **03_frontend/react.md:** Definición de React para la construcción de interfaces de usuario.
- **06_apis_y_comunicacion/integracion_frontend_backend.md:** Criterios de integración entre la interfaz y los servicios del backend.
- **09_calidad_y_operacion/docker_y_contenedores.md:** Definición del empaquetado y despliegue mediante Docker y contenedores.

**Decisiones pendientes**

- Definir la pasarela de pago concreta a integrar.
- Establecer la política exacta de reembolso tras la cancelación.
- Determinar el canal específico para el envío de recordatorios (Push, SMS o Email).
