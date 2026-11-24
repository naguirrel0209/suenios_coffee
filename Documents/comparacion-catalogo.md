# Comparación de fotos B1–B7

Revisión del 23 de noviembre de 2026. Se compararon visualmente las siete fotos nuevas con las dos imágenes de WhatsApp del 12 de octubre que ya estaban en `Documents` y se usaban como `canister-125.jpg` y `canister-250.jpg`. Se revisaron origen, variedad, altitud, proceso, tueste, notas y peso, además del diseño del empaque.

Ninguno de los nueve archivos JPEG tiene el mismo SHA-256. Son archivos diferentes, aunque varios muestran la misma ficha de café. Una diferencia de encuadre o de diseño por sí sola no crea un producto adicional.

| Foto | Información visible | Comparación y decisión |
| --- | --- | --- |
| B1 | Huehuetenango, Pacamara, 1850 m, lavado, tueste medio, 250 g. Durazno, mandarina y piña; perfil cítrico. | Nueva ficha. B5 muestra los mismos datos; ambas fotos van en una sola galería. |
| B2 | Antigua, Bourbon Rosa, 1750 m, lavado, tueste medio, 250 g. Chocolate y caramelo cremoso. | Nueva ficha. B6 muestra los mismos datos; ambas fotos van en una sola galería. |
| B3 | Acatenango, Bourbon/Catuai/Caturra, 1800 m, lavado, tueste medio, 250 g. Chocolate, caramelo, nuez y cítricos. | Misma ficha que la foto anterior de WhatsApp terminada en `(1)`. Se actualiza la foto principal del producto existente y se conserva la anterior como alternativa. |
| B4 | Acatenango, Bourbon/Catuai/Caturra, 1800 m, natural, tueste medio, 125 g. Sin notas de cata indicadas. | Misma ficha que la foto anterior de WhatsApp sin `(1)`. Se incorpora al catálogo la presentación de 125 g que aún no se mostraba. Galería con ambas fotos. |
| B5 | Misma información de B1, con variaciones de composición. | Foto alternativa de Huehuetenango; no se crea otra tarjeta. |
| B6 | Misma información de B2, con variaciones de composición. | Foto alternativa de Antigua 1750 m; no se crea otra tarjeta. |
| B7 | Antigua, Bourbon Rosa, 1600 m, lavado, tueste medio, 250 g. Flores, frutos rojos, miel y cacao. | No coincide con la ficha de B2/B6: cambian altitud y notas. Se conserva como ficha independiente identificada por 1600 m. |

## Resultado para entrega

El catálogo muestra **cinco fichas**, con las siete fotos nuevas agrupadas en sus galerías. La portada y la página Café permiten descubrirlas; la colección Acatenango muestra sus dos presentaciones. Cada ficha incluye la información del empaque y una ruta propia. Español e inglés.

Se mantiene el precio ya configurado de **$25 USD únicamente para el Acatenango lavado de 250 g**, con su carrito y enlace de Square. Las otras cuatro fichas muestran **Precio por consulta** y preparan una consulta con el café seleccionado. No se dedujeron precios del peso ni se utilizó el enlace de pago existente para otros cafés.

Las dos versiones de Antigua tienen diferencias explícitas en el empaque. Hace falta que el proveedor confirme si son lotes distintos o una revisión de etiqueta. Por eso se conservan sus datos por separado, sin inventar nombres de finca, lotes, existencias ni precios. La ficha pública indica que se debe confirmar lote y disponibilidad.

Los originales B1–B7 se conservan en `Documents`; las copias públicas tienen nombres descriptivos. No se borró ninguna foto y no se generaron ni retocaron imágenes.

## Verificación

- 14 pruebas automatizadas correctas, incluida la agrupación de fotos, la existencia de imágenes públicas y la conservación del precio confirmado.
- Compilación de producción correcta y revisión de espacios en Git.
- Revisión en navegador de las cinco fichas, galería alternativa de Huehuetenango, catálogo en portada y las dos presentaciones en la colección Acatenango.
- Catálogo revisado a 320, 390, 924 y 1280 px; ficha revisada en móvil y escritorio, sin desbordamiento horizontal en las páginas comprobadas.
- Cambio ES/EN, consulta con café preseleccionado y preparación local de un mensaje para Antigua 1600 m. Carrito de dos frascos de Acatenango por $50 y redirección de una URL de producto anterior.
- Sin errores de consola observados. No se abrieron pagos ni se enviaron mensajes.
