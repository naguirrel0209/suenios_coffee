# Recursos de animación

El video suministrado para la portada de Shopify se conserva en [portada/](portada/README.md), con el original en `media/portada/videos/video-portada.mp4`.

Cada método reúne sus fuentes, exportaciones y controles de calidad. Las rutas de esta tabla parten de la raíz del repositorio.

| Método | Editable | Vista previa | Documentación y rangos |
| --- | --- | --- | --- |
| V60 | `media/v60/blender/v60-suenos.blend` | `media/v60/videos/v60-preview.mp4` | [V60](v60/README.md), pasos 1–96, 97–192, 193–288 y 289–384 |
| Prensa francesa | `media/prensa-francesa/blender/prensa-francesa-guia.blend` | `media/prensa-francesa/videos/prensa-francesa-guia-preview.mp4` | [Prensa francesa](prensa-francesa/README.md), pasos 1–144, 145–288, 289–432 y 433–576 |
| Espresso | `media/espresso/blender/espresso-suenos.blend` | `media/espresso/videos/espresso-preview.mp4` | [Espresso](espresso/README.md), pasos 1–144, 145–288, 289–432 y 433–576 |

Todos usan 24 fps. Las panorámicas de V60 y espresso están en `videos/desktop/` de cada método y conservan sus tiempos.

| Subcarpeta | Contenido |
| --- | --- |
| `blender/` | Escenas editables; los respaldos históricos están en `blender/backups/` cuando existen |
| `videos/` | Exportaciones MP4 completas y panorámicas |
| `images/` | Contactos, comparaciones y capturas de revisión |
| `web/` | Manifests y adaptadores; `frames/` contiene los fotogramas y `images/` las imágenes fijas para web |
| `scripts/` | Herramientas de autoría, render, exportación y verificación |
| `reports/` | Estados, integridad y resultados de verificación; `logs/` conserva registros históricos |

Los visores `revisar-*.html` de cada método permiten revisar sus archivos locales. Los scripts calculan sus rutas desde su ubicación, sin depender de la ruta personal de esta computadora. Los comandos de cada README se ejecutan desde la raíz del repositorio.

La versión inicial de prensa francesa se conserva en [legacy/](prensa-francesa/legacy/README.md). Los logs históricos conservan las rutas que tenían cuando se generaron.

`public/assets/` contiene las copias que sirve el prototipo React. `shopify-theme/assets/` conserva los recursos del tema y sus rutas de publicación. La reorganización de fuentes no sustituye esas copias ni cambia la interacción de la página.
