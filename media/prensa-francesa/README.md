# Prensa francesa · Guía de Sueños Coffee

Lote de animación aprobado el 8 de diciembre de 2026. Se abrió y trabajó directamente en Blender sobre `legacy/blender/prensa-francesa-animada.blend`, reutilizando el vidrio, el cobre, la taza, la mesa, las tres luces, los controles y el planteamiento de descenso y vertido. Los originales permanecen intactos. Este lote prepara recursos; no modifica ni integra nada en `src/` o `public/`.

## Entregables

- `blender/prensa-francesa-guia.blend`: copia editable, 576 fotogramas, 24 fps, cuatro tramos marcados. Resolución de autoría 1280 × 960 y 96 muestras Cycles. Geometría animada horneada, materiales procedurales y luces internas; no necesita texturas, cachés o scripts externos para reproducirla.
- `videos/prensa-francesa-guia-preview.mp4`: secuencia completa H.264, 960 × 720, 24 fps, 24 segundos, sin audio ni instrucciones incrustadas. GOP de 12 fotogramas y sin B-frames para facilitar el recorrido reversible.
- `web/frames/prensa-0001.webp` … `prensa-0576.webp`: un WebP por fotograma, 960 × 720, calidad 90, Cycles 48 muestras y denoising.
- `web/images/prensa-inicio.webp`: primer fotograma. `web/images/prensa-poster.webp`: taza servida para movimiento reducido, pausa manual o error de carga.
- `web/images/prensa-paso-01.webp` … `web/images/prensa-paso-04.webp`: cuatro estados fijos alternativos para conservar una ilustración por instrucción.
- `web/prensa-manifest.json`: rangos y correspondencia con el scroll. `web/prensa-sequence.js`: adaptadores opcionales de WebP y MP4, sin dependencias; no están conectados al sitio.
- `revisar-prensa.html`: abrir en un navegador para revisar el MP4, saltar a cada paso y recorrer los 576 fotogramas en ambos sentidos. No usa servicios externos ni requiere instalar paquetes.
- `images/prensa-cuatro-pasos.png`: contacto de cuatro momentos, orden de lectura habitual: molienda, mezcla, infusión y vertido.
- `reports/estados.json`: cantidades y controles en cada fotograma. `reports/verificacion-escena.json`: volumen de las mallas, encuadre, continuidad y balance. `reports/integridad.json`: tamaño y SHA-256 de los recursos renderizados. `reports/verificacion-recursos.json`, `reports/verificacion-video.json` y `reports/verificacion-adaptador.json`: integridad de medios, comparación de fotogramas decodificados y comportamiento de los controles reversibles.

## Cuatro tramos

| Paso | Fotogramas inclusivos | Tiempo del MP4 | Acción |
| --- | --- | --- | --- |
| 01 · Comienza con el café | **1–144** | **0:00–0:06** | Tapa retirada; precalentar con 80 ml adicionales, descartar en cuenco separado, retornar la prensa y añadir molienda gruesa desde un cucharón. Los fragmentos se asientan. |
| 02 · Añade agua y mezcla | **145–288** | **0:06–0:12** | Verter 480 g de agua; subir el nivel, humectar la molienda, mover partículas y mezclar con cuchara. Retirar la cuchara y amortiguar las ondas. |
| 03 · Dale su tiempo | **289–432** | **0:12–0:18** | Colocar tapa con el émbolo arriba; pausa visual con movimiento progresivamente más tenue. Representa unos cuatro minutos reales. |
| 04 · Baja el émbolo y sirve | **433–576** | **0:18–0:24** | Descender sin mover la tapa, comprimir posos, levantar e inclinar hacia la taza, servir con descenso/subida sincronizados, regresar y sostener la taza servida en el encuadre. |

Hitos: precalentado 11–35; descarte 69–89; molienda 109–138; agua 152–216; cuchara 222–288; colocación de tapa 296–324; reposo principal 330–432; émbolo 438–484; inclinación 490–516; servicio 517–553; retorno 551–568; pose final 568–576. Los límites de los tres cambios de paso conservan la posición de prensa, taza, tapa y émbolo.

## Receta y representación del líquido

Referencia: **30 g de café, molienda gruesa; 480 g de agua a 92–96 °C; unos cuatro minutos de infusión**, comprimidos en 24 segundos. Los 80 ml de precalentado son adicionales y terminan en el cuenco; no llegan a la taza. La taza recibe 420 ml y quedan 60 ml de retención estimada con los posos. Esta estimación sirve para la continuidad visual y no sustituye una medición del rendimiento real.

El modelo de prensa se reutiliza a escala uniforme 0.82 para representar una capacidad adecuada a la receta. La taza existente se reutiliza a escala 1.45 para admitir todo el rendimiento visual con espacio libre. El vidrio, el cobre, el asa, las mallas del filtro y las luces originales se conservan.

Los líquidos son mallas cerradas con claves de forma. Una cuadratura del cilindro calcula el plano horizontal y conserva volumen durante la inclinación. El ángulo de servicio se ajusta para que el líquido alcance el borde interior del pico antes de emitir el chorro; la prensa se eleva para mantener el pico por encima del borde de la taza. El chorro sigue una trayectoria balística; la taza recibe el volumen con tres fotogramas de retraso para representar el líquido en vuelo. Al colocar la tapa, el filtro primero se eleva, después se centra sobre la boca y finalmente entra verticalmente, sin atravesar el vidrio. El filtro limita la altura de las partículas al descender. La molienda contiene 620 fragmentos facetados, un lecho con relieve y una transición de rugosidad al humedecerse. No es una simulación hidrodinámica ni térmica.

La escena no lleva rótulos ni cantidades incrustadas. Los cuatro títulos, las instrucciones precisas, la calculadora y los tiempos deben conservarse como texto HTML de la página.

## Activación revisada en el prototipo

`src/pages/BrewGuide.jsx` usa `BrewWalkthrough` para prensa francesa y espresso. Calcula progreso continuo de 0 a 1 a partir del scroll de la sección, midiendo la altura real de cabecera. Aplica `brewFrame(method, progress)` a las partes de la escena SVG. Los cuatro artículos se mantienen en el DOM durante el recorrido; no hay reproducción autónoma ni un botón que active cada paso. El modo reducido o la desactivación manual fijan el progreso a 1.

En escritorio el visual ocupa la columna derecha y permanece sticky; las instrucciones de la izquierda tienen una altura mínima de 72svh. Hasta 700 px, el visual queda arriba, con 42svh y límites de 250–390 px; las instrucciones ocupan al menos 63svh. La relación 4:3 debe mostrarse con `object-fit: contain` para mantener taza y prensa completas.

Los nuevos tramos se distribuyen por cuartos del progreso. La curva anterior de `brewFrame('french', p)` mezcla acciones entre tramos; sus transformaciones SVG no deben aplicarse al nuevo video. Se conserva el cálculo exterior de progreso y se traduce al fotograma:

```js
const p = Math.max(0, Math.min(1, progress));
const frame = 1 + Math.round(p * 575); // archivos 0001–0576
const videoTime = (frame - 1) / 24;   // último instante: 23.958333 s
const activeStep = Math.floor((frame - 1) / 144); // 0–3
```

`src/components/V60Ritual.jsx` y `src/lib/v60-scroll.js` ofrecen ya una interacción MP4 pausada con cola de seeks y movimiento reducido. Sus constantes actuales son de V60 (384 / 24); no deben usarse sin adaptar para esta secuencia (576 / 24). Los adaptadores suministrados aceptan progreso normalizado, permiten retroceder y no crean bucles de reproducción. Al desmontar el método debe llamarse `dispose()`.

## Reproducción y exportación

`scripts/crear-guia.py` se ejecuta una vez sobre el archivo original animado y guarda la copia. No ejecutarlo sobre la copia terminada. Se usó directamente en la sesión de Blender conectada; las verificaciones y los renders posteriores son reproducibles en background:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background media/prensa-francesa/blender/prensa-francesa-guia.blend --python media/prensa-francesa/scripts/verificar-guia.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background media/prensa-francesa/blender/prensa-francesa-guia.blend --python media/prensa-francesa/scripts/renderizar-guia.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background media/prensa-francesa/blender/prensa-francesa-guia.blend --python media/prensa-francesa/scripts/exportar-guia.py
```

El render se reanuda omitiendo WebP existentes. Para un rango específico: añadir `-- 517 553`; añadir `--force` únicamente si se desea reemplazar renders de ese rango. Para varios rangos separados: `-- --ranges 69:89,296:324,517:553 --force`. El exportador codifica los WebP existentes y no vuelve a renderizar el 3D ni guarda escenas temporales en el editable.

Las comprobaciones posteriores se reproducen con `python media/prensa-francesa/scripts/verificar-recursos-guia.py`, `node media/prensa-francesa/scripts/verificar-adaptador.mjs` y Blender background ejecutando `media/prensa-francesa/scripts/verificar-video-guia.py`. La inspección inicial de 28 poses conservó el volumen geométrico esperado con una diferencia máxima del 1.3 %; también comprobó los límites de cámara y la continuidad de las posiciones en las tres transiciones entre pasos.
