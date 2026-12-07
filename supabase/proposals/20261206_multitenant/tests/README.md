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
17. Llamar el helper `private.is_workshop_member` con IDs de taller A/B: el usuario no puede obtener `true` para un taller ajeno.
18. El helper no acepta `user_id` externo ni claims de `user_metadata` como fuente de permisos; usa la identidad verificada `auth.uid()`.
19. Usuario `anon` no puede ejecutar el helper; `authenticated` solo recibe booleano y nunca puede leer tablas privadas directamente.
20. Revocar una membresía invalida el resultado del helper en la siguiente consulta, sin esperar refrescar JWT.
21. Probar el helper con `NULL`, UUID inexistente, taller suspendido y roles vacíos/desconocidos; debe denegar por defecto.
22. Confirmar que el propietario efectivo de la función `SECURITY DEFINER` y sus privilegios son mínimos; no existe SQL dinámico y `search_path` está vacío.

## Evidencia de aceptación

- Resultado de `supabase test db` en el entorno aislado.
- Resultado de pruebas de integración para API REST y cliente móvil.
- Security Advisor sin hallazgos nuevos y revisión de Performance Advisor.
- Matriz de grants por rol/tabla/columna.
- Evidencia de pruebas horizontales entre talleres.
- Rollback documentado y aprobación antes de cualquier despliegue.

No ejecutar hasta convertir este diseño en migraciones revisadas y configurar el entorno aislado.


## Pruebas específicas del helper privado

El archivo `001_private_workshops_memberships.sql.example` propone como alternativa a validar un helper booleano `SECURITY DEFINER` dentro del esquema no expuesto. Es una decisión sensible porque la función ejecuta con privilegios de su propietario.

Antes de aceptar ese patrón, la revisión debe demostrar:

- `auth.uid()` se consulta dentro del cuerpo; no se recibe identidad desde el cliente.
- Solo se consultan `private.workshops` y `private.staff_memberships`; no hay SQL dinámico ni retorno de filas.
- `search_path = ''` y todas las relaciones/funciones están cualificadas.
- `EXECUTE` está revocado a `PUBLIC` y `anon`, y concedido únicamente a `authenticated`.
- No existe `SELECT` directo para `anon` ni `authenticated` sobre las tablas privadas.
- El resultado cambia inmediatamente cuando se suspende el taller o se revoca la membresía.
- Los tests se ejecutan como los roles JWT reales y verifican también el resultado de `RETURNING`.

La alternativa `SECURITY INVOKER` no funciona si el invocador carece de privilegios de lectura sobre las tablas privadas. No concederlos a ciegas: primero resolver el modelo de autorización y la posible recursión RLS. Ninguna de estas opciones está aprobada para producción.


## Preparación del ejecutor pgTAP (documentación oficial consultada: 6-dic-2026)

Supabase documenta pgTAP como framework para probar estructura, constraints, funciones y RLS. El flujo soportado para pruebas locales es:

```bash
# En una copia local del repositorio, primero inspeccionar la CLI instalada:
supabase --version
supabase --help
supabase test db --help

# Solo después de revisar config y migraciones locales:
supabase start
supabase test db
```

La CLI ejecuta archivos `.sql` o `.pg` desde `supabase/tests` contra la base local iniciada con `supabase start`; cada archivo corre en una transacción que se revierte al finalizar. No apuntar esta ejecución a la URL ni credenciales del proyecto productivo.

La plantilla `001_multitenant_contract.test.sql.example` está guardada aquí como `.sql.example` intencionalmente: no forma parte del conjunto que ejecuta la CLI y todavía no es una suite aceptada. Solo después de implementar el esquema y policies en un entorno aislado se copiará/adaptará a `supabase/tests/*.test.sql`, revisando cada assertion y ejecutando la suite.

Para pgTAP, la documentación oficial muestra habilitar la extensión en un schema separado, por ejemplo:

```sql
create extension pgtap with schema extensions;
```

No se habilitó ni se intentó habilitar en el proyecto de producción.

## Entorno aislado: control de costos

No se creó una rama Supabase todavía. La cotización consultada para una development branch del proyecto seleccionado fue **USD 0,01344 por hora**. La rama puede generar cargos mientras exista. Hace falta autorización explícita del usuario para crearla; hasta entonces el trabajo permanece en esta rama documental de GitHub y no hay base aislada ejecutable.

No crear un proyecto alternativo ni cambiar el proyecto Supabase seleccionado. Una vez autorizado el costo, crear una sola rama temporal, esperar `ACTIVE_HEALTHY`, comprobar extensiones y migraciones heredadas, y recién entonces ejecutar tests. La rama no hereda datos productivos; no asumir que incluye datos reales ni importar datos privados.
