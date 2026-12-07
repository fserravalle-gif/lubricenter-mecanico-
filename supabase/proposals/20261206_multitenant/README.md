# Propuesta aislada — autorización multi-taller

> **NO EJECUTAR. NO ES UNA MIGRACIÓN.** Estos archivos son material de diseño para revisión. No están en `supabase/migrations`, no deben aplicarse a producción ni a un proyecto compartido. Contienen decisiones pendientes y requieren adaptación al esquema real, revisión de seguridad y pruebas en un entorno aislado.

## Contexto verificado

La base seleccionada `granmbgyeajfhgydwqet` tiene catálogo y servicios con RLS, pero todavía no tiene usuarios de Auth, perfiles, membresías, roles ni órdenes de trabajo sincronizadas. La superficie actual no implementa sincronización multiusuario. La APK debe seguir funcionando localmente; este diseño no activa ninguna conexión ni cambia la app.

## Objetivo

Preparar una arquitectura multi-taller donde:
- cada taller tenga un propietario inequívoco;
- propietario y administrador gestionen miembros según capacidades explícitas;
- el mecánico vea únicamente órdenes asignadas y datos operativos mínimos;
- la aplicación de clientes permanezca separada y no herede permisos internos;
- caja, compras, costos, márgenes y datos financieros queden fuera del payload mecánico;
- la sincronización offline use idempotencia y control de versiones.

## Archivos

- `001_private_workshops_memberships.sql.example`: borrador de esquema privado y membresías.
- `002_work_orders_snapshots.sql.example`: borrador de órdenes operativas, eventos y políticas de acceso.
- `tests/README.md`: matriz de pruebas negativas y condiciones para un futuro test pgTAP.

## Decisiones que siguen bloqueadas

1. Identidad verificada del primer propietario y proceso de bootstrap.
2. Contrato final de datos de orden de trabajo y campos visibles al mecánico.
3. Permisos granulares del administrador.
4. Estrategia de asignación/reasignación y cierre de órdenes.
5. Entorno aislado, versión de Supabase CLI y disponibilidad de pgTAP.
6. Pruebas con dos talleres y usuarios reales de prueba.

No se debe usar `user_metadata` para autorización. La autorización debe derivarse de membresías persistidas y verificarse en el servidor/DB. No se debe incluir `service_role` en clientes.

## Secuencia propuesta

1. Revisar los ejemplos y cerrar decisiones pendientes.
2. Crear un entorno aislado sin datos reales ni costos inesperados.
3. Inspeccionar versión, extensiones, grants y configuración Data API de ese entorno.
4. Convertir el diseño aprobado en migraciones usando Supabase CLI, nunca copiando estos ejemplos directamente.
5. Ejecutar pgTAP y pruebas de integración negativas.
6. Revisar Security Advisor y Performance Advisor.
7. Integrar cambios de aplicación en una rama separada, manteniendo APK estable.
8. Solo con aprobación explícita, plan de rollback y evidencia de QA, planificar despliegue.

## Advertencias técnicas

- RLS no sustituye GRANT; se requieren ambos.
- Las policies de UPDATE deben incluir `USING` y `WITH CHECK`.
- UPDATE requiere también una policy SELECT compatible.
- No confiar en un `workshop_id` enviado por el cliente sin comprobar membresía.
- No exponer tablas del esquema privado por Data API.
- Evitar `SECURITY DEFINER`; preferir `SECURITY INVOKER`. Si una función privilegiada resulta imprescindible, justificarla, fijar `search_path`, cualificar objetos y restringir EXECUTE.
- Las vistas expuestas deben usar `security_invoker = true` y proyectar solo columnas autorizadas.
- No conceder DELETE al rol mecánico.
- No incluir campos financieros en snapshots ni eventos del mecánico.
- El PIN local no constituye identidad remota.
