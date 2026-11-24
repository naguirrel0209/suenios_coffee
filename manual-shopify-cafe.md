# Manual: tu café en Shopify

Guía para crear tu cuenta de Shopify, entender los planes, manejar varias tiendas, conectar el diseño con GitHub, saber cuándo poner la dirección del café y lanzar la tienda por etapas.

> **Nota:** Precios y pasos basados en información disponible hasta mediados de 2026. Shopify cambia su interfaz y sus precios con frecuencia, así que confirma los detalles en [shopify.com/pricing](https://www.shopify.com/pricing) y en [help.shopify.com](https://help.shopify.com).

---

## 1. Cuenta y tiendas: cómo funciona

Hay dos conceptos distintos:

- **Cuenta de Shopify:** es tu inicio de sesión (correo y contraseña). Crearla es **gratis**.
- **Tienda:** cada tienda es independiente y tiene **su propio plan y su propia facturación**.

Con una sola cuenta puedes crear y administrar varias tiendas. Lo que se paga es cada tienda, no la cuenta.

---

## 2. Crear tu cuenta y tu primera tienda

1. Entra a [shopify.com](https://www.shopify.com) y haz clic en el botón para empezar la prueba gratuita.
2. Regístrate con el correo que quieras usar para **todas** tus tiendas futuras.
3. Responde las preguntas iniciales (tipo de negocio, dónde vendes, país: **Estados Unidos**).
4. Elige el nombre de la tienda. Puedes cambiar el nombre visible después, pero la dirección interna `nombre.myshopify.com` queda fija, así que elígela con cuidado.
5. Ya estás dentro del admin. Durante la prueba puedes diseñar, subir productos y configurar todo sin pagar.

**Prueba gratuita:** suele durar unos días, y a veces Shopify ofrece promociones (por ejemplo, pagar muy poco los primeros meses). Para vender de verdad tienes que elegir un plan.

---

## 3. Planes y costos

Precios aproximados en dólares, pago mensual (pagando anual suelen ser más baratos):

| Plan | Precio aprox. | Para quién |
|---|---|---|
| **Starter** | ~5 USD/mes | Vender por redes sociales o enlaces. No incluye tienda online completa. |
| **Basic** | ~39 USD/mes | El más común para empezar con una tienda completa. **Recomendado para el café.** |
| **Grow** | Más caro | Negocios con más volumen y más usuarios. |
| **Advanced** | Más caro | Negocios grandes, reportes avanzados. |
| **Plus** | Precio empresarial | Empresas con varias marcas o países. |

**Otros costos posibles:**

- **Dominio propio** (por ejemplo, `tucafe.com`): unos 10–20 USD al año.
- **Apps de pago:** opcionales, según lo que necesites.
- **Comisiones por transacción:** dependen del plan y del método de pago.

---

## 4. Tener varias tiendas con la misma cuenta

Si más adelante abres otra sucursal, otra marca o un negocio distinto:

1. Entra al admin con tu correo de siempre.
2. Haz clic en el nombre de tu tienda (arriba a la derecha) para abrir el selector de tiendas.
3. Elige la opción de crear o agregar una tienda nueva. También puedes registrarte en shopify.com con **el mismo correo**.
4. La nueva tienda aparece en el selector junto a las demás y puedes cambiar entre ellas con un clic.

**Importante:**

- Cada tienda paga **su propio plan**. Por ejemplo, 3 tiendas en Basic son 3 mensualidades.
- Cada tienda nueva suele empezar con su propia prueba gratuita.

**Alternativas según el caso:**

- **Shopify Partners:** cuenta gratuita para agencias o desarrolladores que manejan tiendas de clientes. Permite crear tiendas de desarrollo y entrar como colaborador sin pedir contraseñas.
- **Shopify Plus (organización):** centraliza usuarios, permisos y reportes de varias tiendas. Pensado para empresas grandes.
- **Shopify Markets:** si solo quieres vender en varios países, monedas o idiomas, no necesitas otra tienda; se hace desde la misma.

---

## 5. Pagos

En Estados Unidos está disponible **Shopify Payments**, la pasarela de pago propia de Shopify. No necesitas contratar una pasarela externa.

- Se activa en *Configuración → Pagos*.
- Acepta tarjetas, Apple Pay y Google Pay.
- Pedirá datos del negocio y una cuenta bancaria para los depósitos.
- Recomendación: actívala cuando ya tengas lista la sección de pedidos para recoger.

---

## 6. Conectar el diseño con GitHub

Shopify se conecta con GitHub a nivel del **tema** (el diseño de la tienda), no de la tienda completa.

### Pasos

1. **Crea el repositorio.** Lo más fácil es partir de **Dawn**, el tema gratuito oficial de Shopify, publicado en GitHub. Haz un fork o una copia a tu cuenta.
2. **Verifica la estructura.** El repo debe tener las carpetas de un tema: `layout`, `templates`, `sections`, `snippets`, `assets`, `config` y `locales`.
3. **Conecta en Shopify.** En el admin ve a *Tienda online → Temas → Agregar tema → Conectar desde GitHub*. Autoriza la app de GitHub y elige el repo y la rama.
4. **Sincronización.** Funciona en las dos direcciones: lo que subes a GitHub se refleja en la tienda, y los cambios hechos en el editor de Shopify se guardan como commits en el repo.

### Flujo de trabajo recomendado

- Rama **`dev`** → conectada a un tema **sin publicar**, para experimentar.
- Rama **`main`** → conectada al tema **en vivo**.
- Cuando algo esté listo en `dev`, haces merge a `main`.

---

## 7. Cuándo y dónde poner la dirección del café

La dirección física del café se pide en varios momentos. No hace falta tenerla el primer día, pero sí antes de cobrar y de ofrecer recogida.

| Momento | Dónde en Shopify | Para qué sirve | ¿Obligatorio? |
|---|---|---|---|
| **Al crear la tienda** | Preguntas iniciales (país y, a veces, dirección) | Define país, moneda e impuestos | El país sí; la dirección se puede completar después |
| **Datos del negocio** | *Configuración → Detalles de la tienda* | Dirección legal que aparece en facturas y correos a clientes | Sí, antes de vender |
| **Ubicación del local** | *Configuración → Ubicaciones* | Dirección física desde donde sale el inventario y donde se recogen los pedidos | Sí, para la recogida local |
| **Recogida en tienda** | *Configuración → Envío y entrega → Recogida local* | Activa "recoger en el café" en el checkout, con instrucciones y horario | Solo en la etapa 2 |
| **Pagos** | *Configuración → Pagos → Shopify Payments* | Verificación del negocio (dirección, datos fiscales, cuenta bancaria) | Sí, para cobrar en línea |
| **En la página web** | Editor de temas → sección "Visítanos" y pie de página | Que los clientes sepan cómo llegar, con mapa y horario | Recomendado desde la etapa 1 |

**Consejo:** usa exactamente la misma dirección en todos los lugares (mismo formato, misma suite o número de local) para evitar problemas en la verificación de pagos y en Google Maps.

---

## 8. Plan de diseño del café

### Estilo

- **Minimalista y moderno:** fondo claro, tipografía grande y limpia.
- **Un solo color de acento:** verde oscuro, sobrio y fácil de combinar con tus fotos.
- Se adapta a **modo oscuro** y a **celular**.

### Secciones de la página principal

1. **Encabezado:** logo, menú de navegación y botón "Pedir para recoger".
2. **Portada:** nombre del café en grande, frase corta, botones "Ver el menú" y "Cómo llegar", y el horario del día.
3. **Menú:** café y comida, con precios.
4. **Pedidos para recoger:** cómo funciona en tres pasos (elegir, pagar, recoger).
5. **Tienda:** café en grano y merch (tazas, camisetas).
6. **Nuestra historia:** cómo nació el café y quién está detrás.
7. **Galería de fotos.**
8. **Visítanos:** dirección, horario y mapa.
9. **Pie de página:** redes sociales y contacto.

### Idioma

Si tus clientes hablan inglés, puede convenir tener la tienda en inglés o bilingüe. Shopify permite agregar idiomas a la misma tienda desde *Configuración → Idiomas*.

---

## 9. Lanzamiento por etapas

| Etapa | Qué incluye | Requisitos |
|---|---|---|
| **1. Presencia** | Menú, historia, galería, ubicación y horario | Plan Basic, dominio, dirección en la sección "Visítanos" |
| **2. Pedidos para recoger** | Ordenar y pagar en línea, recoger en la barra | Shopify Payments activo, dirección en *Ubicaciones*, recogida local configurada |
| **3. Tienda** | Café en grano y merch con envío | Productos, fotos, tarifas de envío |

---

## 10. Lista de pendientes

- [ ] Elegir el correo para la cuenta de Shopify
- [ ] Crear la cuenta y la primera tienda (prueba gratuita)
- [ ] Definir nombre del café y dirección `.myshopify.com`
- [ ] Reunir logo, colores y fotos (local, barra, productos, equipo)
- [ ] Escribir la historia del café (2 o 3 frases)
- [ ] Preparar menú con precios
- [ ] Cargar la dirección en *Detalles de la tienda* y en *Ubicaciones*
- [ ] Poner dirección, horario y mapa en la sección "Visítanos"
- [ ] Crear el repositorio en GitHub a partir de Dawn
- [ ] Conectar el repo al tema (ramas `dev` y `main`)
- [ ] Adaptar el diseño minimalista a secciones del tema
- [ ] Elegir plan (Basic recomendado) y comprar dominio
- [ ] Activar Shopify Payments (etapa 2)
- [ ] Configurar recogida local (etapa 2)
- [ ] Subir productos de café en grano y merch (etapa 3)
