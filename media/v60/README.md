# V60 · Sueños Coffee

Escena y recursos de autoría del V60, aprobados en este chat. La integración posterior aprobada usa una copia del MP4 en la guía del sitio, con el video como protagonista y la instrucción activa en una nota lateral. Los originales editables permanecen en esta carpeta.

## Pasada de realismo aprobada

La segunda versión mantiene cámara, encuadre, receta, duración y los mismos cuatro tramos. Añade 1500 fragmentos de molienda con relieve irregular; película húmeda con pequeñas ondas; cúpulas de CO₂ de tamaños distintos; papel fino con pliegues, fibras y un frente de humedad; acero cepillado y reflejos de estudio más suaves.

Se corrigen los apoyos del V60 sobre la jarra y del equipo sobre la mesa. La superficie del líquido permanece horizontal al inclinar la jarra y el volumen se calibra contra la malla renderizada. La taza se ajusta a la capacidad de la bebida y el líquido sigue sus paredes. Las gotas finales caen más rápido y sus intervalos aumentan. La jarra termina el servicio con una inclinación progresiva, en lugar de hacer desaparecer el líquido de un recipiente casi vertical.

`images/pruebas-realismo/` contiene los cuatro renders de control (90, 150, 250 y 354). `scripts/mejorar-realismo.py` aplica la segunda pasada sobre la escena base; `scripts/recalibrar-fluidos.py` permite regenerar solo las superficies y sus niveles. Ambos son herramientas de autoría: el archivo `.blend` entregado ya contiene los resultados y no ejecuta scripts al abrirse.

`images/comparacion-realismo.png` muestra la floración anterior a la izquierda y la actual a la derecha, con la misma cámara. La referencia anterior procede del commit `38e44ba`.

## Archivos

- `blender/v60-suenos.blend`: una escena editable, cámara y luces de estudio, materiales procedurales, cuatro tramos marcados. No requiere modelos, fuentes, texturas ni cachés externos.
- `videos/v60-preview.mp4`: vista previa completa, H.264, 768 × 768, 24 fps, 16 segundos, sin audio.
- `videos/desktop/v60-desktop.mp4`: derivado panorámico de escritorio, 1920 × 864, con los mismos 384 fotogramas y rangos de pasos. `scripts/crear-panoramica.py` extiende el fondo de estudio y compone los fotogramas originales; no modifica el editable. Se copia a `public/assets/v60/` junto a su imagen inicial.
- `images/v60-cuatro-pasos.png`: contacto 2 × 2; orden de lectura de izquierda a derecha y de arriba abajo.
- `revisar-v60.html`: revisión local con video, saltos a cada paso y deslizador reversible de fotogramas. Abrir directamente en el navegador; no requiere instalación ni modifica la web.
- `web/frames/v60-0001.webp` … `v60-0384.webp`: secuencia web a 768 × 768, calidad 90. Un archivo por fotograma para avanzar y retroceder sin depender de seeks de video.
- `web/images/v60-poster.webp`: fotograma 384 para movimiento reducido, desactivación manual o fallo de carga.
- `web/v60-sequence.js`: adaptador alternativo para los WebP, sin dependencias. El sitio utiliza el MP4 con su controlador `src/lib/v60-scroll.js`.
- `web/v60-manifest.json`: rangos, metadatos y fórmula de correspondencia.
- `reports/verificacion-v60.json`: comprobaciones de la escena exportada. `reports/estados-v60.json`: niveles y estado por fotograma.
- `reports/inspeccion-sombras.json`: barrido de 246 fotogramas del papel; comprueba que no reaparezca el artefacto oscuro detectado y corregido durante el render.
- `reports/verificacion-recursos.json`: integridad de los 384 WebP, dimensiones, duración/fotogramas/códec del MP4, referencias locales del HTML y hashes de los archivos principales.
- `reports/verificacion-video.json`: cuatro fotogramas decodificados del MP4 comparados con los renders de los cuatro pasos.

## Cuatro pasos

| Paso | Fotogramas inclusivos | Tiempo en video | Contenido |
| --- | --- | --- | --- |
| 01 · Prepara el filtro | 1–96 | 0:00–0:04 | Papel dentro del V60, enjuague, jarra recoge el agua, levantar V60, descartar agua en cuenco, regresar equipo y añadir café. Termina con lecho seco. |
| 02 · Deja florecer | 97–192 | 0:04–0:08 | Humectar con 60 g, expansión radial de la zona mojada, oscurecimiento y elevación del lecho, burbujas pequeñas y pausa sin vertido. |
| 03 · Vierte con intención | 193–288 | 0:08–0:12 | Añadir los 260 g restantes en círculos suaves; chorro fino continuo, filtrado y subida del nivel en la misma jarra. |
| 04 · Deja filtrar y disfruta | 289–384 | 0:12–0:16 | Cesa el vertido, hilo residual seguido de gotas, retirar V60 con papel y café, servir desde la jarra a la taza y terminar con la taza lista. |

La pausa principal de floración va de 143 a 192. El último goteo termina en 318; el servicio ocurre de 341 a 367; la pose final se sostiene de 378 a 384. Los cuatro marcadores principales están en 1, 97, 193 y 289.

Receta de referencia: **20 g de café / 320 g de agua / molienda media / 92–96 °C / 2:30–3:00 minutos reales**, comprimidos en 16 segundos. El enjuague usa 80 ml adicionales que se descartan antes de añadir café. La floración usa 60 g y el vertido principal 260 g. Rendimiento visual: 280 ml, con retención estimada de 40 g en los 20 g de café. El agua de enjuague nunca se mezcla con la bebida.

Los líquidos son geometría animada con niveles calibrados, no una simulación física de fluidos. Esto permite reproducir la secuencia y recorrerla hacia atrás sin cachés. Cada volumen se obtiene recortando el interior del recipiente por un plano horizontal y se corrige por el volumen de la propia malla, también durante el servicio. La escala es 1 unidad = 7 cm. Se comprueban los extremos de los chorros, el paso por las bocas, los apoyos, las transiciones y el volumen de jarra/taza/cuenco en poses representativas.

## Referencia del prototipo revisado

Revisión de `src/pages/BrewGuide.jsx`, `src/lib/brew-model.js` y `src/styles/brew-guide.css` antes de definir encuadre/exportación:

- La animación actual es un SVG `viewBox="0 0 600 600"`; no usa video ni WebGL.
- `BrewWalkthrough` normaliza el scroll de la sección; avanza, retrocede y permanece inmóvil al detener el scroll. No hay reproducción automática.
- Los cuatro textos siguen en el DOM durante todo el recorrido. El cambio de método desmonta el recorrido y limpia observers/listeners/RAF.
- Escritorio: dos columnas; textos a la izquierda y visual sticky a la derecha. Visual `top:106px`, `height:calc(100svh - 126px)`, máximo 800 px; arte máximo 680 px. Cada instrucción ocupa al menos 72svh.
- Hasta 700 px: visual sticky encima del texto, altura 42svh, mínimo 250 y máximo 390 px; arte máximo 345 px. Cada instrucción ocupa al menos 63svh.
- La cabecera real se mide en cada dibujo, normalmente 92 px en escritorio y 68 px en móvil. El modo reducido o la desactivación manual usa progreso 1 y conserva los cuatro textos sin recorrido extendido.

La integración actual utiliza un MP4 pausado que sigue el scroll, dentro de una escena amplia y sticky. A más de 1000 px se carga el derivado panorámico: llena todo el escenario y los cuatro textos se desplazan por el margen derecho, con atenuación en los extremos. Hasta 1000 px se conserva el video cuadrado con `object-fit: contain` y una instrucción activa; en móvil esta se coloca debajo. Se conservan los textos completos, controles, calculadora y cambio de método. Prensa francesa y espresso mantienen sus escenas originales. El póster final permite leer todos los pasos sin movimiento.

```js
const progress = Math.max(0, Math.min(1,
  (headerHeight - bounds.top) /
  Math.max(1, bounds.height - viewportHeight + headerHeight)
));
const frame = 1 + Math.round(progress * 383);
// Movimiento reducido o desactivación: mostrar web/images/v60-poster.webp.
// object-fit: contain; proporción 1:1; conservar el espacio del SVG.
```

La alternativa WebP sigue disponible para un reproductor de secuencia; no es un reemplazo directo de los nodos SVG `data-brew`. La integración aprobada usa `V60Ritual.jsx` y `v60-scroll.js`, con tiempo de video `round(progress * 383) / 24`. Títulos, receta y cantidades permanecen como texto HTML; no están incrustados en los renders.

## Reproducir/exportar

Para reconstruir desde código, partir de un archivo nuevo de Blender. `scripts/crear-v60.py` construye la escena base y conserva la escena inicial abierta. Sobre esa escena, `scripts/mejorar-realismo.py` aplica una sola vez la versión 2. `scripts/ajustar-continuidad.py` conserva el ajuste de la primera versión como referencia histórica; no ejecutarlo sobre la versión 2. `scripts/finalizar-escena.py` se ejecuta **solo en un Blender background independiente** para guardar el archivo con una única escena y apertura directa. No ejecutar ese paso en la sesión de trabajo del usuario.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background 'media/v60/blender/v60-suenos.blend' --python 'media/v60/scripts/renderizar-v60.py'
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background 'media/v60/blender/v60-suenos.blend' --python 'media/v60/scripts/verificar-v60.py'
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background 'media/v60/blender/v60-suenos.blend' --python 'media/v60/scripts/exportar-preview.py'
```

Render Cycles, 48 muestras con denoising, luces de área, AgX y fondo espresso. Se desactiva Persistent Data para evitar un artefacto de sombreado al reducir el frente de humectación. El render es reanudable y no sobrescribe fotogramas existentes salvo que se pase `-- inicio fin --force`.
