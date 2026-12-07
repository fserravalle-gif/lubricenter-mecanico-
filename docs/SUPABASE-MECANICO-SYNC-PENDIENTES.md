# Supabase — continuidad de sincronización para Lubricenter Mecánico

**Estado actualizado al 2026-12-06:** revisión de solo lectura del proyecto seleccionado. No se aplicó SQL, no se crearon usuarios y no se modificó el esquema en esta etapa.

## Estado real del proyecto seleccionado

- **Lubricenter** (`granmbgyeajfhgydwqet`): activo y saludable, PostgreSQL 17.11.
- Tiene 7 tablas públicas de catálogo/configuración/solicitudes, todas con RLS habilitado; 19 productos, 3 segmentos, 15 compatibilidades, 8 relaciones de kits y 5 servicios.
- No tiene usuarios en `auth.users`, perfiles/roles propios ni Edge Functions.
- La tabla pública `products` expone el precio de venta `price_ars`; `services` expone `price_from_ars`. No se encontraron columnas de costo o margen en esas tablas.
- Las solicitudes de turnos aceptan INSERT público restringido al estado inicial, pero no permiten lectura, actualización ni borrado por `anon`/ `authenticated`.
- Security Advisor y Health Advisor no reportan lints; seis índices señalados como no usados se mantienen intactos.

El proyecto elegido sigue siendo **Lubricenter**. No se cambió a **Lubricenter Gestión**. La descripción anterior de “sin tablas de negocio” queda reemplazada por esta verificación actual.

## Artefactos previos recuperados

- `supabase-single-db.sql`: crea `lubricenter_app_state`, un único estado JSONB con RLS para propietario. No incluye perfiles de mecánico ni acceso de personal.
- `supabase-multipc-stock.sql`: crea `lubricenter_products` y `lubricenter_stock_movements`, con RLS owner-only y RPC idempotentes.
- `supabase-stock.js`: adaptador para inventario multi-PC que usa esas tablas/RPC. No está integrado en el APK Android.
- `Lubricenter-Supabase-Preparacion-1.8.5.sql`: esquema relacional owner-only con datos sensibles de costos, caja y movimientos.

**Riesgo identificado:** `supabase-stock.js` vuelve a incorporar `payload` completo al leer productos y movimientos. Ese payload puede contener costo u otros campos internos. No se debe habilitar acceso de Mecánico a esas tablas tal como están.

## Diseño requerido para Mecánico

1. Mantener la identidad remota en Supabase Auth. El PIN local solo desbloquea el dispositivo; no reemplaza la identidad remota.
2. Agregar una relación segura `staff_profiles` que vincule cada usuario de personal con un `owner_id` y rol activo.
3. Exponer al Mecánico un snapshot separado y saneado de productos, vehículos, clientes y aplicaciones WEGA. Nunca incluir costos, márgenes, caja, compras ni campos privados.
4. Guardar órdenes de trabajo en una tabla separada con asignación por usuario, versión, fecha de actualización y claves de idempotencia. El Mecánico puede leer/crear/actualizar sus órdenes; no borrarlas.
5. Mantener IndexedDB como caché offline y sumar una cola outbox. Al reconectar, sincronizar por usuario, en orden, con reintentos idempotentes y resolución explícita de conflictos.
6. Usar RPC transaccionales para cualquier movimiento de stock que finalmente se autorice. El perfil Mecánico de esta beta no recibe permisos administrativos ni acceso a costos.
7. Aplicar RLS y GRANT explícitos a cada tabla nueva. No incluir nunca `service_role` en el APK.

## Datos de origen

No se encontró en la Biblioteca un respaldo/exportación actual de la base local de la PC. Hay esquemas SQL, adaptadores y documentación, pero no un archivo de datos de taller listo para importar.

La primera carga debe ser una exportación JSON del sistema de PC, validada antes de importar. No se debe inventar catálogo, clientes, vehículos ni movimientos.

## Bloqueos para activar la sincronización

- No hay usuario propietario en Supabase Auth.
- No hay usuario de Mecánico ni fila de vinculación de personal.
- No hay tablas aplicadas en el proyecto.
- No hay exportación actual de datos de PC disponible en la Biblioteca.
- La APK 1.8.8.36 conserva almacenamiento local, pero todavía no incorpora cliente Supabase ni sincronización remota.

## Próxima implementación

- Preparar el esquema de personal, snapshot saneado y órdenes con RLS.
- Integrar Supabase Auth mediante enlace de acceso por correo, ingresado directamente en el dispositivo (no hace falta compartir contraseñas en el chat).
- Integrar el cliente Supabase con clave pública solamente y la cola outbox.
- Importar datos reales únicamente desde un respaldo/exportación verificado.
- Probar aislamiento propietario/Mecánico, sincronización offline/online y ausencia de campos financieros antes de habilitar el uso real.

**Protección:** no ejecutar todavía `supabase-single-db.sql`, `supabase-multipc-stock.sql` ni `Lubricenter-Supabase-Preparacion-1.8.5.sql` directamente en producción. Son bases owner-only y deben integrarse con el modelo de personal antes de activar el APK.


## Diseño de autorización documentado — 6 de diciembre de 2026

Se creó `docs/DISENO-AUTORIZACION-MULTITALLER.md` en esta misma rama documental. Define:
- separación entre propietario, administrador delegado, mecánico y cliente final;
- membresías privadas usuario–taller con estado activo/revocado;
- políticas RLS con validación de taller, asignación y USING/WITH CHECK;
- superficie operativa saneada y órdenes/eventos append-only;
- flujo de bootstrap sin inventar identidad del propietario;
- sincronización offline-first e idempotencia;
- matriz de pruebas negativas con dos talleres y dos mecánicos.

Este archivo es una propuesta para revisión, no SQL ejecutable. No se crearon tablas, cuentas ni migraciones en Supabase. La siguiente decisión pendiente es confirmar la cuenta/email del propietario para diseñar el bootstrap, y definir qué facultades operativas tendrá el administrador delegado.

## Validación técnica adicional — documentación Supabase 6-dic-2026

Se contrastó el diseño con la guía oficial RLS vigente y el changelog. Antes de crear cualquier migración deberán incorporarse:
- revocación explícita de grants heredados a `anon` y `authenticated` en cada tabla nueva (en PostgreSQL 17 revisar también privilegios no usados como `MAINTAIN`);
- pgTAP por tabla, con pruebas positivas y negativas de SELECT/INSERT/UPDATE/DELETE, ejecutadas mediante `supabase test db`;
- comprobación de escrituras con `RETURNING` y verificación de que las operaciones denegadas no alteraron la fila;
- helper de membresía en esquema no expuesto solo si hace falta para evitar recursión RLS, con `search_path = ''`, objetos cualificados y EXECUTE mínimo;
- autorización basada en membresía activa consultada en base de datos para que la revocación no dependa de esperar la renovación del JWT;
- índices para columnas usadas por las políticas RLS.

No hay cambio de código Android ni de dependencias: el cambio Kotlin SDK anunciado por Supabase el 1-dic solo sería relevante si el proyecto decide adoptar esa versión. Producción continúa intacta.

Ver el detalle en [Diseño de autorización multi-taller](DISENO-AUTORIZACION-MULTITALLER.md).


## Continuidad sin costos de Supabase — 6 de diciembre de 2026

El usuario confirmó que **no autoriza costos de Supabase por ahora**. Por lo tanto, no se crea development branch, proyecto alternativo ni otro recurso facturable. La cotización previa de USD 0,01344/h para una branch queda solo como referencia; no se generó cargo por una branch porque no se creó.

Se avanzó exclusivamente en documentación y plantillas dentro de la rama documental de GitHub:

- Se retiró del ejemplo SQL el helper duplicado `private.is_workshop_member`, que mezclaba dos implementaciones incompatibles (`SECURITY DEFINER` y `SECURITY INVOKER`) y grants contradictorios. No se reemplazó por otra función hasta resolver la arquitectura RLS.
- Se agregaron comprobaciones estructurales pgTAP para tablas, columnas, RLS, privilegios directos sobre el esquema privado y ausencia de columnas financieras en órdenes/eventos.
- Se aclaró que las plantillas `.sql.example` no son tests ejecutables y que no se ha corrido `supabase test db`.
- Se documentó que no se activa CI con Supabase ni se inicia Docker/CLI automáticamente en esta etapa.
- No se ejecutó SQL, no se habilitó pgTAP, no se crearon usuarios Auth y no se modificó el proyecto productivo.

**Estado:** preparación documental actualizada; pruebas reales, integración de Auth, esquema de órdenes y sincronización siguen pendientes de entorno de pruebas y aprobación.


## Compatibilidad y cambios recientes de Supabase — 6-dic-2026

Se revisó el changelog oficial. Dos cambios afectan directamente la futura puesta en marcha:

- **Supabase CLI v3 (4-nov-2026):** trabaja local por defecto y solicita confirmación antes de cambios alojados; también elimina comandos obsoletos. Antes de usarla, identificar versión y revisar `--help`; no asumir sintaxis de CLI v2 ni autorizar cambios remotos.
- **Data API (28-abr-2026, aplicación general 30-oct-2026):** las tablas nuevas ya no quedan expuestas automáticamente. El futuro esquema privado debe permanecer fuera de los esquemas expuestos; cualquier superficie API autorizada debe configurarse explícitamente junto con GRANT y RLS.

El cambio de Kotlin SDK v4 del 1-dic-2026 solo será relevante si la aplicación Android decide actualizar esa dependencia; no se cambió ninguna dependencia en esta etapa.

Fuente: https://supabase.com/changelog.md
