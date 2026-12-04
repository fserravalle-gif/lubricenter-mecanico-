# Norma obligatoria de identidad visual — Lubricenter

**Estado: OBLIGATORIA / EXCLUYENTE**

La imagen oficial de marca de Lubricenter es el recurso visual maestro para todos los productos digitales del negocio. Se conserva en la Biblioteca de ChatGPT en `/Lubricenter/Marca/` con estos archivos:
- `lubricenter-marca-oficial-original.jpeg` — original maestro.
- `lubricenter-icono-app-512.png` — adaptación técnica cuadrada para icono.
- `lubricenter-cabecera-oficial.jpg` — cabecera institucional.
- `NORMA-IDENTIDAD-VISUAL-LUBRICENTER.md` — norma completa.
- `brand-manifest.json` — manifiesto.

## Aplicación obligatoria
Esta identidad debe estar presente en toda nueva APK, app móvil, PWA, sistema de gestión de escritorio, instalador, ejecutable, panel, web o herramienta de Lubricenter. Debe utilizarse como icono de inicio/launcher y como logotipo/cabecera según el formato de cada plataforma.

## Prohibiciones
- No reemplazarla por otro logo, imagen generada, marca o recurso de terceros.
- No volver a preguntar al usuario qué logo quiere ni pedirle que lo vuelva a subir.
- No publicar un paquete sin comprobar que el icono/identidad está incluido en el artefacto final.

## Adaptaciones técnicas
Se permite recortar, redimensionar, convertir a PNG/ICO/ICNS/SVG contenedor u otros formatos técnicos requeridos por cada sistema, siempre derivando del original y preservando el aspecto reconocible. No rediseñar ni inventar una identidad alternativa.

## Proyectos existentes
Integrar en ramas/copies de trabajo, respaldar primero y preservar versiones funcionales. La APK estable y el sistema de escritorio aprobado no se reemplazan hasta compilar y probar los nuevos artefactos. En el sistema de escritorio Lubricenter 1.8.2.1 se respeta el congelamiento funcional: solo se autoriza esta incorporación visual, sin cambios funcionales.

## Criterio de aceptación
Antes de dar por entregada cualquier APK/EXE/PWA:
1. Verificar los recursos de marca dentro del paquete.
2. Verificar el icono mostrado por el sistema operativo o instalador cuando sea posible.
3. Verificar la cabecera/pantalla institucional correspondiente.
4. Registrar versión, hash y pruebas realizadas.
5. Informar explícitamente cualquier integración pendiente.

La Biblioteca `/Lubricenter/Marca/` es la fuente maestra permanente. No depender de adjuntos temporales ni de que el usuario vuelva a proporcionar la imagen.
