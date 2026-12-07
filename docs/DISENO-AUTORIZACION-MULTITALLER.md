# Diseño de autorización multi-taller — Lubricenter Mecánico

**Estado:** propuesta técnica para revisión. Documento de diseño; no es una migración y no debe ejecutarse como SQL.
**Proyecto objetivo:** Supabase `Lubricenter` (`granmbgyeajfhgydwqet`). Producción permanece sin cambios.
**Rama:** `docs/supabase-mechanic-sync-plan`.

## 1. Decisiones de arquitectura

- La identidad remota será Supabase Auth. El PIN del dispositivo solo desbloquea la app y nunca concede permisos remotos.
- El aislamiento se define por taller (`workshop_id`) y membresía activa. Nunca se confía en IDs, roles o permisos enviados por el cliente.
- El propietario es una relación de propiedad explícita del taller, no un rol que un mecánico pueda asignarse.
- El administrador es personal delegado. Sus permisos se definen explícitamente por capacidades concedidas por el propietario; por defecto no obtiene costos, márgenes, compras, caja ni gestión de propietarios.
- El mecánico solo ve órdenes asignadas a su usuario y el catálogo operativo saneado del taller.
- El cliente final tendrá una superficie separada: solo sus vehículos, turnos, presupuestos y servicios autorizados. No reutilizar endpoints de personal para la app de clientes.
- No se implementa sincronización hasta tener dos talleres de prueba y pasar las pruebas negativas de este documento.

## 2. Modelo lógico propuesto

Se recomienda mantener las tablas de autorización en un esquema no expuesto por PostgREST, por ejemplo `private`, con RLS de defensa en profundidad y sin grants directos a clientes:

### `private.workshops`
- `id uuid primary key`
- `owner_user_id uuid not null references auth.users(id)`
- `name text`
- `status text` (active/suspended)
- timestamps

La creación del taller y asignación inicial del propietario se hace mediante bootstrap administrativo controlado, después de que el usuario confirme la identidad/email propietario. No crear usuarios ni asignar el owner por inferencia.

### `private.staff_memberships`
- `id uuid primary key`
- `workshop_id uuid not null references private.workshops(id)`
- `user_id uuid not null references auth.users(id)`
- `role text not null` (admin/mechanic)
- `status text not null` (invited/active/revoked)
- `created_by uuid not null references auth.users(id)`
- timestamps
- restricción única para impedir membresías duplicadas activas del mismo usuario al mismo taller.

El propietario se deriva de `private.workshops.owner_user_id`; no se guarda como membresía editable de personal. Ningún usuario puede insertar o cambiar su propia membresía, rol, estado o taller. El owner gestiona altas/revocaciones a través de una operación validada en servidor.

### Capacidades del administrador
No asumir que `admin` equivale al propietario. Mantener permisos de administración explícitos y limitados, por ejemplo `can_manage_appointments`, `can_manage_work_orders`, `can_manage_catalog`. No crear capacidades financieras por defecto. La gestión de personal/roles y cambios de owner quedan reservados al propietario.

### Datos operativos expuestos
- `public.work_orders`: solo campos operativos mínimos; incluye `id`, `workshop_id`, `assigned_mechanic_user_id`, vehículo, estado, observaciones permitidas, `version`, `idempotency_key`, actor y timestamps.
- `public.work_order_events`: historial append-only de eventos permitidos, con taller, orden, actor, versión y fecha.
- `public.mechanic_catalog_snapshot`: proyección saneada de productos/compatibilidades. Nunca incluir costo, margen, compra, caja, precio de costo o payload completo heredado.
- `public.mechanic_vehicle_snapshot`: datos mínimos de vehículos necesarios para atender las órdenes asignadas.
- `public.customer_* `: recursos separados para la app cliente, con relación explícita Auth/cliente y políticas que limiten cada consulta a sus propios registros.

Evitar tablas genéricas con JSONB de estado completo en cualquier superficie de mecánico/cliente. La proyección debe ser una lista blanca de campos, no una lista negra de campos a ocultar.

## 3. Autorización RLS

Cada tabla en un esquema expuesto debe tener RLS habilitado y grants mínimos explícitos. Las políticas de `work_orders` deben comprobar:

- `auth.uid()` no es NULL.
- el taller está activo;
- el usuario es el owner o tiene membresía activa en ese mismo `workshop_id`;
- si es mecánico, la orden está asignada a su propio `auth.uid()`;
- el rol/capacidad permite la acción concreta.

En UPDATE se requieren condiciones tanto en `USING` como en `WITH CHECK`, para impedir mover una fila a otro taller, cambiar su asignación, autor o identidad. Mecánico no recibe DELETE. Los eventos son append-only desde el cliente; correcciones administrativas deben generar un nuevo evento, no borrar el historial.

La lectura de membresías privadas no debe abrirse a los clientes. Si las políticas RLS necesitan una función auxiliar para consultar membresías sin recursión, evaluar una función mínima en `private` con `SECURITY DEFINER` solo si no existe alternativa segura con `SECURITY INVOKER`. En tal caso: validar `auth.uid()` dentro del cuerpo, fijar `search_path` vacío/fijo, cualificar todos los objetos, no aceptar un user_id arbitrario del cliente, revocar EXECUTE a PUBLIC/anon, concederlo solo a authenticated si es imprescindible y ejecutar Security Advisor. No colocar funciones privilegiadas en `public`.

Las vistas que se expongan deben usar `security_invoker = true` cuando aplique. No asumir que una vista respeta RLS por defecto. Nunca usar `user_metadata` para roles. No incluir `service_role` ni secretos en APK, PWA o navegador.

## 4. Flujo de invitación y bootstrap

1. El propietario confirma qué email/cuenta controla y autoriza el alta inicial.
2. El usuario completa el acceso por Supabase Auth en su dispositivo; no comparte contraseña ni OTP en el chat.
3. Una operación de servidor comprueba la sesión del owner y crea/invita la membresía con rol mínimo.
4. El usuario invitado acepta y la membresía pasa a activa tras validación.
5. Revocar membresía bloquea operaciones nuevas; se define además estrategia de expiración/revocación de sesiones y limpieza local en el dispositivo.
6. Cambios de rol, taller o capacidades se registran con actor y fecha y requieren acción del propietario.

## 5. Sincronización offline-first

- IndexedDB sigue siendo caché local; no se reemplaza de golpe.
- Cola outbox con UUID idempotente, taller, actor, tipo, versión base y fecha.
- El servidor vuelve a validar permisos en cada escritura; no confiar en que el cliente filtre.
- Reintentos no duplican órdenes/eventos.
- Conflicto de versión se informa y requiere resolución explícita; nunca sobrescritura silenciosa.
- Al logout o revocación se eliminan tokens y datos privados de la sesión del dispositivo compartido.
- Sincronizar únicamente proyecciones autorizadas; no copiar estado administrativo o financiero a la caché del mecánico.

## 6. Matriz mínima de pruebas negativas

| Caso | Resultado requerido |
|---|---|
| anon sin sesión lee órdenes | denegado |
| usuario Auth sin membresía | no ve ningún taller ni orden |
| mecánico A cambia el workshop_id en la URL/request | no obtiene filas del taller B |
| mecánico A consulta orden asignada a mecánico B | denegado |
| mecánico intenta cambiar assigned_mechanic_user_id | denegado |
| mecánico intenta cambiar workshop_id, created_by o rol | denegado |
| mecánico intenta DELETE de orden o evento | denegado |
| mecánico consulta tablas/vistas/campos financieros | no existe superficie/grant que los exponga |
| admin intenta gestionar owner, roles o finanzas sin capacidad explícita | denegado |
| owner de taller A consulta taller B | denegado |
| usuario revocado reutiliza sesión/caché local | operaciones remotas denegadas y caché privada limpiada |
| reintento offline de una misma operación | una sola orden/evento |
| cliente final cambia customer_id en request | no ve datos de otro cliente |

Las pruebas se ejecutan con dos talleres, dos propietarios, al menos dos mecánicos y un administrador delegado; añadir usuario sin membresía y sesión anon. Verificar resultados reales de API, no solo ocultamiento de botones.

## 7. Secuencia segura de entrega

1. Confirmar el email/cuenta del propietario para bootstrap (sin enviar contraseñas/OTP).
2. Crear un entorno de prueba separado solo después de revisar costo/plan; no crear branches o proyectos que puedan facturar sin aprobación.
3. Preparar migración revisable y rollback en rama aparte; no ejecutar contra producción.
4. Implementar perfiles/membresías y pruebas RLS antes de conectar Android.
5. Implementar snapshots saneados y órdenes; validar que ningún campo financiero sale en respuestas.
6. Integrar Auth + outbox en rama beta, mantener APK estable intacta.
7. Importar datos reales solo desde exportación verificada de la PC, con respaldo y reconciliación de conteos.
8. Desplegar únicamente tras QA en dispositivos y aprobación expresa.

## 8. Estado actual y límites

A 6-dic-2026 el proyecto activo tiene catálogo público y solicitudes de turnos, pero cero usuarios Auth, cero perfiles/roles y cero Edge Functions. No se aplicó este diseño, no se crearon tablas y no se modificaron grants ni políticas. El estado actual sigue siendo local-first; no anunciar sync multiusuario activa.

**Decisión pendiente del usuario:** confirmar identidad/email del propietario para preparar el flujo de bootstrap y definir si el administrador delegado tendrá alguna capacidad adicional a la gestión operativa. Hasta esa confirmación, se mantiene el diseño sin cuentas ni permisos asignados.


## 9. Revisión contra documentación oficial Supabase — 6 de diciembre de 2026

Se contrastó el diseño con la guía oficial de RLS (actualizada el 25-nov-2026), la guía de RBAC y el changelog. Se incorporan estos requisitos antes de escribir una migración:

1. **Grants y RLS son controles distintos.** En cada tabla expuesta se debe activar RLS, revocar todos los privilegios heredados de `anon` y `authenticated`, y conceder únicamente operaciones necesarias. En proyectos existentes, PostgreSQL 17 puede heredar también privilegios como `MAINTAIN`; no alcanza con crear policies.
2. **Pruebas por tabla obligatorias.** Crear un archivo pgTAP por tabla protegida bajo `supabase/tests/` y ejecutar `supabase test db`. Las pruebas deben cubrir allow/deny para SELECT, INSERT, UPDATE y DELETE según corresponda, incluyendo anon, usuario sin membresía, miembro de otro taller, mecánico asignado/no asignado y propietario.
3. **No confundir UPDATE sin error con actualización real.** Las pruebas de escritura deben usar `RETURNING` y comprobar el valor devuelto; una policy puede filtrar cero filas sin lanzar error. Las pruebas de denegación deben comprobar también que la fila objetivo quedó intacta.
4. **Funciones auxiliares de membresía.** Una policy que consulta la tabla privada de membresías puede necesitar una función helper en esquema no expuesto para evitar recursión/RLS circular. Preferir SECURITY INVOKER cuando sea viable. Si se justifica SECURITY DEFINER, fijar `search_path = ''`, cualificar todos los objetos, derivar el usuario exclusivamente de `auth.uid()`, no aceptar identidad arbitraria, revocar EXECUTE a PUBLIC/anon y conceder solo lo imprescindible a authenticated. No crear funciones privilegiadas en `public`.
5. **Revocación efectiva.** Para que una baja de personal tenga efecto sin esperar a que se renueve un JWT, la policy debe consultar membresía activa en base de datos en cada request (o usar una estrategia equivalente con revocación inmediata). No depender exclusivamente de roles/teams almacenados en JWT, porque pueden quedar obsoletos hasta refrescar el token.
6. **Índices de autorización.** Indexar las columnas utilizadas por RLS: `staff_memberships.user_id`, `staff_memberships.workshop_id`, `work_orders.workshop_id`, `work_orders.assigned_mechanic_user_id` y cualquier FK usada en políticas. Revisar planes y Advisors después de probar; no borrar índices por la sola etiqueta de “no usados”.
7. **Vistas y columnas.** Las vistas expuestas deben usar `security_invoker = true` cuando corresponda. Considerar grants por columna como defensa adicional, pero la protección principal del mecánico seguirá siendo una proyección/tablas saneadas sin campos financieros.

El changelog consultado no mostró un cambio reciente que altere el patrón SQL de RLS para este diseño. El cambio del SDK Kotlin anunciado el 1-dic-2026 solo afecta a proyectos que decidan adoptar/actualizar `supabase-kt v4`; no justifica cambiar dependencias de la APK sin inspeccionar primero el código y su lockfile.

**Fuentes oficiales consultadas:**
- https://supabase.com/docs/guides/database/postgres/row-level-security
- https://supabase.com/docs/guides/api/custom-claims-and-role-based-access-control-rbac
- https://supabase.com/changelog.md

