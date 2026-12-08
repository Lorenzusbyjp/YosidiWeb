# YOSIDI CAD — Landing Page

Landing oficial de **YOSIDI CAD** (app iOS para levantamientos CAD profesionales en iPad e iPhone). Web estática, multi-idioma, hosteada en GitHub Pages bajo `www.yosidi.com`.

## Stack y filosofía

- **Cero dependencias en producción.** HTML estático + un único `styles.css` + dos JS minimos. Sin frameworks, sin build de JS/CSS.
- **Multi-URL por idioma.** Cada idioma tiene su URL real (`/`, `/es/`, `/fr/`, `/de/`, `/it/`, `/pt/`) → SEO multi-idioma real, sin parpadeo de traducción cliente.
- **Hosting:** GitHub Pages + dominio `www.yosidi.com` (CNAME).
- **Analítica:** Cloudflare Web Analytics (cookieless, sin banner GDPR).

## Estructura del proyecto

```
YosidiWeb/
├── README.md                    ← Este archivo
├── CNAME                        ← Dominio personalizado (www.yosidi.com)
├── .nojekyll                    ← Desactiva Jekyll en GitHub Pages
├── build.py                     ← Build script (genera todas las páginas)
│
├── _src/                        ← Source files (no se sirven en producción)
│   ├── data/                    ← Planta del ejemplo 2 de la app (hero), ver «Hero»
│   ├── templates/               ← Plantillas HTML con [data-i18n] hooks
│   │   ├── index.html
│   │   ├── privacy.html
│   │   ├── terms.html
│   │   └── 404.html
│   └── scripts/                 ← Herramientas de desarrollo
│       ├── plan_svg.py          ← Dibuja el plano del hero en SVG (lo llama build.py)
│       ├── webvideo.swift       ← Recodifica un vídeo para la web (H.264, bitrate fijo)
│       ├── frame.swift          ← Saca un fotograma de un vídeo (portadas)
│       ├── optimize-images.sh
│       └── update-image-dimensions.sh
│
├── locales/                     ← Traducciones (source para el build)
│   ├── en.json                  ← Inglés (idioma por defecto)
│   ├── es.json                  ← Español
│   ├── fr.json, de.json, it.json, pt.json
│
├── css/styles.css               ← Estilos compartidos (todos los idiomas)
├── fonts/                       ← Montserrat de la marca, en woff2 recortado (licencia OFL)
├── media/sorda/                 ← Vídeo del caso real (es y en) y su portada, ver «Caso real»
├── js/
│   ├── i18n.js                  ← Toggle del switcher + persiste idioma elegido
│   └── main.js                  ← Animaciones, carrusel, hamburguesa, etc.
│
├── images/
│   ├── og/og_yosidi.png         ← Master OG (2400×1260)
│   ├── og-image.png             ← Web OG (1200×630, lo que ven LinkedIn/FB)
│   ├── og-image.webp
│   ├── optimized/               ← PNGs+WebPs optimizados para la galería
│   │   ├── IPAD SCREENSHOT.{png,webp}
│   │   └── screenshot1..10.{png,webp}
│   └── ...                      ← Originales App Store
│
├── index.html                   ← English (root + canonical EN)  ┐
├── privacy.html                 ← Privacy Policy (EN)            │
├── terms.html                   ← Terms of Use (EN)              │ Generadas
├── 404.html                     ← Página 404 (universal)         │ por
├── es/{index,privacy,terms}.html  ← Español                      │ build.py
├── fr/{index,privacy,terms}.html  ← Francés                      │
├── de/{index,privacy,terms}.html  ← Alemán                       │
├── it/{index,privacy,terms}.html  ← Italiano                     │
├── pt/{index,privacy,terms}.html  ← Portugués                    │
├── sitemap.xml                  ← 18 URLs con hreflang alternates ┘
├── laser-check/index.html       ← Herramienta de soporte, oculta y escrita a mano (ver abajo)
└── robots.txt
```

> ⚠️ **No edites a mano** los archivos HTML del root ni de `/<lang>/`. Son output del build. Edita `_src/templates/` o `locales/*.json` y corre `python3 build.py`.

## Arquitectura multi-idioma

### URLs

| URL | Idioma |
|---|---|
| `https://www.yosidi.com/` | English (canonical EN) |
| `https://www.yosidi.com/es/` | Español |
| `https://www.yosidi.com/fr/` | Français |
| `https://www.yosidi.com/de/` | Deutsch |
| `https://www.yosidi.com/it/` | Italiano |
| `https://www.yosidi.com/pt/` | Português |

Cada idioma además tiene `<lang>/privacy.html` y `<lang>/terms.html`.

### Detección automática

El `<head>` del `index.html` (root) contiene un script inline que:

1. Lee `localStorage.preferred-lang` si el usuario eligió antes un idioma.
2. Si no hay preferencia, lee `navigator.language` del navegador.
3. Si el idioma detectado es uno de los soportados (`es`, `fr`, `de`, `it`, `pt`) y el usuario está en `/`, redirige a `/<lang>/`.
4. Si el idioma es inglés u otro no soportado, se queda en `/` (English).

El switcher de idiomas en cualquier página es una lista de `<a>` que navegan a la versión equivalente; al hacer click, se persiste el idioma elegido en `localStorage`.

### SEO técnico

- **`hreflang`** real: cada página declara las 6 alternativas + `x-default` apuntando a `/`.
- **`canonical`** auto-generado por idioma.
- **`sitemap.xml`** con 18 URLs, cada una con sus 7 alternates (`xhtml:link`).
- **OG/Twitter cards** localizadas: cada `/<lang>/` tiene su `og:title`, `og:description` y `og:locale` (e.g. `de_DE`) en el idioma correspondiente.
- **JSON-LD** (SoftwareApplication) **siempre en inglés** — Google usa rich snippets de forma global, no por idioma.
- **`og:image`** única (en inglés) para todas las versiones — la imagen es asset visual, no se localiza.

## Trabajar con la web

### 1. Cambiar copy de la home

Edita el JSON del idioma correspondiente en `locales/`. Ejemplo:

```bash
# Cambiar el subtítulo del hero en español
$EDITOR locales/es.json
# → buscar "hero" → "subtitle" → editar
```

Luego regenera:

```bash
python3 build.py
git add -A && git commit -m "Update Spanish hero subtitle" && git push
```

### 2. Cambiar estructura HTML

Edita `_src/templates/<archivo>.html`. Los hooks de traducción son atributos:

- `data-i18n="hero.title"` → reemplaza el contenido por la traducción de esa clave.
- `data-i18n-aria-label="accessibility.carousel_next"` → reemplaza `aria-label` por la traducción.
- Soporta placeholder `{n}` que se sustituye por `data-index + 1` (usado en los dots del carrusel).

Tras editar la plantilla:

```bash
python3 build.py
```

### 3. Añadir un idioma nuevo

1. Crea `locales/<lang>.json` copiando la estructura de `locales/en.json` y traduciendo todos los valores.
2. En `build.py`, añade el código a la lista `LANGUAGES`.
3. Añade el botón al switcher en `_src/templates/index.html`, `privacy.html` y `terms.html`:
   ```html
   <button id="lang-XX" class="lang-btn notranslate">XX</button>
   ```
4. En `build.py`, añade su locale BCP-47 al diccionario `OG_LOCALE`.
5. En el script de redirect inline (en `_src/templates/index.html`), añade el código del idioma a la lista `supported`.
6. `python3 build.py`.

### 4. Cambiar imágenes del carrusel

```bash
# Reemplaza los originales en images/screenshotN.png e IPAD SCREENSHOT.png
# Luego optimiza y actualiza dimensiones en el template:
bash _src/scripts/optimize-images.sh

# Regenera HTMLs
python3 build.py
```

### 5. Cambiar la imagen OG

```bash
# El master 2400×1260 vive en images/og/og_yosidi.png
# Genera versión web 1200×630:
sips -Z 1200 images/og/og_yosidi.png --out images/og-image.png
cwebp -q 85 images/og-image.png -o images/og-image.webp
```

Tras pushear, invalida la caché en:
- Facebook: https://developers.facebook.com/tools/debug/
- LinkedIn: https://www.linkedin.com/post-inspector/

## Build pipeline

```bash
python3 build.py
```

Hace, en orden:

1. Lee `_src/templates/*.html` y `locales/*.json`.
2. Para cada idioma, para cada plantilla:
   - Sustituye `[data-i18n]` y `[data-i18n-aria-label]` por la traducción.
   - Convierte los `<button class="lang-btn">` del switcher en `<a>` con `href` apuntando a la versión equivalente.
   - Ajusta `<html lang>`, `canonical`, `og:url`, `og:locale`, `og:title`, `og:description`, `twitter:*` (los traducibles desde el locale).
   - Añade hreflang completo (6 alternates + x-default).
   - Reescribe paths a absolutos (`./css/` → `/css/`).
   - Limpia atributos `data-i18n*` del output.
3. Escribe la salida en `/` (English) o `/<lang>/` (resto).
4. Genera `sitemap.xml` con todas las URLs y sus alternates.

Dependencias:

```bash
pip3 install beautifulsoup4
```

## Scripts auxiliares

### `_src/scripts/optimize-images.sh`

Toma los PNGs de `images/` y genera versiones optimizadas a `images/optimized/` (max 1200px). Tras eso ejecuta `update-image-dimensions.sh` para sincronizar `width`/`height` en el template del index.

```bash
bash _src/scripts/optimize-images.sh
# o con argumentos custom:
bash _src/scripts/optimize-images.sh images images/optimized 1400
```

Requiere `sips` (incluido en macOS).

### `_src/scripts/update-image-dimensions.sh`

Actualiza atributos `width`/`height` de `<img>` en `_src/templates/index.html` leyendo dimensiones reales con `sips`. Útil tras un resize manual.

## Hosting, dominio, analítica

- **Hosting:** GitHub Pages, branch `main`, root del repo.
- **Dominio personalizado:** `www.yosidi.com` (configurado vía `CNAME`).
- **Analítica:** Cloudflare Web Analytics, snippet incluido en los 4 HTMLs del root y los 15 de los subidiomas. Sin cookies, sin banner GDPR.
- **Política de privacidad** declara explícitamente el uso de Cloudflare Web Analytics en los 6 idiomas.

## Workflow Git habitual

```bash
# 1. Editar fuente
$EDITOR locales/es.json   # o _src/templates/...

# 2. Regenerar
python3 build.py

# 3. Verificar localmente (opcional)
python3 -m http.server 8000
# → abrir http://localhost:8000/ y http://localhost:8000/es/

# 4. Commit y push
git add -A
git commit -m "Tu mensaje"
git push origin main
```

GitHub Pages tarda **30 segundos – 3 minutos** en publicar tras el push. Hard refresh (`Cmd + Shift + R`) en el navegador para ignorar caché.

## Decisiones técnicas (no reintroducir)

Cosas que se decidieron por una razón concreta y no conviene revertir sin contexto:

- **`og:image` única, en inglés, para todas las versiones.** No se localiza por idioma. Una imagen es un asset visual; mantener seis no aporta y multiplica trabajo.
- **JSON-LD (`SoftwareApplication`) siempre en inglés.** Google usa rich snippets de forma global, no por idioma. La `description`, `featureList` y `keywords` del JSON-LD están fijos en inglés en el template aunque la página esté en otro idioma.
- **`js/i18n.js` es deliberadamente mínimo (~40 líneas).** Antes intentaba actualizar `og:title`, `og:description`, `og:locale` dinámicamente al cambiar idioma. Era código muerto (los crawlers no ejecutan JS) y peligroso (algunas apps que leen DOM en vivo veían el OG traducido pero la imagen seguía en inglés → mismatch). No reintroducir lógica dinámica sobre meta tags OG/Twitter.
- **`<title>` de privacy/terms usa keys propias** (`privacy_page.meta_title`, `terms_page.meta_title`), NO `meta.title` (que es la del home). Antes tenían `data-i18n="meta.title"` y i18n.js las sobrescribía con el título de la home. No revertir.
- **CSS y JS llevan una huella de su contenido en el enlace** (`/css/styles.css?v=…`, la pone
  `build.py`, `VERSIONED_ASSETS`). GitHub Pages deja que el navegador guarde cada fichero 10 minutos
  con la misma URL; al publicar el hero nuevo, Chrome mezcló la página nueva con la hoja de estilos
  vieja y los recuadros salían como texto. No quitar la huella ni enlazar esos ficheros a mano.
- **Galería: `loading="lazy"` y el script la pasa a `eager` al acercarse** (`initCarousel`). Las
  diapositivas inactivas son `display:none` y con lazy a secas no se bajaban hasta enseñarse (salía
  un parpadeo azul: por eso se quitó lazy en su día). Así la primera visita no baja las 10 capturas
  (~260 KB) y la galería tampoco parpadea. No quitar ninguna de las dos partes.
- **Menú móvil cerrado: `visibility: hidden`**, no solo fuera de pantalla: si no, el tabulador entraba
  en sus enlaces y desplazaba la página 280 px. Sus enlaces solo animan el color (la regla global
  `a { transition: all }` animaba también la visibilidad y el foco no entraba al abrir). Escape lo
  cierra y devuelve el foco a la hamburguesa. «Saltar al contenido» lleva a `<main id="main">`.
- **Las flechas del teclado solo mueven la galería con el foco o el puntero encima.**
- **`robots.txt` sin la línea `LLMs:`**: no es una directiva estándar y Lighthouse la daba por
  error. `llms.txt` se descubre sin ella; queda como comentario.
- **`update-image-dimensions.sh` usa `grep`, no `rg`.** Antes requería `ripgrep` instalado. Cambiado para no tener dependencia extra. No re-introducir `rg`.
- **`locales/` vive en root, no en `_src/`.** Es source pero se edita con frecuencia (cambiar copy). Se prioriza accesibilidad sobre consistencia estricta.
- **No editar a mano los HTMLs del root ni de `/<lang>/`.** Son output de `build.py`. Tu cambio se perderá la próxima vez que se regenere.
- **`/laser-check/` es una herramienta de soporte oculta: no enlazarla ni meterla en el build.** Se comparte solo por correo con quien prueba un medidor láser: lee por Bluetooth lo que manda el medidor y genera un informe de texto que el usuario nos envía. Es la excepción a la regla anterior: un único HTML escrito a mano, con su CSS y su JS dentro, solo en inglés, que `build.py` no genera ni toca. Lleva `noindex,nofollow`. No añadirla a `sitemap.xml`, a `llms.txt`, a `ai-search-summary.html` ni a `robots.txt` (un `Disallow` anunciaría la ruta e impediría leer el `noindex`). El enlace que se manda lleva codificado (`?m=…`, en base64url; varios separados por comas) cómo empieza el nombre Bluetooth del medidor, para que la ventana de dispositivos del navegador enseñe ese medidor y nada más; sin él, lista todos los aparatos Bluetooth cercanos. **La página no nombra ninguna marca ni modelo de medidor, ni en el texto ni en el código ni en el enlace, y así debe seguir**: los servicios Bluetooth van solo por su identificador. Solo funciona en Chrome o Edge de ordenador (Web Bluetooth); en Safari y en iPad/iPhone muestra un aviso. Nunca escribe en el medidor ni sube nada a un servidor. Los informes recibidos **no se guardan en este repo**: llevan el número de serie del medidor del usuario.

## Hero: «YOSIDI, CAD in situ»

- **El lema no se traduce.** «CAD *in situ*» es latín y va igual en los 6 idiomas, como en el
  logo y en los vídeos. Está en la plantilla con `translate="no"`, no en `locales/`.
- **El H1 lleva el lema y la frase de siempre** (`hero.title`, «Planos CAD desde la primera
  visita»): el lema es la marca y la frase lleva las palabras que se buscan. No quitar la frase.
- **El plano es el ejemplo 2 de la app, en SVG en línea**, no una captura. Lo genera
  `_src/scripts/plan_svg.py` en cada build (marcador `<!--PLAN_SVG-->` de la plantilla) a partir de
  `_src/data/planta-ejemplo2.json` (copia de `media/herramientas/encabezado/planta.json` del repo
  de la app) y de `_src/data/planta-ejemplo2-anotaciones.json` (dónde pone rótulos y cotas el
  encabezado de la App Store: se volcó de `encabezado.swift`). Colores, tipos de línea y cotas son
  los de la app, como en el encabezado. Las superficies llevan el separador decimal del idioma;
  las cotas, punto en todos, como la app. Los nombres de las estancias van en inglés en todos los
  idiomas (decisión del encabezado de la ficha).
- **La animación es CSS** (dentro del propio SVG): primer trazo a ojo, llega la medida del láser
  y el resto de la vivienda aparece desde esa estancia. `js/main.js` (`initPlanBanner`) solo hace
  correr la cifra del banner de Línea, sincronizada con la animación del trazo. Sin JS el banner
  enseña la medida final; con «reducir movimiento» el plano sale terminado y sin banner.
- **Fuentes propias, sin Google Fonts**: `fonts/` lleva Montserrat ExtraBold, SemiBold y Medium
  Italic recortadas a latín (sale de `media/herramientas/fuentes/` del repo de la app). Rehacerlas:
  `pyftsubset <ttf> --unicodes="U+0020-007E,U+00A0-00FF,U+0131,U+0152-0153,U+2013-2014,U+2018-201E,U+2022,U+2026,U+20AC,U+00B2,U+00B7" --layout-features='kern,liga,tnum,lnum' --flavor=woff2`
  (`pip install fonttools brotli`).
- **El selector de idioma es `position: fixed`**: en móvil va a la izquierda de la hamburguesa y
  entre 769 y 1360 px el menú le deja sitio. Antes la tapaba y pisaba el último enlace.

## Caso real: la casa donde se rodó parte de *Sorda*

- Sección `#case`, justo debajo del hero. **De la película solo el nombre y el hecho de que allí
  se rodó parte de ella**: sin fotogramas, cartel, música ni identidad visual (norma del guion,
  `media/guion/GUION-casa-sorda.md` del repo de la app). El texto de la web no nombra el lugar;
  el vídeo sí lo muestra al principio.
- Los datos de la ficha (20 recintos con superficie, 56 cotas, parcela de unos 22 × 25,5 m, muros
  de 7 a 60 cm, tapias unos 3° fuera de escuadra) salen del inventario y del DXF exportado
  (`media/salida/sorda/` y `media/herramientas/casa-sorda/LEEME.md` del repo de la app).
- **Vídeo por idioma**: `/es/` lleva el español y el resto el inglés. La ruta está en el locale
  (`case.video`, `case.poster`) y `build.py` la pone con `data-i18n-src` / `data-i18n-poster`.
- `preload="none"`: hasta que se pulsa solo baja la portada (~30 KB). Con JS se ve un botón grande
  sobre la portada y la barra nativa aparece al reproducir; sin JS, la barra nativa.
- Rehacer los vídeos desde los originales 4K de la app (`media/salida/sorda/casa-mazarron-<es|en>-16x9.mp4`):
  ```bash
  swiftc -O _src/scripts/webvideo.swift -o /tmp/webvideo
  /tmp/webvideo <original> media/sorda/casa-sorda-es.mp4 1280 1200000   # 720p, ~5,4 MB
  swiftc -O _src/scripts/frame.swift -o /tmp/frame
  /tmp/frame <original> 29 /tmp/portada.png 1280 && cwebp -q 82 /tmp/portada.png -o media/sorda/casa-sorda-es.webp
  ```
  Cada vídeo queda para siempre en el historial de git: no recodificar sin motivo.
- Para probar el vídeo en local con Safari hace falta un servidor con `Range` (el
  `python3 -m http.server` no lo tiene y Safari no reproduce). GitHub Pages sí lo tiene.

## Pendientes / mejoras futuras opcionales

- **GitHub Action que ejecute `build.py` en cada push** — ahora hay que recordar correrlo manualmente. Una Action que detecte cambios en `_src/` o `locales/` y regenere automáticamente eliminaría ese paso.
- **`aggregateRating` en JSON-LD** — cuando haya reviews en App Store con número significativo, añadir las estrellas para opt-in a rich snippets de Google.

## Contacto

- Web: https://www.yosidi.com
- Email: support@yosidi.com
- App Store: https://apps.apple.com/app/yosidi-cad/id6743679420
- Enlace de campaña (botones de descarga y «App Store» del pie, en las plantillas): https://apps.apple.com/app/apple-store/id6743679420?pt=127718164&ct=yosidi-web&mt=8 — `ct=yosidi-web` hace que las descargas desde la web salgan como campaña en App Store Connect → Analytics. El JSON-LD, `llms.txt` y `ai-search-summary.html` mantienen la URL canónica sin parámetros.

---
© YOSIDI CAD. Todos los derechos reservados.
