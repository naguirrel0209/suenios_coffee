# Prototipo React de Sueños Coffee

Frontend estático en React 19 y Vite 6, preparado para Vercel. Español e inglés, catálogo de cinco fichas de café (125 y 250 g), Acatenango lavado de 250 g a $25 USD, servicios de hospitality y guía de preparación con calculadora y animaciones. Los pagos se abren en Square; las consultas se preparan localmente para WhatsApp o Instagram. Este prototipo no tiene backend, inventario ni envío de correos. La versión para Shopify se conserva por separado en `shopify-theme/`.

Las rutas y los comandos de esta guía parten de la raíz del repositorio.

## Ejecutar

```sh
npm ci
npm run dev
```

Abrir la URL local que imprime Vite. `npm run build` genera la versión de producción. Para servirla en un hosting estático, configurar la redirección de rutas a `index.html`.

## Publicar en Vercel

Importar el repositorio de GitHub en Vercel y seleccionar la carpeta que contiene `package.json` como directorio raíz.

- Framework Preset: `Vite`.
- Install Command: `npm ci`.
- Build Command: `npm run build`.
- Output Directory: `dist`.
- Variables de entorno: ninguna.

El archivo `vercel.json` configura la reescritura a `index.html` para que las rutas como `/shop` y `/contact` funcionen al abrirlas directamente o recargar la página.

## Contenido comercial e idiomas

El producto con compra habilitada, **Acatenango lavado de 250 g a $25 USD**, conserva el precio confirmado por el usuario. `src/data/commerce.js` centraliza producto, cuatro servicios de consultoría, enlaces a Square/Instagram y destinatario de WhatsApp, tomados del [sitio del cliente](https://suenos-coffee-ritual.socialstone12.chatgpt.site/). Consultoría: Coffee Audit ($450/ubicación), Coffee Transformation (desde $1,800), Signature Experience (desde $3,500) y Performance Partner (desde $650/mes). Catas y regalos se ofrecen por consulta.

El catálogo real sustituye las seis ofertas de muestra anteriores. Sus URLs de producto redirigen al producto vigente; las demás rutas se conservan. `suenos-cart-v2` evita reutilizar precios de los antiguos carritos de demostración. El carrito se guarda localmente, con cantidades entre 0 y 99. Square es un enlace externo: **no recibe automáticamente la cantidad del carrito**. La interfaz pide seleccionarla otra vez y confirmar el total. Envío, impuestos y disponibilidad deben confirmarse antes de pagar. No hay confirmación automática de pedidos ni sincronización de existencias.

`src/context/i18n.jsx` conserva ES/EN en el navegador, actualiza `html[lang]` y permite cambiar de idioma sin abandonar la ruta. Todos los textos de interfaz, páginas, ayudas y animaciones tienen ambas versiones. El formulario de contacto genera un mensaje editable; solamente el usuario decide abrir WhatsApp o copiarlo para Instagram. No se envían datos al preparar el mensaje.

El logo y el frasco transparente se descargaron del sitio del cliente y se optimizaron a WebP (unos 117 KB combinados). La fotografía regional de Acatenango es local y se acredita a CAFCom en Orígenes. Las fuentes de Google siguen siendo externas. La preparación V60 utiliza los renders propios de Blender descritos abajo; no se añaden dependencias.

## Catálogo y fotos B1–B7

`src/data/catalog.js` centraliza cinco fichas con datos transcritos de los empaques: Acatenango lavado 250 g, Acatenango natural 125 g, Huehuetenango Pacamara 250 g y dos fichas de Antigua Bourbon Rosa 250 g, identificadas por altitud de 1750 y 1600 m. B1/B5 y B2/B6 se agrupan como fotos alternativas; B3 y B4 corresponden a las presentaciones de las imágenes anteriores. B7 tiene altitud y notas distintas de B2/B6: se conserva su ficha y queda pendiente confirmar con el proveedor si es otro lote o una revisión de etiqueta.

`src/components/Catalog.jsx` presenta las tarjetas y galerías en portada, Café y la colección Acatenango. Cada ficha tiene URL propia, especificaciones, navegación por fotos y textos ES/EN. Las siete fotos se copian sin retoques a `public/assets` con nombres descriptivos; los originales se conservan en `Documents`. La imagen principal del Acatenango de 250 g se actualiza con B3.

Solo el Acatenango lavado de 250 g tiene compra habilitada. Las demás fichas muestran **Precio por consulta** y llevan al formulario con el café y su presentación seleccionados; no comparten el pago de Square ni heredan un precio. Las fotos no confirman existencias. Las pruebas de catálogo verifican agrupaciones, formatos, imágenes locales y conservación del único precio confirmado.

## Secuencia de scroll: del grano a la taza

La portada conserva su estructura editorial y añade un recorrido entre la presentación y el mundo Sueños. `src/components/CoffeeJourney.jsx` mantiene una escena SVG fija durante tres capítulos: origen, preparación y taza. Los enlaces llevan a las páginas existentes. El video de referencia no se distribuye ni se reproduce en la web.

`src/lib/coffee-motion.js` contiene la secuencia reversible de posición, escala, rotación y opacidad. No se agregaron dependencias: se usa un listener pasivo de scroll y un único `requestAnimationFrame` por actualización, sin bucle continuo ni renderizados de React al desplazarse. `IntersectionObserver` suspende la actualización fuera de pantalla; todos los observers, listeners y frames pendientes se limpian al desmontar. Las APIs del navegador se usan dentro de `useEffect`.

`src/styles/coffee-journey.css` adapta la composición a escritorio, tablet y móvil. Móvil reduce las partículas y el área fija. `prefers-reduced-motion: reduce` muestra una taza estática y todo el texto, sin recorrido extendido. **Desactivar animación / Disable motion** activa la misma presentación estática manualmente; el enlace al mundo Sueños permite saltar el recorrido. Los textos y enlaces permanecen en el documento y accesibles por teclado durante toda la secuencia.

## Brew Guide: una animación para cada método

`src/pages/BrewGuide.jsx` conserva cuatro pasos por método. V60 integra la animación de Blender mediante `src/components/V60Ritual.jsx`: una escena de ancho completo con el video grande y centrado y una nota discreta en el margen derecho para el paso activo. En móvil el video queda encima de la instrucción. Prensa francesa y espresso conservan sus escenas SVG y sus recorridos originales. El cambio de método desmonta el recorrido anterior y limpia sus listeners, observers y frames.

El MP4 de V60 (1.51 MB, 768 × 768, 24 fps, 16 segundos) se copia sin recodificación desde `media/v60/videos/v60-preview.mp4` a `public/assets/v60/v60-suenos.mp4`. Lo acompañan la imagen inicial y el póster final. `src/lib/v60-scroll.js` transforma el progreso reversible del scroll en los fotogramas 0–383; cada tramo de 96 fotogramas corresponde a una instrucción. El video permanece pausado y una cola de seeks conserva el último destino, sin reproducción automática ni bucle continuo. La escena sticky acompaña cuatro recorridos de 80svh; `src/styles/v60-ritual.css` define la jerarquía visual y los tamaños responsive. No se usa WebGL.

En escritorio (más de 1000 px), `v60-desktop.mp4` (2.41 MB, 1920 × 864) extiende el estudio a todo el escenario y mantiene los mismos 384 fotogramas. Los textos suben continuamente con el scroll y se atenúan en los extremos: el anterior sale mientras el siguiente entra desde abajo. `media/v60/scripts/crear-panoramica.py` genera este derivado sin modificar el editable. Móvil y tablet conservan el MP4 cuadrado y su presentación anterior.

Los cuatro textos completos, en español e inglés, siguen procediendo de `src/lib/brew-model.js` y están disponibles para lectores de pantalla. Movimiento reducido, desactivación manual o error del video muestran el póster final y todos los pasos en una lista normal, sin scroll extendido. El control permite activar movimiento por elección explícita y reintentar si falla la carga.

`src/lib/brew-model.js` contiene las recetas y las secuencias. La calculadora acepta dosis de 1 a 100 g, incluidas décimas, y valida entradas vacías o incorrectas. V60/prensa usan una proporción inicial 1:16 y muestran gramos de agua; espresso usa 1:2 y muestra **rendimiento de bebida en taza**, no agua del depósito. Las recetas son puntos de partida, ajustables al lote, gusto y equipo. Las pestañas funcionan con clic, flechas, Inicio y Fin; los resultados se anuncian mediante una región accesible. Movimiento reducido y el control manual muestran una escena final estática y todos los pasos sin un recorrido extendido.

## Verificación

Verificaciones locales:

```sh
npm test
npm run build
git diff --check
```

Las pruebas cubren cálculos, entradas incorrectas, cantidades y restauración del carrito, destinatario/mensaje de WhatsApp, extremos y continuidad de escenas y orden de preparación. Para revisión visual: recorrer los cuatro métodos visuales (portada y tres preparaciones) en ambos sentidos; cambiar idioma y método; verificar cantidades, carrito y consultas sin enviar mensajes ni pagar; revisar anchos de 320, 390, 768 y 1280 px y el modo estático. Comprobar también la preferencia de movimiento reducido del sistema.

Integración inicial V60 revisada a 1440 × 900, 1280 × 720, 768 × 1024, 390 × 844 y 320 × 568: video dominante, avance y retroceso, español/inglés, modo fijo manual y conservación de prensa/espresso. Se comprobó un fallo real de carga retirando temporalmente la copia pública del MP4: aparecieron póster y cuatro instrucciones, y el botón de reintento recuperó el video al restaurarlo. La copia móvil conserva el SHA-256 del original. La preferencia del sistema está conectada mediante `matchMedia`; su rama fija se verificó manualmente, sin emulación del sistema.

Ajuste panorámico revisado a 1920 × 1080 y 1440 × 900: fondo completo, textos que suben al avanzar y bajan al retroceder, y atenuación simultánea del paso saliente y entrante. Móvil a 390 × 844 conserva el MP4 de 768 × 768, una instrucción debajo y ningún desbordamiento horizontal. El modo fijo mantiene las cuatro instrucciones visibles. Compilación y 17 pruebas correctas.

Revisión realizada: las nueve rutas en inglés a 320 px y en español a 390 px, guía a 768 y 1280 px, escenas de los tres métodos, modos estáticos manuales, cambio de idioma, navegación de pestañas con flechas, menú móvil, carrito (2/$50, 3/$75 y persistencia al recargar), consulta por servicio y redirección de producto antiguo. Sin desbordamiento horizontal ni errores de consola durante estas revisiones. Se verificaron los enlaces preparados sin abrir pagos ni enviar mensajes. La preferencia del sistema está implementada mediante `matchMedia` y CSS; su emulación no estaba disponible en el navegador de revisión.

Portada, prensa francesa y espresso conservan la ilustración vectorial con gradientes. El V60 utiliza materiales y líquidos renderizados en Blender, sobre fondo oscuro y con acentos de cobre. `vercel.json` y la configuración de despliegue permanecen sin cambios; el build sigue generando `dist/` y no necesita un servidor persistente.
