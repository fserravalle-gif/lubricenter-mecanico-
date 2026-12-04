# Supabase — continuidad de sincronización para Lubricenter Mecánico

**Estado al 2026-12-04:** inspección de solo lectura. No se aplicó SQL, no se crearon usuarios y no se modificó ninguno de los proyectos.

## Estado real de proyectos

Se inspeccionaron los dos proyectos disponibles:
- **Lubricenter:** sin tablas de negocio en `public` y sin usuarios en `auth.users`.
- **Lubricenter Gestión:** también sin tablas de negocio en `public` y sin usuarios en `auth.users`.

La base elegida previamente para continuar es **Lubricenter**. No se cambió a Lubricenter Gestión.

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
