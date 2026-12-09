# Estructura del proyecto

Las rutas de esta guía parten de la raíz del repositorio.

## Código y publicación

```text
src/
  main.jsx       Entrada y aplicación del prototipo
  components/    Catálogo y recorridos visuales
  pages/         Guía de preparación
  context/       Idiomas
  data/          Catálogo y configuración comercial
  lib/           Cálculos y lógica de movimiento
  styles/        Hojas de estilo
tests/           Pruebas de lógica
public/assets/   Recursos con las URLs usadas por el prototipo
shopify-theme/   Tema Shopify con sus carpetas nativas
docs/
  prototipo.md   Documentación del frontend y Vercel
  setup/         Guía de dominio, correo y tienda
  references/    Índice histórico de imágenes de referencia
  reports/       Verificación de la reorganización
media/
  v60/
  prensa-francesa/
  espresso/
```

Cada método usa `blender/`, `videos/`, `images/`, `web/`, `scripts/` y `reports/`. La versión inicial de prensa francesa está en `media/prensa-francesa/legacy/`. Los [README de los métodos](../media/README.md) documentan sus exportaciones y pasos.

Los archivos de `public/` se copian a `dist/` durante la compilación. Los recursos del tema se mantienen en `shopify-theme/assets/`, con su estructura de publicación. Las escenas y exportaciones de autoría se conservan en `media/`.

## Comprobaciones

```sh
npm ci
npm run check
git diff --check
```

Comprobación de los medios existentes, sin volver a renderizar:

```sh
python media/v60/scripts/verificar-recursos.py
python media/prensa-francesa/scripts/verificar-recursos-guia.py
python media/espresso/scripts/verificar-recursos.py
node media/prensa-francesa/scripts/verificar-adaptador.mjs
node media/espresso/scripts/verificar-adaptador.mjs
```

Los comandos de Blender background están en la documentación de cada método. Los visores `revisar-*.html` permiten recorrer los videos y fotogramas locales. El [informe de reorganización](reports/reorganizacion-medios.json) registra la conservación de los medios y las comprobaciones de los editables.

## Archivos locales excluidos

Se conservan todas las exclusiones existentes de `.gitignore`. `node_modules/` y `dist/` se generan localmente. Los manuales de marca, las fotos originales y las referencias personales permanecen fuera de Git en `Documents/`.

Las referencias antes sueltas en la raíz están ahora en `Documents/referencias/`: el manual personal de Shopify, la carpeta de referencia de Stitch y su ZIP. El archivo de memoria de marca y el manual aprobado mantienen sus rutas en `Documents/`.

Los archivos de código, las guías públicas ya versionadas, los editables y las exportaciones de `media/` forman parte del repositorio. Para preparar una futura subida, revisar `git status` y el historial local. La organización no ejecuta ningún push ni publicación.
