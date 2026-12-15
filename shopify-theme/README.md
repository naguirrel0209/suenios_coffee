# Tema Shopify de Sueños Coffee

Versión en Liquid del sitio React/Vite de este repositorio. Conserva diseño, textos ES/EN, catálogo, recorrido del grano a la taza, guía de preparación (V60 con video y scroll, prensa francesa y espresso con sus cuatro pasos) y el contacto por WhatsApp/Instagram. El carrito y el pago pasan a Shopify: Square ya no se usa en el tema.

El sitio React sigue intacto en `src/` para Vercel.

## Fotografías de origen

La sección **Portada** admite un video alojado en Shopify. El archivo original del lote del 9 de diciembre está en `media/portada/videos/video-portada.mp4`; en Archivos de Shopify se llama `video_portada.mp4`. El selector **Video de portada** tiene prioridad sobre la imagen, que se conserva como respaldo para errores y movimiento reducido. El video se reproduce sin sonido y en bucle, con controles nativos; móvil conserva su proporción vertical 9:16. `assets/hero-video.js` controla la preferencia de movimiento y la pausa al ocultar la pestaña. Al instalarlo en otra tienda, subir el video y volver a seleccionarlo.

El lote del 9 de diciembre de 2026 incorpora las cinco imágenes facilitadas por el usuario, almacenadas en Archivos de Shopify. La portada usa `portada.jpg`; la galería del inicio combina `vista_volcan.jpg`, `fruto_acatenango.jpg` y `noche_volcan.jpg`; el editorial y los bloques de historia usan `finca_acatenango.jpg`. Orígenes, Nuestra historia y la colección Acatenango también tienen imágenes seleccionadas en sus plantillas.

Las selecciones `shopify://shop_images/...` se pueden cambiar con los selectores del editor. Al instalar el tema en otra tienda, hay que subir las imágenes y volver a seleccionarlas. `assets/origin-photos.css` contiene los estilos de este lote y `DESIGN.md` registra el sistema visual existente. Las nuevas descripciones y los pies de foto tienen versiones ES/EN. Este lote se guarda en el tema personalizado de Shopify; el prototipo React conserva su estado anterior.

## Estructura

| Carpeta | Contenido |
|---|---|
| `layout/` | `theme.liquid` (cabecera, pie, carrito lateral) y `password.liquid` |
| `templates/` | Portada, catálogo, colección Acatenango, producto, carrito y páginas (`page.origins`, `page.our-story`, `page.brew-guide`, `page.hospitality`, `page.contact`) |
| `sections/` | Una sección por bloque visual del sitio original |
| `snippets/` | Logo, tarjeta de café, formulario de compra, escenas SVG, URLs |
| `assets/` | `suenos.css` (generado desde `src/styles/*.css`), `suenos.js` (sin dependencias) e imágenes de marca |
| `locales/` | `en.default.json` (idioma predeterminado) y `es.json`: todos los textos visibles |
| `config/` | Ajustes del tema: logo, WhatsApp, Instagram, etiqueta de precio por consulta y páginas de destino |

## Subir el tema

Con Shopify CLI, desde la raíz del repositorio:

```sh
shopify theme dev --path shopify-theme --store <tienda>.myshopify.com
shopify theme push --path shopify-theme --unpublished
```

También se puede subir con el MCP de Shopify, que escribe los archivos en un tema de la tienda.

## Configuración de la tienda

### Idiomas

Inglés como idioma predeterminado del tema y de la tienda (Configuración → Idiomas y el dominio con `en` como predeterminado), con el español como alternativo. El botón ES/EN de la cabecera aparece cuando hay más de un idioma publicado. Los textos se editan en Tienda online → Temas → ⋯ → Editar contenido predeterminado, en cada idioma.

### Productos

Handles y datos tomados de `src/data/catalog.js`. Solo el Acatenango lavado de 250 g tiene compra; los demás llevan la etiqueta `precio-por-consulta`, que oculta el formulario de compra y muestra **Precio por consulta** con el botón de consulta.

| Handle | Título | Precio | Etiqueta |
|---|---|---|---|
| `suenos-acatenango-250g` | Acatenango · Lavado | 25.00 USD | — |
| `acatenango-natural-125g` | Acatenango · Natural | — | `precio-por-consulta` |
| `huehuetenango-pacamara-250g` | Huehuetenango · Pacamara | — | `precio-por-consulta` |
| `antigua-bourbon-rosa-1750m-250g` | Antigua · Bourbon Rosa · 1750 m | — | `precio-por-consulta` |
| `antigua-bourbon-rosa-1600m-250g` | Antigua · Bourbon Rosa · 1600 m | — | `precio-por-consulta` |

Las fotos de cada producto están en `public/assets/` (las mismas de `catalog.js`).

### Metacampos de producto (espacio `suenos`)

| Clave | Tipo | Ejemplo |
|---|---|---|
| `line` | Texto de una línea | Signature Collection |
| `region` | Texto de una línea | Acatenango |
| `grams` | Entero | 250 |
| `variety` | Texto de una línea | Bourbon, Catuai, Caturra |
| `altitude` | Entero | 1800 |
| `process` | Texto de una línea | Lavado |
| `roast` | Texto de una línea | Medio |
| `notes` | Texto de una línea | Chocolate, caramelo, nuez y cítricos |

Las versiones en inglés de títulos y metacampos se agregan con la app Translate & Adapt.

### Colecciones y páginas

- Colección `acatenango` con la plantilla `collection.acatenango`. El catálogo general usa `/collections/all`.
- Páginas con su plantilla: `origins` → `page.origins`, `our-story` → `page.our-story`, `brew-guide` → `page.brew-guide`, `hospitality` → `page.hospitality`, `contact` → `page.contact`.
- Si los handles cambian, elegir las páginas en Ajustes del tema → Catálogo.
- Menús opcionales para la cabecera y el pie. Sin menú, el tema muestra los ocho destinos del sitio original.

### Membresías

- Página `memberships` con la plantilla `page.memberships`: portada, las dos tarjetas, comparación, detalle de Ritual Sueños y de Soñador 5 lb, pared de fundadores y políticas. Los textos están en `locales/*` bajo `memberships`.
- Productos `ritual-suenos` ($70, una variante) y `sonador-5-lb` ($115, una variante por café), con la etiqueta `membresia`. Mientras estén en borrador, los botones llevan a Contacto.
- Los planes de cobro se crean en la app Shopify Subscriptions: Ritual con $16 de descuento cada 4 semanas ($54) y Soñador con 10 % de descuento cada 2 o 4 semanas ($103.50). El formulario de compra muestra los planes que tenga el producto y elige el primero en los productos con la etiqueta `membresia`.
- Fundadores: Contenido → Metaobjetos → **Fundador del Ritual** (`suenos_founder`). Cada entrada ocupa uno de los 50 lugares; el nombre solo aparece con **Mostrar nombre** activado. El HOME muestra una vista previa.

### Video V60

Subir `public/assets/v60/v60-suenos.mp4` y `v60-desktop.mp4` a Contenido → Archivos y elegirlos en la sección **Guía de preparación**. Sin video, la guía muestra el póster final y los cuatro pasos en lista, igual que el modo fijo del sitio original. Shopify vuelve a codificar los videos; conviene revisar que el avance con el scroll siga siendo fluido.

## Cambios frente al sitio React

- Carrito y pago de Shopify en lugar del enlace a Square. Se retiró el aviso de volver a elegir la cantidad en Square.
- La pregunta frecuente “¿Cómo compro?” ahora menciona el checkout de la tienda en lugar de Square.
- La preparación elegida viaja al pedido como propiedad de la línea (“Preparación” / “Brew method”).
- Las páginas viven en `/pages/...` en lugar de `/our-story`, `/origins`, etc. Para conservar las rutas antiguas, crear redirecciones en Tienda online → Navegación → Redirecciones de URL.
