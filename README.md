# Sueños Coffee

Repositorio del prototipo React/Vite, el tema Shopify y las animaciones de preparación creadas en Blender.

| Carpeta | Contenido |
| --- | --- |
| `src/` | Prototipo React: componentes, páginas, estilos, datos, contexto y lógica |
| `public/` | Recursos que publica Vite, conservando sus URLs |
| `shopify-theme/` | Tema Liquid con su estructura de publicación |
| `media/` | Fuentes Blender, videos, imágenes, recursos web, scripts e informes por método |
| `docs/` | Guías técnicas, configuración, referencias del prototipo e informes de organización |
| `tests/` | Pruebas de lógica del prototipo |
| `Documents/` | Documentos y referencias privados locales, excluidos de Git |

## Trabajar con el prototipo

Desde la raíz del repositorio:

```sh
npm ci
npm run dev
```

```sh
npm run check
```

`check` ejecuta las pruebas y la compilación. `npm test` y `npm run build` permiten ejecutarlas por separado. Vite genera `dist/`, excluido de Git; `npm run preview` sirve esa compilación localmente.

## Documentación

- [Estructura y preparación del repositorio](docs/estructura.md).
- [Prototipo React, contenido, interacciones y publicación en Vercel](docs/prototipo.md).
- [Tema Shopify: instalación y configuración](shopify-theme/README.md).
- [Guía de dominio, correo y tienda](docs/setup/guia-josue-shopify-dominio.md).
- [Animaciones: archivos, formatos y rangos de fotogramas](media/README.md).

Las instrucciones del proyecto están en [AGENTS.md](AGENTS.md). Los documentos de marca y las referencias personales permanecen únicamente en `Documents/`.
