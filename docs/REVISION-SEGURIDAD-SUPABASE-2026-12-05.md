# Revisión de seguridad Supabase — Lubricenter
**Fecha:** 2026-12-05  
**Proyecto inspeccionado:** `Lubricenter` — `granmbgyeajfhgydwqet`  
**Alcance:** lectura de catálogo de tablas, función/event trigger y Security Advisors. No se aplicaron cambios.

## Resultado de inspección

- El proyecto está activo y usa PostgreSQL 17.11.
- El esquema `public` no contiene tablas de negocio en este momento.
- `auth.users` no registra usuarios (0 filas según el inventario del conector).
- Existe un event trigger habilitado llamado `ensure_rls`, asociado a `public.rls_auto_enable()`.
- La función es `SECURITY DEFINER`, propiedad de `postgres`, con `search_path = pg_catalog`.
- La función tiene permiso EXECUTE heredado por `PUBLIC`; el chequeo de privilegios confirmó acceso efectivo para `anon` y `authenticated`.
- Supabase Security Advisors reporta dos advertencias:
  - `anon_security_definer_function_executable`
  - `authenticated_security_definer_function_executable`
  Ambas apuntan a la misma función: `public.rls_auto_enable()`.

## Riesgo y tratamiento recomendado

La función está destinada a ejecutarse como event trigger para activar RLS al crear tablas en `public`. No necesita ser invocable desde roles de API. La remediación propuesta es revocar EXECUTE a los roles de aplicación sin eliminar ni deshabilitar el event trigger:

```sql
REVOKE EXECUTE ON FUNCTION public.rls_auto_enable() FROM PUBLIC, anon, authenticated;
```

La función y el event trigger deben permanecer instalados; no ejecutar DROP ni deshabilitar `ensure_rls`. Antes de aplicar el cambio, confirmar que el privilegio de ejecución no es requerido por algún proceso administrativo ajeno al event trigger. Luego verificar:
1. `has_function_privilege('anon', ...)` y `has_function_privilege('authenticated', ...)` devuelven false.
2. El event trigger `ensure_rls` sigue habilitado.
3. Una tabla temporal de prueba en un entorno no productivo recibe RLS automáticamente.
4. Volver a ejecutar Security Advisors y confirmar que desaparecen ambas advertencias.

**Estado:** hallazgo confirmado; remediación documentada, todavía no aplicada. No se modificó el esquema, Auth, usuarios, datos, políticas ni configuración del proyecto.

## Cambios de plataforma relevantes

- Supabase informó que las tablas nuevas dejaron de exponerse automáticamente a Data API por defecto; desde 2026-10-30 el cambio se aplica a todos los proyectos. Al crear tablas, revisar grants y exposición explícita además de RLS.
- PostgreSQL 17 permite vistas con `security_invoker = true`; cualquier vista expuesta debe respetar RLS de las tablas subyacentes.
- El proyecto es PostgreSQL 17.11, por lo que está dentro de la versión que soporta esa opción.

## Próxima secuencia segura

1. Revisar y aprobar la revocación de EXECUTE descrita arriba.
2. Preparar el esquema mínimo de autenticación/roles y datos operativos en una rama/migración revisable.
3. Aplicarlo primero a un proyecto de prueba, no al proyecto productivo.
4. Ejecutar pruebas negativas entre dos talleres y dos perfiles antes de conectar la beta.
5. Mantener el flujo local-first hasta validar autenticación, RLS, outbox, conflictos y recuperación.
