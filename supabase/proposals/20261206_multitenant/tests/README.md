# Matriz QA propuesta — multi-taller

> Preparación documental solamente. No es una suite ejecutable ni se ha corrido contra una base.

## Estado y límite de costos

- El usuario no autoriza costos de Supabase por ahora.
- No crear development branch, proyecto alternativo, add-on ni recurso facturable.
- Cotización previamente consultada para una development branch: USD 0,01344 por hora. La rama no fue creada.
- El proyecto seleccionado sigue siendo Lubricenter; no cambiar a Lubricenter Gestión.
- El trabajo queda en la rama documental de GitHub. No se ejecutó SQL ni se modificó producción.
- La ejecución futura espera autorización explícita para cualquier recurso con costo. La opción local con CLI/Docker se evaluará primero, sin iniciarla automáticamente.

## Requisitos previos

- Base local o entorno aislado expresamente aprobado; jamás usar producción para fixtures.
- Confirmar versiones de PostgreSQL, Supabase CLI y disponibilidad de pgTAP.
- Implementar esquema final y policies revisadas.
- Crear usuarios Auth ficticios y dos talleres independientes.
- Insertar fixtures con rol de test privilegiado y ejecutar casos bajo roles JWT reales.
- Capturar estado antes/después para demostrar que intentos denegados no modificaron filas.

## Identidades de prueba

| Identidad | Taller A | Taller B | Rol |
|---|---|---|---|
| owner_a | Propietario | Ninguno | owner |
| admin_a | Miembro | Ninguno | admin |
| mech_a1 | Asignado a una orden | Ninguno | mechanic |
| mech_a2 | No asignado | Ninguno | mechanic |
| owner_b | Ninguno | Propietario | owner |
| outsider | Ninguno | Ninguno | autenticado sin membresía |

## Casos obligatorios

1. anon no lee órdenes, eventos ni membresías.
2. authenticated sin membresía no lee ni escribe en ningún taller.
3. owner_a accede a A y no ve B; owner_b accede a B y no ve A.
4. admin solo ejecuta capacidades explícitamente habilitadas.
5. mecánico solo lee/actualiza órdenes asignadas; no hace DELETE.
6. Mecánico no cambia workshop_id, asignación, creador, rol, membresía ni versión.
7. Manipular workshop_id en INSERT/UPDATE no permite cruzar talleres.
8. INSERT/UPDATE RETURNING confirma el resultado realmente autorizado.
9. Un intento denegado deja exactamente igual la fila previa.
10. Snapshot/evento no contiene costos, márgenes, caja, compras ni precios de proveedor.
11. Revocar membresía corta acceso en la siguiente evaluación de policy/consulta.
12. Misma clave de idempotencia no duplica orden ni evento.
13. Versiones concurrentes generan conflicto explícito, sin sobrescritura silenciosa.
14. Helper, si se aprueba, usa auth.uid(), no user_id externo ni user_metadata.
15. Helper deniega taller ajeno, NULL, UUID inexistente, taller suspendido y membresía revocada.
16. Eventos son append-only y no pueden ser editados/borrados por mecánicos.

## Evidencia de aceptación

- Resultado de supabase test db en base local/aislada.
- Pruebas de integración API REST y cliente móvil.
- Security Advisor sin hallazgos nuevos y revisión de Performance Advisor.
- Matriz de grants por rol/tabla/columna.
- Evidencia de aislamiento horizontal entre dos talleres.
- Rollback documentado y aprobación antes de despliegue.

## Corrección del helper privado

La versión anterior del ejemplo contenía dos definiciones consecutivas de private.is_workshop_member (primero SECURITY DEFINER, después SECURITY INVOKER) y grants contradictorios. Se corrigió eliminando ambas implementaciones: no queda un helper de autorización hasta resolver la recursión RLS y validar el patrón con pruebas.

Si una función privilegiada resulta necesaria, debe ser un predicado booleano estrecho, en esquema no expuesto, con identidad obtenida de auth.uid(), search_path vacío, objetos cualificados, sin SQL dinámico ni retorno de filas y EXECUTE limitado. SECURITY DEFINER no es el patrón por defecto: requiere justificación y revisión independiente. No conceder SELECT directo sobre tablas privadas para hacer funcionar un helper.

## Flujo local documentado por Supabase

La documentación oficial describe pgTAP para probar estructura, constraints, funciones y RLS. La CLI ejecuta archivos .sql o .pg desde supabase/tests contra la base local iniciada con supabase start; cada archivo corre en una transacción que se revierte al finalizar.

Comandos que se deben inspeccionar antes de una futura ejecución:

- supabase --version
- supabase --help
- supabase test db --help

Solo cuando el repositorio local y sus migraciones estén revisados se considerará supabase start y luego supabase test db. La plantilla 001_multitenant_contract.test.sql.example permanece como .sql.example: no forma parte de la suite que ejecuta la CLI.

La documentación muestra habilitar pgTAP en un schema separado, por ejemplo: create extension pgtap with schema extensions;. No se habilitó ni se intentó habilitar en producción.

## CI: no activar todavía

No se agregó un workflow GitHub Actions que levante Supabase automáticamente. Primero hay que comprobar que el repositorio tiene configuración local completa, migraciones reproducibles y pruebas reales. Así se evita que CI ejecute plantillas incompletas, dependa de secretos innecesarios o dispare infraestructura no autorizada.

## Referencias oficiales

- https://supabase.com/docs/guides/local-development/testing/overview
- https://supabase.com/docs/guides/local-development/cli/testing-and-linting
- https://supabase.com/docs/reference/cli/supabase-test-db
- https://supabase.com/docs/guides/database/extensions/pgtap


## Compatibilidad y cambios recientes de Supabase — 6-dic-2026

Se revisó el changelog oficial. Dos cambios afectan directamente la futura puesta en marcha:

- **Supabase CLI v3 (4-nov-2026):** trabaja local por defecto y solicita confirmación antes de cambios alojados; también elimina comandos obsoletos. Antes de usarla, identificar versión y revisar `--help`; no asumir sintaxis de CLI v2 ni autorizar cambios remotos.
- **Data API (28-abr-2026, aplicación general 30-oct-2026):** las tablas nuevas ya no quedan expuestas automáticamente. El futuro esquema privado debe permanecer fuera de los esquemas expuestos; cualquier superficie API autorizada debe configurarse explícitamente junto con GRANT y RLS.

El cambio de Kotlin SDK v4 del 1-dic-2026 solo será relevante si la aplicación Android decide actualizar esa dependencia; no se cambió ninguna dependencia en esta etapa.

Fuente: https://supabase.com/changelog.md
