# Espresso · Sueños Coffee

Lote aprobado el 8 de diciembre de 2026. Se creó y animó directamente en la sesión de Blender conectada. Máquina, molino, portafiltro, balanza y taza son objetos únicos que permanecen durante todo el recorrido. La escena usa grafito, acero, cerámica cálida, acentos discretos de cobre, luces de área suaves y estudio oscuro. Los originales de V60 y prensa francesa, los textos y el sitio permanecen intactos.

## Archivos

- `blender/espresso-suenos.blend`: editable autónomo, una escena, 576 fotogramas, 24 fps, cuatro tramos marcados. Autoría a 1024 × 1024 y Cycles 96 muestras. Materiales procedurales, curvas y mallas horneadas; no necesita texturas, fuentes o cachés externos ni ejecutar scripts al abrir.
- `videos/espresso-preview.mp4`: secuencia completa de 24 segundos, H.264, 768 × 768, 24 fps, sin audio. GOP de 12 fotogramas y sin B-frames para recorrido reversible.
- `videos/desktop/espresso-desktop.mp4`: derivado H.264 de 1920 × 864, con los mismos 576 fotogramas y tiempos. Conserva los encuadres cuadrados, escalados a 864 × 864 sobre un fondo espresso y con margen derecho para las instrucciones HTML. Los bordes laterales se suavizan; no es un nuevo render de cámara panorámica.
- `web/frames/espresso-0001.webp` … `espresso-0576.webp`: secuencia alternativa WebP, 768 × 768, calidad 90, Cycles 48 muestras y denoising.
- `web/images/espresso-inicio.webp`, `web/images/espresso-poster.webp`: primer fotograma y taza terminada para modo sin movimiento. `web/images/espresso-paso-01.webp` … `04.webp`: cuatro estados fijos por paso.
- `web/images/desktop/espresso-desktop-inicio.webp`, `web/images/desktop/espresso-desktop-poster.webp`: imágenes anchas inicial/final.
- `web/espresso-manifest.json`: receta, límites de pasos, tiempos y archivos. `web/espresso-sequence.js`: adaptadores opcionales de MP4 y secuencia de imágenes, sin dependencias.
- `revisar-espresso.html`: revisión local con los dos formatos, saltos a cada paso y deslizador reversible. Abrir directamente en el navegador; no usa servicios externos.
- `images/espresso-cuatro-pasos.png`: contacto de dosis, compactación, extracción y taza final, en orden de lectura.
- `images/espresso-lecho-antes-despues.png`: mismo portafiltro y cámara en 144 y 278; a la izquierda el lecho suelto y a la derecha la superficie compactada, más baja y plana.
- `reports/estados-espresso.json`: masa, tara, controles y niveles por fotograma. `reports/verificacion-escena.json`: asiento, contacto del tamper, planitud, cámara, balance y trayectoria. Los informes de medios, video y adaptadores verifican las exportaciones. `reports/integridad-espresso.json` conserva tamaños y SHA-256.

## Tramos

| Paso | Fotogramas inclusivos | Tiempo del video | Acción |
| --- | --- | --- | --- |
| 01 · Dosifica | **1–144** | **0:00–0:06** | Portafiltro limpio bajo el molino, caída de molienda fina, acumulación de 18 g y traslado al tapete. Acercamiento para ver la textura. |
| 02 · Distribuye y compacta | **145–288** | **0:06–0:12** | Distribuidor gira y nivela; se retira. Tamper baja verticalmente, comprime, mantiene presión y se retira. La superficie queda plana por debajo del borde. |
| 03 · Extrae | **289–432** | **0:12–0:18** | Insertar, elevar y girar el portafiltro; colocar taza, tarar a cero, pausa, primeras gotas, chorro fino y crema. El peso llega a 36.0 al detenerse. |
| 04 · Prueba y ajusta | **433–576** | **0:18–0:24** | Retirar taza de la balanza, acercar y elevar para sugerir degustación, devolverla al tapete; acercamiento al selector con un pequeño giro y regreso a la taza final. |

Hitos: dosificación 18–108; traslado 122–144; distribución 164–188; contacto y presión del tamper 226–244; retirada completa 278; inserción 292–316; giro de bloqueo 316–324; taza a la balanza 318–328; peso de taza visible 325–329; tara 330; inicio de extracción 333; pausa sin gotas 333–347; primeras gotas 348–359; primeras llegadas 351; chorro continuo 361–430; objetivo y parada en 430; elevación de degustación 475–511; ajuste del molino 541–559.

## Receta y continuidad

**18 g de café con molienda fina → 36 g de espresso, proporción inicial 1:2, 25–30 segundos orientativos reales.** La extracción se representa comprimida, desde el inicio de la bomba en 333 hasta la parada en 430, con una pausa de 15 fotogramas antes de las primeras gotas. Los tiempos y cantidades orientativos permanecen como texto de la página; no hay títulos ni instrucciones incrustados en el render.

La balanza muestra **68.0 g ilustrativos de la taza** antes de tarar, y desde 330 mide solamente la bebida. La lectura tiene precisión de 0.1 g, se sincroniza con la masa recibida y no anticipa 36.0. Se apaga al retirar la taza. Los 68 g no forman parte de la receta. El líquido se calibra contra el interior cónico de la taza, con una referencia aproximada de 1 g/ml. La crema es una capa adicional de unos 0.85 mm; no representa leche ni espuma de leche.

El portafiltro se eleva en vertical hasta la cota del grupo y gira 0.62 rad para quedar fijo. El tamper contacta con el lecho y acompaña su descenso sin inclinarse. Los posos pasan de un lecho suelto con relieve a una superficie uniforme y compactada. La molienda incluye 1500 fragmentos finos y relieve procedural.

La extracción usa gotas iniciales y un chorro de geometría horneada, con cabeza y cola en vuelo. El líquido y la crema permanecen unidos a la misma taza durante su traslado y elevación; la taza se mantiene vertical. Es una representación visual controlada, no una simulación hidrodinámica de la presión ni de la extracción química.

El giro del selector en el cuarto paso es **ilustrativo**, pequeño y sin rótulos que impongan siempre más fino o más grueso. El sentido depende del resultado en taza y de la calibración del molino, como explica el texto HTML. La cámara se acerca al selector para que el gesto sea visible.

## Comportamiento del prototipo revisado

Espresso sigue usando `BrewWalkthrough` y la escena SVG de `src/pages/BrewGuide.jsx`. Los cuatro títulos y párrafos provienen de `src/lib/brew-model.js` y permanecen en el DOM. El scroll se normaliza de 0 a 1 según la sección y la altura real de la cabecera. `brewFrame('espresso', progress)` mueve las partes del SVG, permite retroceder y se detiene al dejar de desplazar. No activa cuatro clips independientes ni reproduce automáticamente. El modo reducido o la desactivación manual fijan el resultado final.

En escritorio hay instrucciones a la izquierda y visual sticky a la derecha; hasta 700 px, el visual queda encima, con altura de 42svh y límites de 250–390 px. Los artículos tienen al menos 72svh en escritorio y 63svh en móvil. Se conserva el espacio del visual y `object-fit: contain` para el recurso cuadrado.

La animación de V60 que ya está integrada usa MP4 H.264 cuadrado en móvil/tablet y panorámico de 1920 × 864 por encima de 1000 px, con cola de seeks, sin reproducción autónoma y póster sin movimiento. Se preparan los mismos formatos para espresso. Sus constantes actuales son de V60 (384 fotogramas); para este recurso corresponden **576 / 24**. No se conectó ningún archivo a `src/` o `public/`.

```js
const p = Math.max(0, Math.min(1, progress));
const frame = 1 + Math.round(p * 575);
const time = (frame - 1) / 24;
const step = Math.floor((frame - 1) / 144); // 0–3
// Modo reducido o desactivación: espresso-poster.webp y los cuatro textos completos.
```

Los adaptadores aceptan este progreso, avanzan y retroceden, y liberan sus listeners al llamar `dispose()`. Las transformaciones del SVG anterior no se aplican sobre los videos nuevos. La integración en la página requiere su propio lote aprobado.

## Reproducir

`scripts/crear-espresso.py` se ejecuta en la sesión de autoría sin destruir las escenas previamente abiertas. Escribe únicamente la nueva escena como biblioteca. `scripts/finalizar-espresso.py`, ejecutado **solo en background**, la convierte en un editable de apertura directa. No se debe reconstruir una segunda escena encima de una que ya se llama `ESPRESSO · Sueños Coffee`.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background media/espresso/blender/espresso-suenos.blend --python-exit-code 1 --python media/espresso/scripts/verificar-espresso.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background media/espresso/blender/espresso-suenos.blend --python-exit-code 1 --python media/espresso/scripts/renderizar-espresso.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background media/espresso/blender/espresso-suenos.blend --python-exit-code 1 --python media/espresso/scripts/exportar-espresso.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background media/espresso/blender/espresso-suenos.blend --python-exit-code 1 --python media/espresso/scripts/crear-panoramica.py
```

El render omite WebP existentes y permite rangos como `-- --ranges 70:108,363:430 --force`. El exportador y el derivado panorámico usan los renders existentes; no guardan sus escenas temporales en el editable. Los controles posteriores se ejecutan con Python estándar, Node y Blender background, sin dependencias descargadas.

La verificación del editable guardado pasó sin errores: la diferencia máxima entre masa/volumen esperados y malla en las poses muestreadas fue del 0.72 %. Se verifican también el asiento fijo, la planitud, el contacto del tamper, las transiciones, el encuadre del sujeto y la llegada del chorro a la taza.

Para repetir los controles de entrega: `python media/espresso/scripts/verificar-recursos.py`, `node media/espresso/scripts/verificar-adaptador.mjs` y Blender background ejecutando `media/espresso/scripts/verificar-video.py`. Este último decodifica ambos MP4 y compara sus fotogramas con los WebP de origen.
