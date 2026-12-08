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


## Segunda pasada de inspección estática (8/12/2026)
- Se confirmó que la vista WEGA de esta APK es una base técnica local (productos y aplicaciones guardadas), con botón que abre `https://app.wega.com.ar/catalogo/` mediante el puente nativo `lubricenterBridge.openWega()` cuando está disponible; en ausencia del puente abre el sitio externo en una pestaña.
- La captura de pantalla del catálogo está implementada en el JavaScript web: vista previa, selección del producto WEGA destino y guardado local de la imagen. Sin embargo, las acciones de captura y edición de aplicaciones están condicionadas al rol propietario; el perfil Mecánico no recibe esas acciones.
- El texto de la interfaz describe Chromium integrado, sesión persistente y captura manual, pero esta inspección estática no demuestra que el WebView/Chromium se abra correctamente en un teléfono ni que el catálogo remoto permita el flujo.
- La función `allowedViews()` limita el rol Mecánico a `mechanic`, `inventory` y `wega`; además `applyRoleAccess()` oculta navegación administrativa y edición de perfil. Sigue pendiente comprobar PIN, apertura inicial y navegación en un dispositivo real.
- La búsqueda en `app.js` localizó funciones explícitas de impresión A4 y apertura de WhatsApp, pero el enlace de WhatsApp solo precarga texto y pide adjuntar manualmente el PDF. No se localizó API Web Share, vibración ni ajustes en ese archivo.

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

## Recuperación del proyecto fuente 1.8.8.29 (8/12/2026)
- GitHub Actions run #2 `48067983647` terminó SUCCESS y publicó el artefacto temporal `Lubricenter-Android-1.8.8.29-source-inspection`.
- Artefacto descargado y verificado localmente: `/mnt/data/Lubricenter-Android-1.8.8.29-source-inspection.zip`, 184,650 bytes; ZIP contiene 31 archivos, incluidos Gradle, AndroidManifest, MainActivity.java y assets web completos.
- Fuente base recuperada localmente; todavía no se modificó ni compiló. APK estable 1.8.8.33 preservada.
- Retención del artefacto en GitHub: hasta 15/12/2026. Mantener copia local y verificar hash antes de editar.

## Hallazgo bloqueante confirmado en el código fuente (8/12/2026)
- `MainActivity.java` no registra `addJavascriptInterface` ni declara una clase puente `lubricenterBridge`, aunque `app.js` invoca `window.lubricenterBridge.openWega()` para abrir el catálogo integrado.
- El `WebViewClient.shouldOverrideUrlLoading()` devuelve `true` para todo host distinto de `appassets.androidplatform.net`; por lo tanto, la navegación al dominio oficial WEGA queda bloqueada dentro del WebView. El fallback `window.open()` tampoco tiene un manejador nativo de ventanas nuevas (`WebChromeClient.onCreateWindow`).
- Resultado: el botón «Abrir WEGA integrado · Chromium» no tiene un camino nativo funcional en este proyecto fuente tal como está. Esto explica el pendiente reportado, pero aún debe confirmarse con prueba dinámica.
- La app web registra `onWegaScreenshot` como callback JavaScript; no existe implementación nativa que entregue capturas. La captura no está resuelta para Android.
- `AndroidManifest.xml` declara `allowBackup=true`; revisar y desactivar respaldo automático de datos locales sensibles antes de publicar una versión estable.
- No se encontraron `gradlew` ni wrapper en el ZIP fuente; el workflow instala Gradle 8.9 en el runner. Compilación local no disponible en este entorno (no se encontró Gradle ni Android SDK).
- No se modificó todavía el código fuente ni se generó APK nueva. Próxima implementación segura: puente nativo acotado para abrir WEGA en WebView interno con allowlist de dominios, navegación de regreso y bloqueo de enlaces externos no confiables; decidir captura nativa por separado y probar en dispositivo.
