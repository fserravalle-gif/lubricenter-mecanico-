# Matriz QA propuesta — multi-taller

> Diseño solamente. No es una suite ejecutable ni se ha corrido contra la base actual.

## Requisitos previos

- Entorno Supabase aislado y aprobado; jamás usar producción para fixtures.
- Confirmar versión PostgreSQL, Supabase CLI y disponibilidad de pgTAP.
- Crear usuarios Auth de prueba y dos talleres independientes.
- Fixtures insertados por rol de test privilegiado; ejecutar los casos bajo los roles JWT correspondientes.
- Capturar estado antes/después para demostrar que los intentos denegados no modificaron filas.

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

1. `anon`: no puede leer órdenes, eventos ni membresías.
2. `authenticated` sin membresía: no puede leer ni escribir en ningún taller.
3. `owner_a`: accede al taller A y no ve datos del taller B.
4. `owner_b`: accede al taller B y no ve datos del taller A.
5. `admin_a`: solo puede ejecutar capacidades explícitamente habilitadas.
6. `mech_a1`: puede leer y actualizar únicamente la orden asignada.
7. `mech_a2`: no puede leer ni actualizar una orden asignada a otro mecánico.
8. Mecánico no puede cambiar `workshop_id`, asignación, creador, rol, estado de membresía o versión.
9. Mecánico no puede hacer DELETE ni modificar/borrar eventos históricos.
10. Manipular `workshop_id` en INSERT/UPDATE no permite cruzar talleres.
11. `INSERT/UPDATE ... RETURNING` devuelve solo filas autorizadas; probar el resultado real y no inferir éxito por ausencia de error.
12. Un intento denegado deja exactamente igual la fila previa.
13. Snapshot/evento no contiene columnas de costo, margen, caja, compras ni precio de proveedor.
14. Revocar una membresía activa corta el acceso en la siguiente evaluación de policy/consulta, sin depender de refrescar claims editables.
15. Repetir una operación con la misma clave de idempotencia no duplica la orden ni el evento.
16. Versiones concurrentes: conflicto detectado y reportado, sin sobrescribir silenciosamente.

## Evidencia de aceptación

- Resultado de `supabase test db` en el entorno aislado.
- Resultado de pruebas de integración para API REST y cliente móvil.
- Security Advisor sin hallazgos nuevos y revisión de Performance Advisor.
- Matriz de grants por rol/tabla/columna.
- Evidencia de pruebas horizontales entre talleres.
- Rollback documentado y aprobación antes de cualquier despliegue.

No ejecutar hasta convertir este diseño en migraciones revisadas y configurar el entorno aislado.
