# Plan de integración segura — Supabase para Lubricenter Mecánico

**Estado:** diseño técnico preparado; todavía no se ejecutó SQL ni se modificó Supabase.
**Base de trabajo:** `fix/android-wega-native-readonly` en el commit `4d3ae83d19daa9af3aa27c2e183a93553e549505`.
**Rama documental:** `docs/supabase-mechanic-sync-plan`.

## 1. Situación verificada

- La beta Android reparada tiene una ejecución de QA de navegador exitosa: PIN de mecánico, bloqueo, creación de orden, navegación a Stock, copia JSON y selector para restaurar base.
- La reparación fue empaquetada como artefacto `Lubricenter-Mecanico-Android-Beta-Reparada` en GitHub Actions run 47397434287.
- El workflow usa una clave Android de depuración generada durante el job. Esto **no equivale** a una firma comercial de producción y no debe presentarse como tal.
- La rama todavía no contiene una integración Supabase operativa.
- La inspección histórica que describía los proyectos sin tablas de negocio quedó superada por la revalidación actual documentada en la sección 8: el proyecto activo ya contiene el catálogo público, pero todavía no tiene usuarios Auth ni roles.
- No se encontró una exportación actual de los datos reales de PC lista para importar.

## 2. Límites de permisos obligatorios

### Propietario
- Acceso a la información completa de su propio taller.
- Administración de usuarios y roles de personal.
- Acceso a costos, márgenes, compras, caja y movimientos financieros.
- Autoriza altas y cambios de datos maestros.

### Mecánico
- Acceso únicamente al taller al que está vinculado y mientras su vínculo esté activo.
- Lectura del catálogo operativo saneado: código, descripción, marca, aplicación/compatibilidad y stock visible si el propietario habilita esa vista.
- Lectura de sus órdenes asignadas y creación/actualización de órdenes según su asignación.
- Sin permisos para caja, compras, costos, márgenes, administración de usuarios ni datos financieros.
- Sin borrado físico de órdenes; las anulaciones/cierres deben quedar auditados.

El PIN local solo desbloquea la aplicación. No es identidad remota ni prueba de autorización. La identidad remota debe ser Supabase Auth.

## 3. Modelo de datos propuesto (no aplicado)

| Tabla / recurso | Propósito | Acceso esperado |
|---|---|---|
| `staff_profiles` | Vincula `auth.users.id` con `owner_id`, rol y estado | Propietario administra; usuario consulta su perfil mínimo |
| `mechanic_catalog_snapshot` | Catálogo operativo saneado, sin campos financieros | Mecánico SELECT de su taller |
| `mechanic_vehicle_snapshot` | Vehículos y datos mínimos necesarios para órdenes | Mecánico SELECT de su taller |
| `work_orders` | Órdenes, estado, vehículo, observaciones y asignación | Mecánico SELECT/INSERT/UPDATE limitado; sin DELETE |
| `work_order_events` | Historial append-only de cambios relevantes | Mecánico INSERT de eventos permitidos y SELECT acotado |
| `sync_cursors` o metadatos equivalentes | Control de versiones y sincronización incremental | Solo datos técnicos mínimos |

No reutilizar una tabla con un `payload` JSONB completo si puede contener costo, margen, caja u otros datos privados. No entregar al Mecánico filas financieras para luego ocultarlas desde JavaScript: la separación debe ocurrir en la base de datos.

## 4. Reglas de seguridad para la implementación

1. Activar RLS en todas las tablas expuestas.
2. Cada política debe validar tanto la identidad autenticada como el vínculo activo con el `owner_id` correspondiente. `TO authenticated` por sí solo no autoriza acceso a un taller.
3. No usar `user_metadata` editable por el usuario para decisiones de autorización. Los roles deben residir en datos administrados de forma confiable y las políticas deben consultar la relación activa.
4. En UPDATE, validar tanto la fila existente como el nuevo valor para impedir reasignar `owner_id`, `mechanic_user_id` o permisos.
5. No conceder DELETE al rol Mecánico sobre órdenes ni eventos.
6. Las vistas expuestas deben usar `security_invoker = true` cuando corresponda; no asumir que una vista hereda RLS automáticamente.
7. Evitar funciones `SECURITY DEFINER` en el esquema expuesto. Si una operación privilegiada resulta imprescindible, justificarla, aislarla en un esquema no expuesto, validar `auth.uid()` dentro de la función y restringir EXECUTE.
8. La app Android solo puede incluir una clave pública/publishable. Nunca incluir `service_role`, claves secretas ni credenciales de base.
9. No habilitar escrituras de stock desde el perfil Mecánico en esta etapa.
10. Mantener auditoría de actor, taller, fecha, versión y clave de idempotencia en operaciones sincronizables.

## 5. Estrategia offline-first

- IndexedDB/localStorage continúa siendo la caché local de la app.
- Las operaciones locales pendientes se guardan en una cola outbox con UUID estable, usuario, taller, entidad, versión base, fecha y tipo de operación.
- Al recuperar conectividad, enviar en orden y con idempotencia; no duplicar órdenes ni eventos por reintentos.
- Si el servidor detecta una versión más nueva, no sobrescribir silenciosamente: conservar el borrador local y mostrar conflicto con opción explícita.
- Los datos remotos recibidos se filtran por permisos en servidor y se guardan como snapshot local.
- Cerrar sesión debe limpiar tokens y datos privados del usuario en el dispositivo compartido, conservando solo lo que el propietario decida explícitamente como caché común no sensible.

## 6. Importación de datos de PC

No importar datos inventados ni ejecutar scripts antiguos de inventario directamente.

Secuencia requerida:
1. Exportar un JSON real desde la versión PC activa.
2. Validar estructura, conteos, identificadores, duplicados y campos sensibles.
3. Generar un informe previo de altas/actualizaciones/rechazos.
4. Importar primero en entorno de prueba.
5. Comparar conteos y muestras con la PC.
6. Recién después planificar la carga de producción con copia de seguridad y reversión.

## 7. Pruebas de aceptación antes de habilitar sincronización

- Usuario sin sesión no puede leer datos.
- Mecánico A no puede consultar taller B, ni cambiando IDs en requests.
- Mecánico no puede leer ni inferir costos, márgenes, compras, caja o movimientos financieros.
- Mecánico no puede crear perfiles, cambiar roles, reasignar órdenes a otro taller ni borrar órdenes.
- Propietario puede administrar su taller sin acceder a otro.
- Reintentos offline no duplican órdenes ni eventos.
- Conflictos de versión se detectan y se resuelven explícitamente.
- Logout invalida la sesión local y elimina datos privados del dispositivo compartido.
- La app funciona sin conexión con la última caché autorizada y comunica claramente que los cambios aún no se sincronizaron.

## 8. Revalidación de producción — 6 de diciembre de 2026

Consulta directa al proyecto Supabase `granmbgyeajfhgydwqet` (PostgreSQL 17.11), sin cambios de esquema ni de datos:

- Hay 7 tablas de negocio en `public`: `app_settings`, `appointment_requests`, `catalog_segments`, `kit_items`, `product_fitments`, `products` y `services`; las 7 tienen RLS habilitado.
- `anon` y `authenticated` solo tienen SELECT en las tablas de catálogo/configuración y INSERT en `appointment_requests`. La política de INSERT exige `status = 'solicitado'`; no tienen SELECT, UPDATE ni DELETE sobre solicitudes.
- `products` expone `price_ars` como precio de venta; no contiene columnas de costo o margen en el esquema actual.
- `app_settings` tiene únicamente las claves `business_name` y `whatsapp_number`; la tabla sigue siendo de lectura pública.
- No existen usuarios en `auth.users`, ni tablas de perfiles/roles en `public` o `private`; tampoco existe un esquema `private` creado para la aplicación.
- No hay Edge Functions desplegadas.
- Security Advisor y Health Advisor devolvieron cero lints. Performance Advisor mantiene seis índices marcados como no usados; no se eliminaron.

Esta comprobación actualiza la inspección anterior: el proyecto activo sí tiene catálogo y servicios, pero todavía no tiene identidad, roles ni sincronización multiusuario. No se aplicó ninguna migración ni se habilitó Auth. La app debe seguir tratándose como local-first hasta completar el diseño y las pruebas de autorización.


## 9. Revisión ampliada de superficie pública — 6 de diciembre de 2026

Se inspeccionaron columnas, claves foráneas, políticas RLS, grants, vistas y funciones de `public` en el proyecto activo:

- El catálogo contiene 19 productos, 3 segmentos, 15 compatibilidades y 8 relaciones de kits; servicios contiene 5 filas. Solicitudes de turnos no tiene filas actualmente.
- `products.price_ars` es precio de venta y queda legible para `anon` y `authenticated` porque la tabla completa tiene SELECT público para productos activos. No se detectaron columnas de costo, margen o rentabilidad en `products`.
- `services.price_from_ars` también es visible públicamente por la política de lectura de servicios activos.
- `app_settings` permite lectura pública de sus dos claves (`business_name`, `whatsapp_number`). No se copiaron ni publicaron sus valores en esta bitácora.
- `appointment_requests` no concede SELECT, UPDATE ni DELETE a `anon` o `authenticated`; solo INSERT y la política exige `status = 'solicitado'`. Los checks limitan longitudes, fecha y franja horaria.
- No hay vistas en `public`, ni esquema `private`/ `api` creado para la aplicación, ni funciones de autenticación propias. Las funciones existentes son solo `rls_auto_enable` y `set_updated_at`.

### Decisiones antes de habilitar la siguiente fase

1. Mantener el precio de venta público por ahora, dado que el catálogo está diseñado para clientes; confirmar en revisión funcional si se quiere mostrar precio o solo “consultar”. Nunca agregar costo/margen a estas tablas públicas.
2. Mantener solicitudes de turnos sin lectura pública. Antes de abrir el formulario a tráfico real, añadir protección contra abuso (por ejemplo, validación anti-bot y límites de frecuencia en una capa de servidor/Edge Function); RLS no es un limitador de tasa.
3. Diseñar los perfiles de personal en un esquema no expuesto, con vínculo activo usuario–taller–rol y autorización comprobada en servidor. No usar metadata editable del usuario como fuente de permisos.
4. Resolver el alta inicial del propietario mediante un procedimiento de bootstrap controlado, sin crear cuentas ni asignar roles por suposición.
5. Mantener el esquema multiusuario y las escrituras de órdenes fuera de producción hasta disponer de dos identidades de prueba y superar pruebas negativas de aislamiento.

No se ejecutó DDL ni se alteraron grants, filas, usuarios o configuración Auth durante esta revisión.


## 10. Próximo paso técnico seguro

1. Revalidar el proyecto Supabase correcto (`Lubricenter`, no cambiar a `Lubricenter Gestión`) y su URL/ID.
2. Consultar documentación y changelog actuales de Supabase antes de definir sintaxis final.
3. Preparar migración revisable en una rama separada, sin aplicarla a producción.
4. Hacer revisión de RLS y pruebas negativas con dos talleres y dos perfiles.
5. Solo con aprobación explícita, aplicar el esquema al proyecto de prueba.
6. Integrar Auth y cliente Android con clave pública, luego probar offline/online.
7. Mantener los datos reales fuera de la prueba hasta validar importación y respaldo.

**Regla de seguridad:** hasta completar estas etapas, la beta continúa siendo local-first. No declarar sincronización Supabase activa ni recomendar su uso como base multiusuario.
