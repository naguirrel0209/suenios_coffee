# V60 · Sueños Coffee

Entrega independiente del sitio, aprobada en este chat. Solo se trabaja el V60.

## Archivos

- `v60-suenos.blend`: una escena editable, cámara y luces de estudio, materiales procedurales, cuatro tramos marcados. No requiere modelos, fuentes, texturas ni cachés externos.
- `v60-preview.mp4`: vista previa completa, H.264, 768 × 768, 24 fps, 16 segundos, sin audio.
- `v60-cuatro-pasos.png`: contacto 2 × 2; orden de lectura de izquierda a derecha y de arriba abajo.
- `revisar-v60.html`: revisión local con video, saltos a cada paso y deslizador reversible de fotogramas. Abrir directamente en el navegador; no requiere instalación ni modifica la web.
- `web/frames/v60-0001.webp` … `v60-0384.webp`: secuencia web a 768 × 768, calidad 90. Un archivo por fotograma para avanzar y retroceder sin depender de seeks de video.
- `web/v60-poster.webp`: fotograma 384 para movimiento reducido, desactivación manual o fallo de carga.
- `web/v60-sequence.js`: adaptador opcional sin dependencias. Está preparado, pero el sitio **no lo importa**.
- `web/v60-manifest.json`: rangos, metadatos y fórmula de correspondencia.
- `verificacion-v60.json`: comprobaciones de la escena exportada. `estados-v60.json`: niveles y estado por fotograma.
- `inspeccion-sombras.json`: barrido de 246 fotogramas del papel; comprueba que no reaparezca el artefacto oscuro detectado y corregido durante el render.
- `verificacion-recursos.json`: integridad de los 384 WebP, dimensiones, duración/fotogramas/códec del MP4, referencias locales del HTML y hashes de los archivos principales.
- `verificacion-video.json`: cuatro fotogramas decodificados del MP4 comparados con los renders de los cuatro pasos.

## Cuatro pasos

| Paso | Fotogramas inclusivos | Tiempo en video | Contenido |
| --- | --- | --- | --- |
| 01 · Prepara el filtro | 1–96 | 0:00–0:04 | Papel dentro del V60, enjuague, jarra recoge el agua, levantar V60, descartar agua en cuenco, regresar equipo y añadir café. Termina con lecho seco. |
| 02 · Deja florecer | 97–192 | 0:04–0:08 | Humectar con 60 g, expansión radial de la zona mojada, oscurecimiento y elevación del lecho, burbujas pequeñas y pausa sin vertido. |
| 03 · Vierte con intención | 193–288 | 0:08–0:12 | Añadir los 260 g restantes en círculos suaves; chorro fino continuo, filtrado y subida del nivel en la misma jarra. |
| 04 · Deja filtrar y disfruta | 289–384 | 0:12–0:16 | Cesa el vertido, hilo residual seguido de gotas, retirar V60 con papel y café, servir desde la jarra a la taza y terminar con la taza lista. |

La pausa principal de floración va de 143 a 192. El último goteo termina en 318; el servicio ocurre de 341 a 367; la pose final se sostiene de 378 a 384. Los cuatro marcadores principales están en 1, 97, 193 y 289.

Receta de referencia: **20 g de café / 320 g de agua / molienda media / 92–96 °C / 2:30–3:00 minutos reales**, comprimidos en 16 segundos. El enjuague usa 80 ml adicionales que se descartan antes de añadir café. La floración usa 60 g y el vertido principal 260 g. Rendimiento visual: 280 ml, con retención estimada de 40 g en los 20 g de café. El agua de enjuague nunca se mezcla con la bebida.

Los líquidos son geometría animada con niveles calibrados, no una simulación física de fluidos. Esto permite reproducir la secuencia y recorrerla hacia atrás sin cachés. Las superficies se compensan al inclinar la jarra; el volumen se calibra en sus poses verticales. La escala es 1 unidad = 7 cm. Chorros y extremos se comprueban contra sus recipientes.

## Referencia del prototipo revisado

Revisión de `src/BrewGuide.jsx`, `src/brew-model.js` y `src/brew-guide.css` antes de definir encuadre/exportación:

- La animación actual es un SVG `viewBox="0 0 600 600"`; no usa video ni WebGL.
- `BrewWalkthrough` normaliza el scroll de la sección; avanza, retrocede y permanece inmóvil al detener el scroll. No hay reproducción automática.
- Los cuatro textos siguen en el DOM durante todo el recorrido. El cambio de método desmonta el recorrido y limpia observers/listeners/RAF.
- Escritorio: dos columnas; textos a la izquierda y visual sticky a la derecha. Visual `top:106px`, `height:calc(100svh - 126px)`, máximo 800 px; arte máximo 680 px. Cada instrucción ocupa al menos 72svh.
- Hasta 700 px: visual sticky encima del texto, altura 42svh, mínimo 250 y máximo 390 px; arte máximo 345 px. Cada instrucción ocupa al menos 63svh.
- La cabecera real se mide en cada dibujo, normalmente 92 px en escritorio y 68 px en móvil. El modo reducido o la desactivación manual usa progreso 1 y conserva los cuatro textos sin recorrido extendido.

El formato cuadrado permite conservar el equipo sin recortes en ese espacio. Para una integración posterior, reemplazar solamente la representación visual por la secuencia y conservar textos, controles, estructura sticky, cambio de método y limpieza del recorrido. Este lote no cambia ninguno de esos archivos.

```js
const progress = Math.max(0, Math.min(1,
  (headerHeight - bounds.top) /
  Math.max(1, bounds.height - viewportHeight + headerHeight)
));
const frame = 1 + Math.round(progress * 383);
// Movimiento reducido o desactivación: mostrar web/v60-poster.webp.
// object-fit: contain; proporción 1:1; conservar el espacio del SVG.
```

Los recursos raster requieren conectar un reproductor de secuencia al progreso actual; no son un reemplazo directo de los nodos SVG `data-brew`. El adaptador incluido prepara esa conexión sin activarla en el sitio. Títulos, receta y cantidades permanecen como texto HTML; no están incrustados en los renders.

## Reproducir/exportar

`crear-v60.py` construye una escena nueva en Blender y conserva la escena abierta. `ajustar-continuidad.py` documenta los ajustes aplicados; la escena entregada ya los incluye. `finalizar-escena.py` se ejecuta **solo en un Blender background independiente** para guardar el archivo con una única escena y apertura directa. No ejecutar ese paso en la sesión de trabajo del usuario.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background 'videos/v60/v60-suenos.blend' --python 'videos/v60/renderizar-v60.py'
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background 'videos/v60/v60-suenos.blend' --python 'videos/v60/verificar-v60.py'
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background 'videos/v60/v60-suenos.blend' --python 'videos/v60/exportar-preview.py'
```

Render Cycles, 40 muestras con denoising, luces de área, AgX y fondo espresso. Se desactiva Persistent Data para evitar un artefacto de sombreado al reducir el frente de humectación. El render es reanudable y no sobrescribe fotogramas existentes salvo que se pase `-- inicio fin --force`.
