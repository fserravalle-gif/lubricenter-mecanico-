# Contrato de pruebas API — órdenes multi-taller

> **Especificación, no código ejecutable.** No apunta a ningún endpoint real y no se ha ejecutado contra Supabase. Los nombres de rutas son lógicos; deberán mapearse al cliente/API final después de aprobar el esquema.

## 1. Modelo de fixtures aislados

Crear dos talleres ficticios (A y B) y seis identidades Auth efímeras:
- owner A y owner B;
- admin A con capacidades de gestión habilitadas;
- admin A limitado sin capacidad financiera;
- mecánico A asignado y mecánico A no asignado;
- usuario autenticado sin membresía.

Cada fixture debe tener identificadores aleatorios generados en el entorno aislado. Nunca reutilizar datos personales o credenciales reales.

## 2. Contrato de respuestas

| Operación | Identidad | Resultado esperado | Verificación obligatoria |
|---|---|---|---|
| Leer listado de órdenes | anon | Denegado / conjunto vacío sin filtración | No aparecen IDs ni datos de órdenes |
| Leer orden A | owner A | Permitido | Solo taller A |
| Leer orden B | owner A | Denegado / no visible | No confirmar existencia de una orden ajena |
| Leer orden asignada | mecánico asignado A | Permitido | Solo campos operativos |
| Leer orden no asignada | mecánico A no asignado | Denegado / no visible | No aparecen notas ni datos del cliente |
| Crear orden | mecánico | Denegado salvo permiso explícito futuro | Ninguna fila insertada |
| Actualizar diagnóstico | mecánico asignado | Permitido | Solo columnas autorizadas |
| Cambiar asignación o taller | mecánico | Denegado | Fila original intacta |
| Eliminar orden/evento | mecánico | Denegado | Historial intacto |
| Leer finanzas | mecánico / admin limitado | Denegado | No hay columnas ni endpoint accesible |
| Gestionar miembros | admin con capacidad | Permitido dentro de A | No puede gestionar B |
| Gestionar miembros | admin sin capacidad | Denegado | Ninguna membresía alterada |
| Repetir evento idempotente | misma identidad/clave | Una sola operación efectiva | Conteo permanece en uno |

La API no debe revelar si un recurso ajeno existe. Para lecturas de IDs no autorizados, una respuesta indistinguible de “no encontrado” es preferible a confirmar su existencia.

## 3. Pruebas de manipulación de requests

Para cada caso, capturar respuesta HTTP, cuerpo y estado DB antes/después:

- sustituir `workshop_id` por el ID del taller B;
- sustituir `assigned_mechanic_user_id` por el usuario de otro taller;
- enviar `created_by_user_id` de otra persona;
- agregar propiedades no permitidas al JSON (costos, margen, caja, compras, precio proveedor);
- cambiar `status` directamente a un estado reservado al propietario;
- usar un JWT de usuario autenticado sin membresía;
- repetir la misma clave de idempotencia con payload idéntico y luego con payload distinto;
- reintentar una operación con una versión anterior de la orden.

**Criterio:** el servidor rechaza o ignora campos no autorizados; nunca confía en el payload para determinar rol, propietario o taller. No hay mutaciones parciales ante una denegación.

## 4. Contrato de sincronización offline

- Cada mutación lleva `idempotency_key`, `workshop_id` de contexto y `base_version`.
- El servidor obtiene identidad desde la sesión autenticada, no desde el cuerpo.
- Una operación repetida con la misma clave no duplica datos.
- Si `base_version` está desactualizada, devolver conflicto explícito con versión vigente y no sobrescribir automáticamente.
- Los eventos aceptados se guardan en historial append-only.
- Logout o revocación invalida operaciones pendientes del usuario y elimina caché privada local; los datos no enviados deben quedar en estado visible de recuperación, no borrarse silenciosamente.
- Al cambiar de taller o usuario, limpiar el contexto anterior antes de mostrar información.

## 5. Evidencia requerida por prueba

Guardar en CI (sin secretos ni datos personales):
1. identificador del caso;
2. rol de prueba;
3. operación y resultado HTTP;
4. cantidad de filas antes/después;
5. afirmación RLS/grant evaluada;
6. resultado esperado y obtenido;
7. versión del esquema y commit probado.

No guardar JWT, refresh tokens, claves API, números de teléfono ni matrículas reales en logs de CI.

## 6. Puertas de aceptación

No habilitar sincronización real hasta cumplir todo:
- [ ] Migraciones revisadas y aplicadas únicamente en entorno aislado.
- [ ] Grants y policies revisados tabla por tabla y columna por columna.
- [ ] SELECT/INSERT/UPDATE/DELETE probados con roles anon y authenticated.
- [ ] UPDATE verificado con policy SELECT, `USING` y `WITH CHECK`.
- [ ] Dos talleres no pueden cruzar lecturas ni escrituras.
- [ ] El mecánico solo accede a órdenes asignadas.
- [ ] Datos financieros no aparecen en esquema, API, logs ni caché mecánica.
- [ ] Revocación de membresía comprobada sin depender de claims editables.
- [ ] Reintentos y conflictos offline probados.
- [ ] Security Advisor sin nuevos hallazgos.
- [ ] Backup/rollback y procedimiento de recuperación ensayados.
- [ ] Pruebas físicas en Android y QA de regresión de la APK estable.

## 7. Límite actual

Este contrato no demuestra que el sistema ya cumpla los controles. Es una especificación para convertir en tests pgTAP y pruebas de integración cuando exista un esquema aprobado y un entorno aislado. No habilitar producción por tener esta documentación.
