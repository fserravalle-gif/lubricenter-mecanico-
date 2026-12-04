# QA — Lubricenter Mecánico Android 1.8.8.36

**Estado:** APK beta generada y verificada estructuralmente.  
**Rama:** `fix/android-wega-native-readonly`  
**Commit de compilación:** `e546e8076e4e3c2920ed8c41ae13ec396200114a`  
**Workflow:** [GitHub Actions run 47383142895](https://github.com/fserravalle-gif/lubricenter-mecanico-/actions/runs/47383142895)  
**Artifact:** `Lubricenter-Mecanico-Android-1.8.8.36-Figma-iPhone`  
**Artifact SHA-256:** `168ef49981dc496877ee2fcc72806de895b5e3eb910af111726e417dca032047`
**APK:** `com.lubricenter.mecanico.beta36` · 32 MB · SHA-256 `fb98e6d192f621c4662d9cf1dfc32290723254dddac56c620f689be65308ff34`

## Cambios incluidos

- Inicio Mecánico alineado con el prototipo Figma aprobado (390 × 844): fondo claro, tarjeta azul-violeta, CTA cian y navegación inferior.
- Navegación visible del Mecánico: Inicio, Órdenes, Stock y Vehículos. Sin Caja, Compras ni Administración.
- Logo LC original verificado: `icons/icon-512.png`, SHA-256 `417f4ef7a06d8732ecc46250c4851cd7ef11c44ab0e531ed8404b069dd11db4f`.
- Cuatro iconos vectoriales Lucide integrados; licencia incluida en `assets/www/icons/ui/LUCIDE-LICENSE.txt`.
- Consulta oficial WEGA en Activity Android separada, de solo lectura, sin interfaz de captura de pantalla. Requiere Internet.
- 18 fotografías reales incluidas dentro del APK para primera instalación/offline. El manifiesto `vehicle-photo-manifest.json` contiene autor, licencia, atribución y fuente de cada imagen.
- Persistencia local IndexedDB/localStorage conservada.
- Instalación aislada con `applicationIdSuffix '.beta36'` y etiqueta `Lubricenter Mecánico · Beta 1.8.8.36`, para no reemplazar ni borrar datos de betas anteriores.

## Verificaciones aprobadas

- Workflow GitHub Actions: éxito.
- Gradle Android: compilación correcta.
- JavaScript: `node --check` aprobado.
- Biblioteca fotográfica: 18 archivos empaquetados y 18 entradas con autor/licencia/fuente.
- Logo: hash del PNG dentro del APK coincide con el original.
- Código de captura WEGA: ausente de `app.js`.
- Navegación Mecánico y permisos visuales: validación estática aprobada.
- APK y ZIP: integridad ZIP comprobada; `WegaActivity` y URL oficial presentes en DEX.

## Pendiente / límites conocidos

- **No se probó en una tablet física ni se completó una prueba de interfaz en emulador.** La compilación y las verificaciones estáticas sí pasaron.
- El catálogo WEGA completo no está descargado dentro del APK. La pantalla abre el catálogo oficial en una WebView nativa y necesita conexión.
- La sincronización Supabase todavía no está integrada. El proyecto Supabase seleccionado para Lubricenter no presenta tablas de negocio, migraciones de la app ni usuarios Auth; no se modificó la base.
- No se importaron datos reales del taller desde la PC. La persistencia local existe, pero una instalación nueva empieza con su propia base local.
- Es una beta `debug`, no un APK de producción firmado con un keystore comercial.

## Seguridad de instalación

El paquete `com.lubricenter.mecanico.beta36` se instala como aplicación paralela. No desinstalar ni borrar datos de versiones anteriores para probar esta beta.
