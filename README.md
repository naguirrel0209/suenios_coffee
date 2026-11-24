# Sueños Coffee

Frontend estático en React 19 y Vite 6, preparado para Vercel. Español e inglés, café en grano de 250 g a $25 USD, servicios de hospitality y guía de preparación con calculadora y animaciones. Los pagos se abren en Square; las consultas se preparan localmente para WhatsApp o Instagram. No hay backend, inventario, envío de correos ni integración con Shopify.

## Ejecutar

```sh
npm install
npm run dev
```

Abrir la URL local que imprime Vite. `npm run build` genera la versión de producción. Para servirla en un hosting estático, configurar la redirección de rutas a `index.html`.

## Publicar en Vercel

Importar el repositorio de GitHub en Vercel y seleccionar la carpeta que contiene `package.json` como directorio raíz.

- Framework Preset: `Vite`.
- Install Command: `npm install`.
- Build Command: `npm run build`.
- Output Directory: `dist`.
- Variables de entorno: ninguna.

El archivo `vercel.json` configura la reescritura a `index.html` para que las rutas como `/shop` y `/contact` funcionen al abrirlas directamente o recargar la página.

## Contenido comercial e idiomas

El producto vigente de **250 g a $25 USD** fue confirmado por el usuario. `src/commerce.js` centraliza producto, cuatro servicios de consultoría, enlaces a Square/Instagram y destinatario de WhatsApp, tomados del [sitio del cliente](https://suenos-coffee-ritual.socialstone12.chatgpt.site/). Consultoría: Coffee Audit ($450/ubicación), Coffee Transformation (desde $1,800), Signature Experience (desde $3,500) y Performance Partner (desde $650/mes). Catas y regalos se ofrecen por consulta.

Las seis ofertas de muestra anteriores dejan de mostrarse. Sus URLs de producto redirigen al producto vigente; las demás rutas se conservan. `suenos-cart-v2` evita reutilizar precios de los antiguos carritos de demostración. El carrito se guarda localmente, con cantidades entre 0 y 99. Square es un enlace externo: **no recibe automáticamente la cantidad del carrito**. La interfaz pide seleccionarla otra vez y confirmar el total. Envío, impuestos y disponibilidad deben confirmarse antes de pagar. No hay confirmación automática de pedidos ni sincronización de existencias.

`src/i18n.jsx` conserva ES/EN en el navegador, actualiza `html[lang]` y permite cambiar de idioma sin abandonar la ruta. Todos los textos de interfaz, páginas, ayudas y animaciones tienen ambas versiones. El formulario de contacto genera un mensaje editable; solamente el usuario decide abrir WhatsApp o copiarlo para Instagram. No se envían datos al preparar el mensaje.

El logo y el frasco transparente se descargaron del sitio del cliente y se optimizaron a WebP (unos 117 KB combinados). La fotografía regional de Acatenango es local y se acredita a CAFCom en Orígenes. Las fuentes de Google siguen siendo externas. No hay imágenes generadas nuevas ni dependencias adicionales.

## Secuencia de scroll: del grano a la taza

La portada conserva su estructura editorial y añade un recorrido entre la presentación y el mundo Sueños. `src/CoffeeJourney.jsx` mantiene una escena SVG fija durante tres capítulos: origen, preparación y taza. Los enlaces llevan a las páginas existentes. El video de referencia no se distribuye ni se reproduce en la web.

`src/coffee-motion.js` contiene la secuencia reversible de posición, escala, rotación y opacidad. No se agregaron dependencias: se usa un listener pasivo de scroll y un único `requestAnimationFrame` por actualización, sin bucle continuo ni renderizados de React al desplazarse. `IntersectionObserver` suspende la actualización fuera de pantalla; todos los observers, listeners y frames pendientes se limpian al desmontar. Las APIs del navegador se usan dentro de `useEffect`.

`src/coffee-journey.css` adapta la composición a escritorio, tablet y móvil. Móvil reduce las partículas y el área fija. `prefers-reduced-motion: reduce` muestra una taza estática y todo el texto, sin recorrido extendido. **Desactivar animación / Disable motion** activa la misma presentación estática manualmente; el enlace al mundo Sueños permite saltar el recorrido. Los textos y enlaces permanecen en el documento y accesibles por teclado durante toda la secuencia.

## Brew Guide: una animación para cada método

`src/BrewGuide.jsx` incluye tres escenas SVG distintas con cuatro pasos cada una. V60: filtro, floración, vertido y goteo; prensa francesa: café, llenado/infusión, descenso del émbolo y taza; espresso: dosificación, compactación, colocación del portafiltro y extracción. Cada recorrido sigue el scroll, se puede recorrer en ambos sentidos y mantiene visible la escena junto a las instrucciones. En móvil se coloca la escena encima del texto. El cambio de método desmonta el recorrido anterior y limpia sus listeners, observers y frames. No se usa WebGL ni video.

`src/brew-model.js` contiene las recetas y las secuencias. La calculadora acepta dosis de 1 a 100 g, incluidas décimas, y valida entradas vacías o incorrectas. V60/prensa usan una proporción inicial 1:16 y muestran gramos de agua; espresso usa 1:2 y muestra **rendimiento de bebida en taza**, no agua del depósito. Las recetas son puntos de partida, ajustables al lote, gusto y equipo. Las pestañas funcionan con clic, flechas, Inicio y Fin; los resultados se anuncian mediante una región accesible. Movimiento reducido y el control manual muestran una escena final estática y todos los pasos sin un recorrido extendido.

## Verificación

Verificaciones locales:

```sh
node --test tests/*.test.js
npm run build
git diff --check
```

Las pruebas cubren cálculos, entradas incorrectas, cantidades y restauración del carrito, destinatario/mensaje de WhatsApp, extremos y continuidad de escenas y orden de preparación. Para revisión visual: recorrer los cuatro métodos visuales (portada y tres preparaciones) en ambos sentidos; cambiar idioma y método; verificar cantidades, carrito y consultas sin enviar mensajes ni pagar; revisar anchos de 320, 390, 768 y 1280 px y el modo estático. Comprobar también la preferencia de movimiento reducido del sistema.

Revisión realizada: las nueve rutas en inglés a 320 px y en español a 390 px, guía a 768 y 1280 px, escenas de los tres métodos, modos estáticos manuales, cambio de idioma, navegación de pestañas con flechas, menú móvil, carrito (2/$50, 3/$75 y persistencia al recargar), consulta por servicio y redirección de producto antiguo. Sin desbordamiento horizontal ni errores de consola durante estas revisiones. Se verificaron los enlaces preparados sin abrir pagos ni enviar mensajes. La preferencia del sistema está implementada mediante `matchMedia` y CSS; su emulación no estaba disponible en el navegador de revisión.

La dirección visual es una ilustración vectorial con volumen sugerido por gradientes, en negro volcánico, marfil y cobre. No reproduce líquidos ni texturas 3D fotorrealistas. Para elevar ese detalle se podrían sustituir las piezas por renders transparentes del grano en dos mitades, el filtro y la taza real de la marca, conservando la secuencia. `vercel.json` y la configuración de despliegue permanecen sin cambios; el build sigue generando `dist/` y no necesita un servidor persistente.
