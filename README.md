# Sueños Coffee — prototipo

Frontend de demostración en React y Vite. No hay pagos, envíos de formularios ni integración con Shopify.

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
- Variables de entorno: ninguna para este prototipo.

El archivo `vercel.json` configura la reescritura a `index.html` para que las rutas como `/shop` y `/contact` funcionen al abrirlas directamente o recargar la página.

Productos, precios, procesos y notas son ilustrativos y están centralizados al comienzo de `src/main.jsx`. Las recetas y preguntas frecuentes son de muestra. Las imágenes de los empaques son locales; algunas imágenes de origen y las fuentes proceden de URLs externas. No se encontró un archivo maestro independiente del logotipo: se usa texto provisional.
