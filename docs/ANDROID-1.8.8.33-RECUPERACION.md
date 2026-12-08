# Lubricenter Mecánico Android — recuperación y control 1.8.8.33

Fecha de revisión: 2026-12-08

## Artefacto recuperado
- Workflow: GitHub Actions run 47444337311 (run #48), resultado SUCCESS.
- Commit de origen: 9a8788ab8bcf7c8ff485951750ec0bd12eaef60a.
- Artefacto: `Lubricenter-Mecanico-Android-1.8.8.33-restaurada-fotos`.
- El ZIP del artefacto contiene únicamente `app-debug.apk`; no contiene el proyecto Android fuente.
- APK: 2,435,716 bytes.
- SHA-256: `f93f847d596a66aef057a8609189d317d18eeced5d98764bc0daaca9400cade0`.

## Contenido confirmado dentro del APK
- `assets/www/app.js`, `index.html`, `styles.css`.
- `vehicle-photo-library.mjs` y `assets/vehiculo-vistas-lubricenter.webp`.
- Logos SVG de Lubricenter y datos auxiliares locales.
- Recursos launcher `ic_launcher.webp` y `ic_launcher_round.webp` presentes en recursos mipmap.

## Hallazgos funcionales de inspección estática
- La orden de trabajo genera una hoja imprimible A4 con diagrama del vehículo, trabajos, observaciones y firmas Propietario/Encargado.
- El botón WhatsApp abre `wa.me` con el texto de la orden; el propio texto indica que el PDF debe adjuntarse manualmente. No hay envío automático del PDF junto al mensaje.
- La impresión utiliza `window.print()` desde un iframe; no se encontró integración PDF dedicada como jsPDF/html2pdf.
- No se encontró uso de `navigator.share`, `navigator.canShare` ni `navigator.vibrate` en el JavaScript empaquetado.
- No se encontró pantalla/función de ajustes en el JavaScript empaquetado por búsqueda estática.
- El código contiene controles de rol y limita las vistas del perfil Mecánico a órdenes, inventario y WEGA; esto requiere prueba dinámica para validar el comportamiento real.

## Pendientes de producto
1. Integrar compartir el archivo PDF real mediante Android Sharesheet / Web Share API con fallback a impresión y WhatsApp con texto.
2. Integrar WEGA como vista embebida de solo lectura, verificando permisos, navegación y compatibilidad del sitio remoto antes de implementar.
3. Agregar ajustes locales: tamaño de texto, modo noche y vibración táctil opcional, sin modificar persistencia ni roles.
4. Probar en dispositivo Android real: PIN Mecánico, apertura directa, crear/editar/guardar orden, stock, fotos, WEGA, imprimir/compartir, rotación vertical/horizontal y tablet landscape.

## Límites de esta revisión
- Se verificó el archivo APK, su hash y contenido interno; no se ejecutó en un dispositivo Android.
- El artefacto descargado no incluye el proyecto Android fuente. No modificar ni sustituir la APK aprobada hasta recuperar el ZIP fuente exacto y ejecutar compilación + pruebas.
- Mantener la aplicación local-first. No crear recursos ni ramas pagas de Supabase. No tocar la aplicación de escritorio.
- Esta nota registra hallazgos; no afirma que las mejoras pendientes ya estén implementadas.
