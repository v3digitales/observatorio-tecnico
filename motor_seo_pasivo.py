"""
motor_seo_pasivo.py - Red Editorial de Comparativas y Calculadoras Técnicas (Observatorio Técnico).

Dominio oficial: https://observatoriotecnico.online
Monetización: Google AdSense (ca-pub-5933333162299846) + Amazon Associates España (tag=v3digitales-21).
Diseño: Editorial Púrpura-Fucsia (#FAFAFA, #FFFFFF, #A21CAF, #FDF4FF) sin precios estáticos inventados.
"""

import os
import re
import json
import html
import time
import threading
import unicodedata
from urllib.parse import quote_plus

from catalogo_editorial import GUIAS_CURADAS, SUBPAGINAS_TEMATICAS

JARVIS_DIR = os.path.dirname(os.path.abspath(__file__))
SITIOS_DIR = JARVIS_DIR
CONFIG_PASIVO_PATH = os.path.join(JARVIS_DIR, "config_pasivo.json")
COLA_DINAMICA_PATH = os.path.join(SITIOS_DIR, "cola_nichos_dinamica.json")

BASE_URL = "https://observatoriotecnico.online"
CONTACT_EMAIL = "v3digitales.oficial@gmail.com"
ADSENSE_CLIENT_DEFAULT = "ca-pub-5933333162299846"
GSC_VERIFICATION = "Z4A5AzCZHeOoo9s0MCCaB2wW8SJwiM8VN06BLZKnc_c"
FECHA_ACTUALIZACION = "06 dic 2026"

_SCHEDULER_INICIADO = False
PILOTO_SEO_ACTIVO = True

COLA_NICHOS_EVERGREEN = [
    ("baterias 9v 6f22 multimetro vc830l", "Electrónica"),
    ("kit destornilladores precision moviles portatiles", "Electrónica"),
    ("estano nucleo resina flux soldadura electronica", "Electrónica"),
    ("malla desoldadora cobre reparacion placas", "Electrónica"),
    ("interfaz audio usb behringer umc204hd home studio", "Home Studio"),
    ("microfono condensador xlr behringer c1 podcast", "Home Studio"),
    ("monitores estudio 4 pulgadas produccion musical", "Home Studio"),
    ("brazo articulado microfono filtro antipop estudio", "Home Studio"),
    ("cinturon lastre calistenia dominadas fondos", "Gimnasio y Fitness"),
    ("munequeras powerlifting entrenamiento fuerza", "Gimnasio y Fitness"),
    ("straps levantamiento pesas gimnasio agarre", "Gimnasio y Fitness"),
    ("pistola masaje mini fascia recuperacion muscular", "Gimnasio y Fitness"),
    ("bascula precision cocina macros fitia", "Gimnasio y Fitness"),
]

CATEGORIAS_INFO = [
    ("Electrónica", "electronica", "Multímetros, soldadura, precisión y alimentación de taller.", "electronica.svg"),
    ("Home Studio", "home-studio", "Interfaces USB, micrófonos XLR y monitores de campo cercano.", "home-studio.svg"),
    ("Gimnasio y Fitness", "gimnasio", "Fuerza, calistenia, recuperación muscular y control nutricional.", "gimnasio.svg"),
    ("Hogar y Energía", "hogar-energia", "Eficiencia eléctrica, purificación de aire, café y tarifas.", "hogar-energia.svg"),
    ("Tecnología y Productividad", "tecnologia-productividad", "Monitores, ergonomía, iluminación LED y herramientas de estudio.", "tecnologia-productividad.svg"),
    ("Calculadoras Técnicas", "calculadoras", "Utilidades interactivas para AWG, 1RM, baterías y SNR.", "calculadoras.svg"),
]

_ICONS_SVG = {
    "electronica": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>',
    "home-studio": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="23"/></svg>',
    "gimnasio": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M6.5 6.5h11M6.5 17.5h11M4 10v4M20 10v4M2 12h20"/></svg>',
    "hogar-energia": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>',
    "tecnologia-productividad": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>',
    "calculadoras": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="2" width="16" height="20" rx="2"/><line x1="8" y1="6" x2="16" y2="6"/><line x1="8" y1="11" x2="8.01" y2="11"/><line x1="12" y1="11" x2="12.01" y2="11"/><line x1="16" y1="11" x2="16.01" y2="11"/><line x1="8" y1="16" x2="16" y2="16"/></svg>',
}


def _slugify(texto):
    t = unicodedata.normalize("NFKD", (texto or "guia").strip()).encode("ascii", "ignore").decode("ascii")
    s = re.sub(r"[^a-zA-Z0-9]+", "-", t.lower()).strip("-")
    return s[:42] or "guia"


def _normalizar_categoria(cat):
    c = (cat or "").strip().lower()
    if "electr" in c:
        return "Electrónica"
    if "studio" in c or "audio" in c:
        return "Home Studio"
    if "gimnasio" in c or "fitness" in c:
        return "Gimnasio y Fitness"
    if "hogar" in c or "energ" in c:
        return "Hogar y Energía"
    if "calcul" in c:
        return "Calculadoras Técnicas"
    return "Tecnología y Productividad"


def _cover_de_categoria(cat):
    norm = _normalizar_categoria(cat)
    for nombre, _, _, cov in CATEGORIAS_INFO:
        if nombre == norm:
            return cov
    return "tecnologia-productividad.svg"


def _cargar_config_monetizacion():
    env_path = os.path.join(JARVIS_DIR, ".env")
    if os.path.exists(env_path):
        try:
            with open(env_path, "r", encoding="utf-8", errors="ignore") as fe:
                for ln in fe:
                    ln = ln.strip()
                    if ln and not ln.startswith("#") and "=" in ln:
                        k, v = ln.split("=", 1)
                        if k.strip() in ("AMAZON_TAG", "ADSENSE_CLIENT") and v.strip():
                            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
        except Exception:
            pass
    cfg = {
        "AMAZON_TAG": os.environ.get("AMAZON_TAG", "").strip() or "v3digitales-21",
        "ADSENSE_CLIENT": os.environ.get("ADSENSE_CLIENT", "").strip() or ADSENSE_CLIENT_DEFAULT,
    }
    if cfg["ADSENSE_CLIENT"] == "ca-pub-0000000000000000":
        cfg["ADSENSE_CLIENT"] = ADSENSE_CLIENT_DEFAULT
    if os.path.exists(CONFIG_PASIVO_PATH):
        try:
            with open(CONFIG_PASIVO_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            if data.get("AMAZON_TAG"):
                cfg["AMAZON_TAG"] = data["AMAZON_TAG"].strip()
            if data.get("ADSENSE_CLIENT") and data["ADSENSE_CLIENT"].strip() != "ca-pub-0000000000000000":
                cfg["ADSENSE_CLIENT"] = data["ADSENSE_CLIENT"].strip()
        except Exception:
            pass
    return cfg


def set_piloto_seo(activo: bool):
    global PILOTO_SEO_ACTIVO
    PILOTO_SEO_ACTIVO = bool(activo)
    return PILOTO_SEO_ACTIVO


def _inferir_categoria(nicho):
    n = (nicho or "").lower()
    if any(k in n for k in ("multimetro", "destornillador", "estano", "flux", "malla", "bateria", "soldadura", "electronica")):
        return "Electrónica"
    if any(k in n for k in ("behringer", "xlr", "interfaz", "microfono", "monitor", "antipop", "studio", "audio")):
        return "Home Studio"
    if any(k in n for k in ("cafetera", "energia", "purificador", "tarifa", "hogar")):
        return "Hogar y Energía"
    if any(k in n for k in ("ergonom", "silla", "ultrawide", "tablet", "iluminacion", "ia")):
        return "Tecnología y Productividad"
    return "Gimnasio y Fitness"


def _expandir_cola_con_groq(existentes, client_groq=None):
    if not client_groq:
        return []
    try:
        prompt = (
            "Genera 12 nichos específicos con alta intención de compra en España para Electrónica, Home Studio, Gimnasio y Fitness, Hogar y Energía o Tecnología y Productividad.\n"
            f"Evita duplicar: {', '.join(sorted(existentes)[:25])}.\n"
            "Devuelve SOLO JSON array de objetos con claves: nicho (en español correcto con tildes) y categoria."
        )
        resp = client_groq.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
            max_tokens=900,
        )
        raw = (resp.choices[0].message.content or "").strip()
        m = re.search(r"\[[\s\S]*\]", raw)
        if m:
            items = json.loads(m.group(0))
            nuevos = [
                (str(it["nicho"]).strip(), _normalizar_categoria(it.get("categoria") or _inferir_categoria(it["nicho"])))
                for it in items if isinstance(it, dict) and it.get("nicho")
            ]
            if nuevos:
                with open(COLA_DINAMICA_PATH, "w", encoding="utf-8") as f:
                    json.dump(nuevos, f, ensure_ascii=False, indent=2)
                return nuevos
    except Exception:
        pass
    return []


def obtener_nichos_pendientes(cantidad=2, client_groq=None):
    existentes = {
        d for d in os.listdir(SITIOS_DIR)
        if not d.startswith(".") and d not in ("calculadoras", "assets", "__pycache__") and os.path.isdir(os.path.join(SITIOS_DIR, d))
    }

    candidatos = list(COLA_NICHOS_EVERGREEN)
    if os.path.exists(COLA_DINAMICA_PATH):
        try:
            with open(COLA_DINAMICA_PATH, "r", encoding="utf-8") as f:
                candidatos.extend(tuple(x) for x in json.load(f))
        except Exception:
            pass

    elegidos = []
    for nicho, cat in candidatos:
        slug = _slugify(nicho)
        if slug not in existentes and slug not in {_slugify(e[0]) for e in elegidos}:
            elegidos.append((nicho, _normalizar_categoria(cat)))
        if len(elegidos) >= cantidad:
            return elegidos

    if len(elegidos) < cantidad:
        for nicho, cat in _expandir_cola_con_groq(existentes, client_groq=client_groq):
            slug = _slugify(nicho)
            if slug not in existentes and slug not in {_slugify(e[0]) for e in elegidos}:
                elegidos.append((nicho, _normalizar_categoria(cat)))
            if len(elegidos) >= cantidad:
                break

    return elegidos


def siguiente_nicho_pendiente(client_groq=None):
    pend = obtener_nichos_pendientes(cantidad=1, client_groq=client_groq)
    return pend[0][0] if pend else None


def _generar_datos_nicho_groq(nicho, categoria, client_groq=None):
    """Genera comparativa técnica SIN inventar precios numéricos estáticos."""
    cat_norm = _normalizar_categoria(categoria)
    fallback = {
        "titulo": f"Guía técnica y comparativa de {nicho} en España",
        "resumen": f"Análisis técnico orientado a compra real sobre {nicho}, comparando materiales, compatibilidad y durabilidad sin precios estáticos.",
        "categoria": cat_norm,
        "cover": _cover_de_categoria(cat_norm),
        "lectura_min": "6 min",
        "intro": [
            f"Seleccionar adecuadamente dentro de {nicho} exige revisar especificaciones reales más allá de los reclamos comerciales. En esta guía analizamos qué parámetros determinan la vida útil y la estabilidad diaria.",
            "Todos los modelos recomendados evitan cifras monetarias fijas para que consultes la disponibilidad y el precio actualizado directamente en tienda.",
        ],
        "criterios": [
            ("Materiales y tolerancias de fabricación", "Prioriza chasis o componentes reforzados capaces de soportar uso frecuente."),
            ("Compatibilidad y repuestos en España", "Asegura medidas estándar europeas y disponibilidad sencilla de consumibles."),
            ("Garantía legal y servicio posventa", "En España la garantía legal de conformidad cubre un mínimo de 3 años en productos nuevos."),
        ],
        "faqs": [
            (f"¿Qué criterio técnico pesa más en {nicho}?", "La combinación de durabilidad de materiales, compatibilidad estándar y facilidad de mantenimiento."),
            ("¿Por qué enlazamos a Amazon.es sin mostrar un precio fijo?", "Los precios cambian diariamente; así evitas consultar importes desactualizados."),
            ("¿Cuándo compensa elegir la gama alta?", "Cuando el uso es intensivo o profesional diario; para uso moderado, la opción Calidad-Precio ofrece mejor retorno."),
            ("¿Qué garantía mínima tienen estos productos en España?", "Todos los artículos nuevos vendidos en España disponen de 3 años de garantía legal."),
        ],
        "productos": [
            {
                "nombre": f"Selección Estándar: {nicho.title()}",
                "veredicto": "Mejor Calidad-Precio",
                "puntuacion": 9.3,
                "gama": "Gama Media",
                "busqueda_amazon": f"{nicho} calidad precio",
                "resumen": "Equilibrio sólido para uso frecuente con buena disponibilidad de repuestos en España.",
                "pros": ["Excelente relación durabilidad-rendimiento", "Compatible con estándar habitual en España"],
                "contras": ["Presentación sencilla sin estuche rígido"],
                "specs": {"Compatibilidad": "Estándar EU", "Uso": "Intensivo / Diario", "Garantía": "3 años en España"},
            },
            {
                "nombre": f"Referencia Popular: {nicho.title()} Pro",
                "veredicto": "Top Ventas",
                "puntuacion": 9.0,
                "gama": "Más Vendido",
                "busqueda_amazon": f"{nicho} profesional",
                "resumen": "Opción contrastada por usuarios y técnicos por su fiabilidad en sesiones continuas.",
                "pros": ["Miles de valoraciones verificadas", "Respuesta consistente bajo carga"],
                "contras": ["Stock variable en campañas puntuales"],
                "specs": {"Compatibilidad": "Universal", "Uso": "Taller / Estudio", "Garantía": "3 años"},
            },
            {
                "nombre": f"Edición Avanzada: {nicho.title()} Studio",
                "veredicto": "Mejor Gama Alta",
                "puntuacion": 9.6,
                "gama": "Gama Alta",
                "busqueda_amazon": f"{nicho} alta gama",
                "resumen": "Construcción reforzada y tolerancias ajustadas para uso exigente.",
                "pros": ["Materiales de primera línea", "Tolerancia térmica y mecánica superior"],
                "contras": ["Inversión superior para uso ocasional"],
                "specs": {"Compatibilidad": "Profesional", "Uso": "Exigente", "Garantía": "Fabricante"},
            },
        ],
    }
    if not client_groq:
        return fallback
    try:
        prompt = (
            f"Redacta una comparativa técnica en español de España correcto (con todas sus tildes) sobre '{nicho}' (categoría: {cat_norm}).\n"
            "REGLAS ESTRICTAS: CERO emojis. PROHIBIDO incluir precios en euros o cifras monetarias estáticas. "
            "Devuelve SOLO JSON válido con claves: titulo, resumen, categoria, productos (3 o 4 dicts).\n"
            "Cada producto: nombre, veredicto ('Mejor Calidad-Precio'|'Top Ventas'|'Mejor Gama Alta'), "
            "puntuacion (float 8.2-9.8), gama ('Gama Media'|'Más Vendido'|'Gama Alta'), busqueda_amazon, resumen, "
            "pros (2 strings), contras (2 strings), specs (dict de 3 pares)."
        )
        resp = client_groq.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.35,
            max_tokens=1800,
        )
        raw = (resp.choices[0].message.content or "").strip()
        m = re.search(r"\{[\s\S]*\}", raw)
        if m:
            data = json.loads(m.group(0))
            if data.get("titulo") and isinstance(data.get("productos"), list) and len(data["productos"]) >= 3:
                data["categoria"] = cat_norm
                data.setdefault("cover", _cover_de_categoria(cat_norm))
                data.setdefault("lectura_min", "6 min")
                data.setdefault("intro", fallback["intro"])
                data.setdefault("criterios", fallback["criterios"])
                data.setdefault("faqs", fallback["faqs"])
                return data
    except Exception:
        pass
    return fallback


def _url_amazon(query, amazon_tag):
    return f"https://www.amazon.es/s?k={quote_plus(query or '')}&tag={quote_plus(amazon_tag)}"


def _render_head(titulo, descripcion, canonical_url, prefix, adsense_client):
    esc = html.escape
    return f"""<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(titulo)}</title>
  <meta name="description" content="{esc(descripcion)}" />
  <link rel="canonical" href="{esc(canonical_url)}" />
  <meta property="og:type" content="website" />
  <meta property="og:locale" content="es_ES" />
  <meta property="og:site_name" content="Observatorio Técnico" />
  <meta property="og:title" content="{esc(titulo)}" />
  <meta property="og:description" content="{esc(descripcion)}" />
  <meta property="og:url" content="{esc(canonical_url)}" />
  <meta name="google-adsense-account" content="{esc(adsense_client)}" />
  <meta name="google-site-verification" content="{GSC_VERIFICATION}" />
  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={esc(adsense_client)}" crossorigin="anonymous"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="{prefix}/assets/editorial.css" />
</head>"""


def _render_navbar(prefix):
    esc = html.escape
    cat_links_desktop = ""
    cat_links_mobile = ""
    for nombre, slug, desc, _ in CATEGORIAS_INFO:
        href = f"{prefix}/index.html?cat={esc(slug)}#catalogo" if slug != "calculadoras" else f"{prefix}/index.html#calculadoras"
        icon = _ICONS_SVG.get(slug, "")
        cat_links_desktop += f"""
          <a href="{href}" class="dropdown-link">
            <span class="dropdown-icon">{icon}</span>
            <span>
              <span class="dropdown-title">{esc(nombre)}</span>
              <span class="dropdown-desc">{esc(desc)}</span>
            </span>
          </a>"""
        cat_links_mobile += f'<a href="{href}">{esc(nombre)}</a>'

    return f"""  <header class="site-header">
    <div class="header-inner">
      <a href="{prefix}/index.html" class="brand">
        <span class="brand-mark" aria-hidden="true">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
            <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>
            <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>
          </svg>
        </span>
        <span>Observatorio Técnico</span>
      </a>

      <nav class="nav-desktop" aria-label="Navegación principal">
        <div class="nav-item">
          <button type="button" class="nav-trigger" data-dropdown-btn="dd-categorias" aria-expanded="false">
            Categorías
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><polyline points="6 9 12 15 18 9"/></svg>
          </button>
          <div id="dd-categorias" class="dropdown-panel dropdown-panel-wide" data-dropdown-panel>
            <div class="dropdown-grid">{cat_links_desktop}</div>
          </div>
        </div>

        <div class="nav-item">
          <button type="button" class="nav-trigger" data-dropdown-btn="dd-observatorio" aria-expanded="false">
            Observatorio
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><polyline points="6 9 12 15 18 9"/></svg>
          </button>
          <div id="dd-observatorio" class="dropdown-panel" data-dropdown-panel>
            <a href="{prefix}/sobre-nosotros.html" class="dropdown-link">
              <span class="dropdown-icon"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg></span>
              <span><span class="dropdown-title">Sobre Nosotros</span><span class="dropdown-desc">Equipo editorial y propósito de la publicación.</span></span>
            </a>
            <a href="{prefix}/sobre-nosotros.html#metodologia" class="dropdown-link">
              <span class="dropdown-icon"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="9 11 12 14 22 4"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/></svg></span>
              <span><span class="dropdown-title">Metodología</span><span class="dropdown-desc">Cómo evaluamos especificaciones y durabilidad real.</span></span>
            </a>
            <a href="{prefix}/contacto.html" class="dropdown-link">
              <span class="dropdown-icon"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg></span>
              <span><span class="dropdown-title">Contacto</span><span class="dropdown-desc">Redacción, correcciones técnicas y consultas.</span></span>
            </a>
          </div>
        </div>

        <a href="{prefix}/index.html#calculadoras" class="nav-link">Calculadoras</a>

        <div class="nav-search">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
          <input type="search" placeholder="Buscar guías..." aria-label="Buscar guías" data-guide-search data-home-url="{prefix}/index.html" />
        </div>
      </nav>

      <button type="button" id="mobile-menu-btn" class="mobile-toggle" aria-label="Abrir menú" aria-expanded="false">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
      </button>
    </div>

    <div id="mobile-drawer" class="mobile-drawer">
      <div class="nav-search" style="margin-bottom:10px;">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
        <input type="search" placeholder="Buscar guías..." aria-label="Buscar guías móvil" data-guide-search data-home-url="{prefix}/index.html" />
      </div>
      <div class="mobile-section-title">Categorías</div>
      <div class="mobile-links">{cat_links_mobile}</div>
      <div class="mobile-section-title">Observatorio</div>
      <div class="mobile-links">
        <a href="{prefix}/sobre-nosotros.html">Sobre Nosotros</a>
        <a href="{prefix}/sobre-nosotros.html#metodologia">Metodología</a>
        <a href="{prefix}/contacto.html">Contacto</a>
      </div>
    </div>
  </header>"""


def _render_faq_doble_columna(faqs, subtitulo="Respuestas claras a las dudas más frecuentes sobre criterios técnicos, compra y garantía."):
    esc = html.escape
    items_html = ""
    for i, (q, a) in enumerate(faqs):
        open_cls = " open" if i == 0 else ""
        exp = "true" if i == 0 else "false"
        items_html += f"""
        <div class="faq-item{open_cls}">
          <button type="button" class="faq-btn" aria-expanded="{exp}">
            <span>{esc(q)}</span>
            <span class="faq-icon" aria-hidden="true">+</span>
          </button>
          <div class="faq-panel">
            <div class="faq-panel-inner">
              <p class="faq-answer">{esc(a)}</p>
            </div>
          </div>
        </div>"""
    return f"""    <section class="faq-section" id="faq">
      <div class="faq-header">
        <span class="badge">Preguntas Frecuentes</span>
        <h2>Dudas habituales y criterios técnicos</h2>
        <p>{esc(subtitulo)}</p>
      </div>
      <div class="faq-grid">{items_html}</div>
    </section>"""


def _render_footer(prefix, amazon_tag):
    esc = html.escape
    cat_li = "".join(
        f'<li><a href="{prefix}/index.html?cat={esc(slug)}#catalogo">{esc(nombre)}</a></li>'
        for nombre, slug, _, _ in CATEGORIAS_INFO if slug != "calculadoras"
    )
    return f"""  <footer class="site-footer">
    <div class="footer-inner">
      <div class="footer-grid">
        <div class="footer-col">
          <a href="{prefix}/index.html" class="brand" style="margin-bottom:10px;">
            <span class="brand-mark" aria-hidden="true">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>
            </span>
            <span>Observatorio Técnico</span>
          </a>
          <p style="font-size:13px;color:var(--text-muted);max-width:360px;margin:8px 0 0;">
            Publicación técnica independiente en español dedicada a comparativas de equipamiento, eficiencia energética en el hogar y herramientas de cálculo para electrónica, audio y entrenamiento.
          </p>
        </div>

        <div class="footer-col">
          <h4>Categorías</h4>
          <ul>{cat_li}</ul>
        </div>

        <div class="footer-col">
          <h4>Observatorio</h4>
          <ul>
            <li><a href="{prefix}/sobre-nosotros.html">Sobre Nosotros</a></li>
            <li><a href="{prefix}/sobre-nosotros.html#metodologia">Metodología</a></li>
            <li><a href="{prefix}/index.html#calculadoras">Calculadoras Técnicas</a></li>
            <li><a href="{prefix}/contacto.html">Contacto</a></li>
          </ul>
        </div>

        <div class="footer-col">
          <h4>Transparencia y Legal</h4>
          <ul>
            <li><a href="{prefix}/aviso-legal.html">Aviso Legal</a></li>
            <li><a href="{prefix}/privacidad.html">Política de Privacidad</a></li>
            <li><a href="{prefix}/cookies.html">Política de Cookies</a></li>
          </ul>
        </div>
      </div>

      <div class="footer-bottom">
        <span>© 2026 Observatorio Técnico (observatoriotecnico.online). Contacto: {CONTACT_EMAIL}</span>
        <span>En calidad de Afiliado de Amazon, obtenemos ingresos por las compras adscritas que cumplen los requisitos aplicables (tag: {esc(amazon_tag)}).</span>
      </div>
    </div>
  </footer>

  <div id="cookie-banner" class="cookie-banner" role="dialog" aria-label="Aviso de cookies">
    <p style="margin:0 0 12px;font-size:13px;color:var(--text-muted);">
      Utilizamos cookies técnicas necesarias y, con tu consentimiento, cookies analíticas y publicitarias de Google AdSense. Puedes consultar o cambiar tu elección en la <a href="{prefix}/cookies.html" style="color:var(--accent);text-decoration:underline;">Política de Cookies</a>.
    </p>
    <div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:flex-end;">
      <button type="button" class="btn-sec" onclick="otSetCookieConsent('necessary')">Solo necesarias</button>
      <button type="button" class="btn-primary" onclick="otSetCookieConsent('all')">Aceptar todas</button>
    </div>
  </div>
  <script src="{prefix}/assets/editorial.js"></script>"""


def _widget_micro_herramienta(nicho_slug, categoria):
    slug = (nicho_slug or "").lower()
    if slug == "baterias-9v-6f22-multimetro-vc830l":
        return """
        <section class="card">
          <span class="badge">Herramienta de Taller</span>
          <h2 style="margin:10px 0 6px;font-size:20px;">Calculadora de caída de tensión y escala VC830L</h2>
          <p style="font-size:14px;color:var(--text-muted);margin:0 0 16px;">Calcula V = I × R y verifica al instante qué escala seleccionar en tu multímetro digital.</p>
          <div class="grid-3">
            <label style="font-size:13px;font-weight:600;">Corriente I (Amperios)<input id="mh-i" type="number" step="0.01" value="0.5" oninput="calcElec()" class="inp"/></label>
            <label style="font-size:13px;font-weight:600;">Resistencia R (Ohmios)<input id="mh-r" type="number" step="0.1" value="10" oninput="calcElec()" class="inp"/></label>
            <div><span style="font-size:13px;font-weight:600;display:block;">Tensión esperada</span><div id="mh-out" class="calc-output font-mono">5.00 V · Escala DCV 20V</div></div>
          </div>
          <script>
            function calcElec(){
              const i=parseFloat(document.getElementById('mh-i').value||0), r=parseFloat(document.getElementById('mh-r').value||0), v=i*r;
              const esc = v<=0.2?'DCV 200mV':v<=2?'DCV 2000mV':v<=20?'DCV 20V':v<=200?'DCV 200V':'DCV 1000V';
              document.getElementById('mh-out').textContent = v.toFixed(2)+' V · Escala '+esc;
            }
          </script>
        </section>"""
    if slug in ("interfaz-audio-usb-behringer-umc204hd-home", "microfono-condensador-xlr-behringer-c1-pod", "brazo-articulado-microfono-filtro-antipop-"):
        return """
        <section class="card">
          <span class="badge">Ajuste de Estudio</span>
          <h2 style="margin:10px 0 6px;font-size:20px;">Selector de ganancia Phantom +48V y cableado</h2>
          <p style="font-size:14px;color:var(--text-muted);margin:0 0 16px;">Configura tu cadena de audio antes de grabar para evitar saturación o ruido de fondo.</p>
          <div class="grid-2">
            <label style="font-size:13px;font-weight:600;">Tipo de micrófono
              <select id="hs-mic" onchange="calcStudio()" class="inp">
                <option value="cond">Condensador XLR (ej. Behringer C-1)</option>
                <option value="din">Dinámico XLR</option>
              </select>
            </label>
            <div><span style="font-size:13px;font-weight:600;display:block;">Ajuste recomendado</span>
              <div id="hs-out" class="calc-output font-mono">Activar +48V · Cable XLR balanceado · Gain 55 %</div>
            </div>
          </div>
          <script>
            function calcStudio(){
              const m=document.getElementById('hs-mic').value;
              document.getElementById('hs-out').textContent = m==='cond'
                ? 'Activar +48V · Cable XLR balanceado · Gain 50-60 %'
                : 'Desactivar +48V · Cable XLR balanceado · Gain 70-80 %';
            }
          </script>
        </section>"""
    if slug in ("cinturon-lastre-calistenia-dominadas-fondo", "mancuernas-ajustables-entrenamiento-casa", "munequeras-powerlifting-entrenamiento-fuer", "straps-levantamiento-pesas-gimnasio-agarre"):
        return """
        <section class="card">
          <span class="badge">Cálculo de Entrenamiento</span>
          <h2 style="margin:10px 0 6px;font-size:20px;">Calculadora de 1RM y carga de trabajo</h2>
          <p style="font-size:14px;color:var(--text-muted);margin:0 0 16px;">Estima tu repetición máxima teórica (fórmula Epley) y tu carga recomendada al 75 %.</p>
          <div class="grid-3">
            <label style="font-size:13px;font-weight:600;">Peso total o lastre (kg)<input id="gym-w" type="number" step="1" value="20" oninput="calcGym()" class="inp"/></label>
            <label style="font-size:13px;font-weight:600;">Repeticiones limpias<input id="gym-reps" type="number" min="1" max="20" value="8" oninput="calcGym()" class="inp"/></label>
            <div><span style="font-size:13px;font-weight:600;display:block;">Resultado estimado</span><div id="gym-out" class="calc-output font-mono">1RM: 25.3 kg · Serie 75 %: 19.0 kg</div></div>
          </div>
          <script>
            function calcGym(){
              const w=parseFloat(document.getElementById('gym-w').value||0), r=parseFloat(document.getElementById('gym-reps').value||1);
              const rm = r<=1 ? w : w*(1+r/30);
              document.getElementById('gym-out').textContent = '1RM: '+rm.toFixed(1)+' kg · Serie 75 %: '+(rm*0.75).toFixed(1)+' kg';
            }
          </script>
        </section>"""
    return ""


def _render_pagina_pilar(nicho_slug, datos, amazon_tag, adsense_client):
    esc = html.escape
    cat = _normalizar_categoria(datos.get("categoria", "Electrónica"))
    cat_slug = next((s for n, s, _, _ in CATEGORIAS_INFO if n == cat), "electronica")
    canonical = f"{BASE_URL}/{nicho_slug}/"
    productos = datos.get("productos", [])
    modalidades = datos.get("modalidades_tabla", [])
    widget_html = _widget_micro_herramienta(nicho_slug, cat)

    intro_html = "".join(f"<p style='font-size:16px;color:var(--text-muted);margin:0 0 14px;'>{esc(p)}</p>" for p in datos.get("intro", [datos.get("resumen", "")]))

    criterios_html = ""
    if datos.get("criterios"):
        c_cards = "".join(
            f"<div class='card' style='margin-bottom:0;padding:18px;'><h3 style='font-size:16px;margin-bottom:6px;color:var(--accent);'>{esc(t)}</h3><p style='margin:0;font-size:14px;color:var(--text-muted);'>{esc(d)}</p></div>"
            for t, d in datos["criterios"]
        )
        criterios_html = f"""
        <section style="margin-bottom:28px;">
          <h2 style="font-size:24px;margin-bottom:14px;">Criterios objetivos de compra y evaluación</h2>
          <div class="grid-3">{c_cards}</div>
        </section>"""

    tabla_html = ""
    tarjetas_html = ""
    if productos:
        filas_tabla = ""
        for p in productos:
            p_file = p.get("file") or f"{_slugify(p.get('nombre', 'producto'))}.html"
            p_url = f"./{p_file}"
            amz_url = _url_amazon(p.get("busqueda_amazon") or p.get("nombre"), amazon_tag)
            punt = float(p.get("puntuacion", 9.0) or 9.0)
            filas_tabla += f"""
            <tr>
              <td><a href="{esc(p_url)}" style="font-weight:700;color:var(--accent);">{esc(p.get('nombre', ''))}</a></td>
              <td><span class="badge">{esc(p.get('veredicto', ''))}</span></td>
              <td class="font-mono" style="font-weight:700;">{punt:.1f} / 10</td>
              <td>{esc(p.get('gama', 'Recomendado'))}</td>
              <td style="text-align:right;"><a href="{esc(amz_url)}" rel="nofollow sponsored noopener" target="_blank" class="btn-amazon">Ver ficha y ofertas en Amazon.es</a></td>
            </tr>"""

            pros_li = "".join(f"<li>+ {esc(x)}</li>" for x in p.get("pros", []))
            contras_li = "".join(f"<li>- {esc(x)}</li>" for x in p.get("contras", []))
            tarjetas_html += f"""
            <article class="card">
              <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap;margin-bottom:10px;">
                <div>
                  <span class="badge">{esc(p.get('veredicto', ''))}</span>
                  <h3 style="margin-top:10px;margin-bottom:4px;font-size:20px;"><a href="{esc(p_url)}">{esc(p.get('nombre', ''))}</a></h3>
                </div>
                <span class="font-mono" style="color:var(--accent);font-weight:700;font-size:15px;">Nota técnica: {punt:.1f} / 10</span>
              </div>
              <p style="font-size:15px;color:var(--text-muted);margin:0 0 14px;">{esc(p.get('resumen', ''))}</p>
              <div class="grid-2" style="font-size:13px;margin:14px 0 18px;">
                <div class="pros-box"><strong style="color:var(--success);">Puntos fuertes</strong><ul style="padding-left:16px;margin:6px 0 0;color:var(--text);">{pros_li}</ul></div>
                <div class="contras-box"><strong style="color:var(--danger);">Aspectos a mejorar</strong><ul style="padding-left:16px;margin:6px 0 0;color:var(--text);">{contras_li}</ul></div>
              </div>
              <div style="display:flex;gap:10px;flex-wrap:wrap;">
                <a href="{esc(amz_url)}" rel="nofollow sponsored noopener" target="_blank" class="btn-amazon">Ver ficha y ofertas en Amazon.es</a>
                <a href="{esc(p_url)}" class="btn-sec">Ver ficha técnica completa</a>
              </div>
            </article>"""
        tabla_html = f"""
        <section>
          <h2 style="font-size:24px;margin-bottom:14px;">Tabla comparativa rápida</h2>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Modelo</th><th>Veredicto</th><th>Puntuación</th><th>Gama</th><th style="text-align:right;">Disponibilidad</th></tr></thead>
              <tbody>{filas_tabla}</tbody>
            </table>
          </div>
        </section>"""
    elif modalidades:
        filas_mod = "".join(
            f"<tr><td style='font-weight:700;'>{esc(m[0])}</td><td>{esc(m[1])}</td><td>{esc(m[2])}</td><td style='color:var(--text-muted);'>{esc(m[3])}</td></tr>"
            for m in modalidades
        )
        tabla_html = f"""
        <section>
          <h2 style="font-size:24px;margin-bottom:14px;">Cuadro comparativo de modalidades y condiciones</h2>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Modalidad</th><th>Estructura</th><th>Ventaja principal</th><th>Punto a vigilar</th></tr></thead>
              <tbody>{filas_mod}</tbody>
            </table>
          </div>
        </section>"""

    sub_dir = os.path.join(SITIOS_DIR, nicho_slug)
    sub_links_html = ""
    if os.path.isdir(sub_dir):
        tematicas = [f for f in sorted(os.listdir(sub_dir)) if f in SUBPAGINAS_TEMATICAS]
        if tematicas:
            links_li = "".join(
                f"<a href='./{esc(fn)}' class='card' style='margin-bottom:0;padding:16px;display:block;'><strong style='font-size:15px;color:var(--text);'>{esc(SUBPAGINAS_TEMATICAS[fn][0])}</strong><span style='display:block;font-size:13px;color:var(--text-muted);margin-top:4px;'>Leer análisis específico →</span></a>"
                for fn in tematicas
            )
            sub_links_html = f"""
            <section style="margin-top:28px;">
              <h2 style="font-size:24px;margin-bottom:14px;">Capítulos técnicos complementarios</h2>
              <div class="grid-3">{links_li}</div>
            </section>"""

    faq_html = _render_faq_doble_columna(
        datos.get("faqs", []),
        subtitulo="Preguntas frecuentes reales sobre compatibilidad, mantenimiento y garantía legal en España.",
    )

    return f"""<!DOCTYPE html>
<html lang="es">
{_render_head(datos.get('titulo', nicho_slug) + ' | Observatorio Técnico', datos.get('resumen', ''), canonical, '..', adsense_client)}
<body>
{_render_navbar('..')}
  <main class="wrap">
    <nav class="breadcrumb" aria-label="Ruta de navegación">
      <a href="../index.html">Inicio</a>
      <span>/</span>
      <a href="../index.html?cat={esc(cat_slug)}#catalogo">{esc(cat)}</a>
      <span>/</span>
      <span style="color:var(--text);font-weight:600;">Guía técnica</span>
    </nav>

    <header class="article-header">
      <span class="badge">{esc(cat)}</span>
      <h1 style="font-size:clamp(26px,3.8vw,38px);margin:12px 0 12px;">{esc(datos.get('titulo', ''))}</h1>
      <p style="font-size:18px;color:var(--text-muted);margin:0;">{esc(datos.get('resumen', ''))}</p>
      <div class="article-meta-bar">
        <strong style="color:var(--text);">Equipo Observatorio Técnico</strong>
        <span>·</span>
        <span>Actualizado: {FECHA_ACTUALIZACION}</span>
        <span>·</span>
        <span>{esc(datos.get('lectura_min', '6 min'))} de lectura</span>
      </div>
    </header>

    <section class="card">
      <h2 style="font-size:20px;margin-bottom:10px;">Introducción práctica</h2>
      {intro_html}
    </section>

    {widget_html}
    {tabla_html}
    {criterios_html}
    {tarjetas_html}
    {sub_links_html}
    {faq_html}
  </main>
{_render_footer('..', amazon_tag)}
</body>
</html>"""


def _render_pagina_producto(p, nicho_slug, nicho_titulo, datos, otros_productos, amazon_tag, adsense_client):
    esc = html.escape
    p_file = p.get("file") or f"{_slugify(p.get('nombre', 'producto'))}.html"
    canonical = f"{BASE_URL}/{nicho_slug}/{p_file}"
    amz_url = _url_amazon(p.get("busqueda_amazon") or p.get("nombre"), amazon_tag)
    punt = float(p.get("puntuacion", 9.0) or 9.0)
    specs_rows = "".join(
        f"<tr><td style='color:var(--text-muted);font-weight:600;'>{esc(k)}</td><td class='font-mono'>{esc(str(v))}</td></tr>"
        for k, v in (p.get("specs") or {}).items()
    )
    pros_li = "".join(f"<li>+ {esc(x)}</li>" for x in p.get("pros", []))
    contras_li = "".join(f"<li>- {esc(x)}</li>" for x in p.get("contras", []))
    otros_links = "".join(
        f"<a href='./{esc(op.get('file') or (_slugify(op.get('nombre', 'prod')) + '.html'))}' class='card' style='margin-bottom:0;display:block;font-weight:700;'>{esc(op.get('nombre', ''))}<span style='display:block;font-size:12px;color:var(--accent);margin-top:6px;'>Ver ficha →</span></a>"
        for op in otros_productos
    )

    return f"""<!DOCTYPE html>
<html lang="es">
{_render_head(p.get('nombre', '') + ' — Ficha Técnica | Observatorio Técnico', p.get('resumen', ''), canonical, '..', adsense_client)}
<body>
{_render_navbar('..')}
  <main class="wrap-narrow">
    <nav class="breadcrumb" aria-label="Ruta de navegación">
      <a href="../index.html">Inicio</a>
      <span>/</span>
      <a href="./index.html">{esc(nicho_titulo)}</a>
      <span>/</span>
      <span style="color:var(--text);font-weight:600;">{esc(p.get('nombre', ''))}</span>
    </nav>

    <section class="card">
      <span class="badge">{esc(p.get('veredicto', ''))}</span>
      <h1 style="margin:12px 0 10px;font-size:clamp(24px,3.4vw,34px);">{esc(p.get('nombre', ''))}</h1>
      <p style="color:var(--text-muted);font-size:16px;margin:0 0 14px;">{esc(p.get('resumen', ''))}</p>
      <p class="font-mono" style="color:var(--accent);font-weight:700;margin:0 0 18px;">Valoración técnica: {punt:.1f} / 10 · {esc(p.get('gama', 'Recomendado'))}</p>
      <div class="grid-2" style="font-size:13px;margin:0 0 20px;">
        <div class="pros-box"><strong style="color:var(--success);">Puntos fuertes</strong><ul style="padding-left:16px;margin:6px 0 0;">{pros_li}</ul></div>
        <div class="contras-box"><strong style="color:var(--danger);">Aspectos a mejorar</strong><ul style="padding-left:16px;margin:6px 0 0;">{contras_li}</ul></div>
      </div>
      <div style="display:flex;gap:10px;flex-wrap:wrap;">
        <a href="{esc(amz_url)}" rel="nofollow sponsored noopener" target="_blank" class="btn-amazon">Ver ficha y ofertas en Amazon.es</a>
        <a href="./index.html" class="btn-sec">Volver a la comparativa completa</a>
      </div>
    </section>

    <h2 style="font-size:22px;margin-bottom:12px;">Especificaciones técnicas de referencia</h2>
    <div class="table-wrap"><table><tbody>{specs_rows}</tbody></table></div>

    <h2 style="font-size:22px;margin-bottom:12px;">Alternativas comparadas en la guía</h2>
    <div class="grid-3">{otros_links}</div>
  </main>
{_render_footer('..', amazon_tag)}
</body>
</html>"""


def _render_subpagina_tematica(nicho_slug, fn, datos, amazon_tag, adsense_client):
    esc = html.escape
    titulo_tpl, desc_tpl = SUBPAGINAS_TEMATICAS[fn]
    tema_corto = datos.get("titulo", nicho_slug).split(":")[0]
    desc = desc_tpl.format(tema=tema_corto.lower())
    canonical = f"{BASE_URL}/{nicho_slug}/{fn}"
    cat = _normalizar_categoria(datos.get("categoria", "Hogar y Energía"))
    criterios_li = "".join(
        f"<li><strong>{esc(t)}:</strong> {esc(d)}</li>"
        for t, d in datos.get("criterios", [])
    )
    faq_html = _render_faq_doble_columna(datos.get("faqs", [])[:4])
    return f"""<!DOCTYPE html>
<html lang="es">
{_render_head(f"{titulo_tpl} | {tema_corto}", desc, canonical, '..', adsense_client)}
<body>
{_render_navbar('..')}
  <main class="wrap-narrow">
    <nav class="breadcrumb" aria-label="Ruta de navegación">
      <a href="../index.html">Inicio</a>
      <span>/</span>
      <a href="./index.html">{esc(tema_corto)}</a>
      <span>/</span>
      <span style="color:var(--text);font-weight:600;">{esc(titulo_tpl)}</span>
    </nav>

    <article class="card">
      <span class="badge">{esc(cat)}</span>
      <h1 style="margin:12px 0 10px;font-size:clamp(24px,3.4vw,34px);">{esc(titulo_tpl)}</h1>
      <p style="font-size:17px;color:var(--text-muted);margin:0 0 16px;">{esc(desc)}</p>
      <div class="article-meta-bar" style="margin-bottom:18px;">
        <strong style="color:var(--text);">Equipo Observatorio Técnico</strong>
        <span>·</span>
        <span>Actualizado: {FECHA_ACTUALIZACION}</span>
      </div>
      <p style="font-size:15px;color:var(--text-muted);">
        Dentro de <strong>{esc(tema_corto)}</strong>, analizar los costes ocultos, la compatibilidad real y los requisitos de mantenimiento evita errores frecuentes tras la compra o contratación.
      </p>
      <h2 style="font-size:20px;margin:20px 0 10px;">Puntos clave de verificación</h2>
      <ul style="padding-left:18px;color:var(--text-muted);display:grid;gap:8px;margin:0 0 20px;">{criterios_li}</ul>
      <a href="./index.html" class="btn-primary">Ver comparativa principal completa</a>
    </article>

    {faq_html}
  </main>
{_render_footer('..', amazon_tag)}
</body>
</html>"""


CALCULADORAS_CATALOGO = [
    {
        "slug": "calculadora-awg-mm2-amperaje",
        "titulo": "Calculadora de calibre AWG a mm² y amperaje máximo",
        "categoria": "Calculadoras Técnicas",
        "cover": "calc-awg.svg",
        "desc": "Convierte calibres AWG a sección en mm² y estima el amperaje seguro en conductores de cobre.",
        "herramientas": [
            ("Crimpadora de terminales y punteras", "crimpadora terminales cable electronica"),
            ("Pelacables automático de precisión", "pelacables automatico precision"),
            ("Multímetro digital VC830L", "multimetro digital vc830l"),
        ],
        "html_widget": """
        <div class="card">
          <h2 style="font-size:20px;margin-bottom:10px;">Conversor AWG a mm² y corriente máxima</h2>
          <label style="font-size:13px;font-weight:600;">Selecciona calibre AWG:
            <select id="awg-sel" onchange="calcAWG()" class="inp">
              <option value="24">24 AWG</option><option value="22">22 AWG</option><option value="20">20 AWG</option>
              <option value="18" selected>18 AWG</option><option value="16">16 AWG</option><option value="14">14 AWG</option>
              <option value="12">12 AWG</option><option value="10">10 AWG</option>
            </select>
          </label>
          <div id="awg-out" class="calc-output font-mono">Sección: 0.823 mm² · Amperaje máx. chasis: 16 A</div>
        </div>
        <script>
          function calcAWG(){
            const map={24:[0.205,3.5],22:[0.326,7],20:[0.518,11],18:[0.823,16],16:[1.31,22],14:[2.08,32],12:[3.31,41],10:[5.26,55]};
            const d=map[document.getElementById('awg-sel').value];
            document.getElementById('awg-out').textContent='Sección: '+d[0]+' mm² · Amperaje máx. chasis: '+d[1]+' A';
          }
        </script>""",
    },
    {
        "slug": "calculadora-1rm-discos-barra",
        "titulo": "Calculadora de fuerza 1RM y reparto de discos en barra olímpica",
        "categoria": "Calculadoras Técnicas",
        "cover": "calc-1rm.svg",
        "desc": "Calcula tu repetición máxima y los discos exactos por cada lado en barra olímpica de 20 kg.",
        "herramientas": [
            ("Cinturón de palanca Powerlifting", "cinturon palanca powerlifting"),
            ("Straps de levantamiento acolchados", "straps levantamiento pesas"),
            ("Muñequeras rígidas de fuerza", "munequeras powerlifting"),
        ],
        "html_widget": """
        <div class="card">
          <h2 style="font-size:20px;margin-bottom:10px;">1RM y discos por lado (barra 20 kg)</h2>
          <div class="grid-2">
            <label style="font-size:13px;font-weight:600;">Peso levantado (kg)<input id="rm-w" type="number" value="100" oninput="calcRM()" class="inp"/></label>
            <label style="font-size:13px;font-weight:600;">Repeticiones<input id="rm-r" type="number" value="5" min="1" max="20" oninput="calcRM()" class="inp"/></label>
          </div>
          <div id="rm-out" class="calc-output font-mono">1RM: 116.7 kg · Discos/lado para 100 kg: 20 + 20 kg</div>
        </div>
        <script>
          function calcRM(){
            const w=parseFloat(document.getElementById('rm-w').value||0), r=parseFloat(document.getElementById('rm-r').value||1);
            const rm=r<=1?w:w*(1+r/30);
            let lado=Math.max(0,(w-20)/2), placas=[25,20,15,10,5,2.5,1.25], res=[];
            for(const p of placas){while(lado>=p-0.01){res.push(p);lado-=p;}}
            document.getElementById('rm-out').textContent='1RM: '+rm.toFixed(1)+' kg · Discos/lado para '+w+' kg: '+(res.length?res.join(' + ')+' kg':'Solo barra');
          }
        </script>""",
    },
    {
        "slug": "calculadora-autonomia-baterias-mah-wh",
        "titulo": "Calculadora de autonomía de baterías mAh / Wh y consumo en vatios",
        "categoria": "Calculadoras Técnicas",
        "cover": "calc-baterias.svg",
        "desc": "Calcula los vatios-hora reales y las horas estimadas de autonomía según la carga conectada.",
        "herramientas": [
            ("Baterías 9V y pilas recargables 18650", "bateria 18650 recargable cargador"),
            ("Cargador inteligente de baterías Li-Ion", "cargador baterias li-ion 18650"),
            ("Tester comprobador de capacidad USB", "tester capacidad baterias"),
        ],
        "html_widget": """
        <div class="card">
          <h2 style="font-size:20px;margin-bottom:10px;">Autonomía real en horas y vatios-hora</h2>
          <div class="grid-3">
            <label style="font-size:13px;font-weight:600;">Capacidad (mAh)<input id="bat-mah" type="number" value="3000" oninput="calcBat()" class="inp"/></label>
            <label style="font-size:13px;font-weight:600;">Voltaje nominal (V)<input id="bat-v" type="number" step="0.1" value="3.7" oninput="calcBat()" class="inp"/></label>
            <label style="font-size:13px;font-weight:600;">Consumo carga (W)<input id="bat-w" type="number" step="0.1" value="2.5" oninput="calcBat()" class="inp"/></label>
          </div>
          <div id="bat-out" class="calc-output font-mono">Energía: 11.10 Wh · Autonomía aprox.: 4.44 h</div>
        </div>
        <script>
          function calcBat(){
            const mah=parseFloat(document.getElementById('bat-mah').value||0), v=parseFloat(document.getElementById('bat-v').value||0), w=Math.max(0.1,parseFloat(document.getElementById('bat-w').value||1));
            const wh=(mah/1000)*v;
            document.getElementById('bat-out').textContent='Energía: '+wh.toFixed(2)+' Wh · Autonomía aprox.: '+(wh/w).toFixed(2)+' h';
          }
        </script>""",
    },
    {
        "slug": "calculadora-ganancia-snr-audio",
        "titulo": "Calculadora de ganancia y relación señal/ruido (SNR) para home studio",
        "categoria": "Calculadoras Técnicas",
        "cover": "calc-snr.svg",
        "desc": "Estima el margen dinámico y el ajuste de ganancia para micrófonos de condensador e interfaces USB.",
        "herramientas": [
            ("Interfaz USB Behringer UMC204HD", "Behringer UMC204HD interfaz audio usb"),
            ("Cable XLR balanceado profesional", "cable xlr balanceado microfono"),
            ("Filtro antipop de doble malla", "filtro antipop estudio microfono"),
        ],
        "html_widget": """
        <div class="card">
          <h2 style="font-size:20px;margin-bottom:10px;">Estimador de ganancia y SNR</h2>
          <div class="grid-2">
            <label style="font-size:13px;font-weight:600;">Nivel de señal deseado (dBFS)<input id="sn-sig" type="number" value="-12" oninput="calcSNR()" class="inp"/></label>
            <label style="font-size:13px;font-weight:600;">Piso de ruido interfaz (dBFS)<input id="sn-noise" type="number" value="-78" oninput="calcSNR()" class="inp"/></label>
          </div>
          <div id="sn-out" class="calc-output font-mono">SNR efectiva: 66.0 dB · Margen limpio para voz</div>
        </div>
        <script>
          function calcSNR(){
            const s=parseFloat(document.getElementById('sn-sig').value||-12), n=parseFloat(document.getElementById('sn-noise').value||-78);
            const snr=s-n;
            document.getElementById('sn-out').textContent='SNR efectiva: '+snr.toFixed(1)+' dB · '+(snr>=60?'Margen limpio para voz':'Sube ganancia o acerca el micrófono');
          }
        </script>""",
    },
]


def _generar_calculadoras_y_json(dist_dir, cfg, base_url, urls_sitemap, tarjetas_portada_extra):
    calc_dir = os.path.join(dist_dir, "calculadoras")
    os.makedirs(calc_dir, exist_ok=True)
    lista_json = []
    esc = html.escape
    tag = cfg["AMAZON_TAG"]
    adsense_client = cfg["ADSENSE_CLIENT"]

    for c in CALCULADORAS_CATALOGO:
        canonical = f"{base_url}/calculadoras/{c['slug']}.html"
        links_herr = "".join(
            f"<a href='{esc(_url_amazon(q, tag))}' rel='nofollow sponsored noopener' target='_blank' class='btn-amazon' style='margin-right:8px;margin-bottom:8px;'>{esc(nom)}</a>"
            for nom, q in c["herramientas"]
        )
        page_html = f"""<!DOCTYPE html>
<html lang="es">
{_render_head(c['titulo'] + ' | Observatorio Técnico', c['desc'], canonical, '..', adsense_client)}
<body>
{_render_navbar('..')}
  <main class="wrap-narrow">
    <nav class="breadcrumb" aria-label="Ruta de navegación">
      <a href="../index.html">Inicio</a>
      <span>/</span>
      <a href="../index.html#calculadoras">Calculadoras Técnicas</a>
      <span>/</span>
      <span style="color:var(--text);font-weight:600;">{esc(c['titulo'])}</span>
    </nav>
    <span class="badge">{esc(c['categoria'])}</span>
    <h1 style="margin:12px 0 8px;font-size:clamp(24px,3.4vw,34px);">{esc(c['titulo'])}</h1>
    <p style="color:var(--text-muted);margin:0 0 22px;font-size:16px;">{esc(c['desc'])}</p>
    {c['html_widget']}
    <section class="card">
      <h2 style="font-size:18px;margin-bottom:12px;">Herramientas relacionadas en Amazon.es</h2>
      <div style="display:flex;flex-wrap:wrap;">{links_herr}</div>
    </section>
  </main>
{_render_footer('..', tag)}
</body>
</html>"""
        with open(os.path.join(calc_dir, f"{c['slug']}.html"), "w", encoding="utf-8") as fc:
            fc.write(page_html)
        urls_sitemap.append(canonical)
        lista_json.append({"titulo": c["titulo"], "url": canonical, "categoria": c["categoria"]})
        tarjetas_portada_extra.append(f"""
        <a href="./calculadoras/{esc(c['slug'])}.html" class="blog-card">
          <div class="blog-thumb">
            <img src="./assets/covers/{esc(c['cover'])}" alt="{esc(c['titulo'])}" loading="lazy" />
            <span class="badge badge-overlay">Calculadora</span>
          </div>
          <div class="blog-body">
            <h3 class="blog-title">{esc(c['titulo'])}</h3>
            <p class="blog-excerpt">{esc(c['desc'])}</p>
            <div class="blog-meta">
              <span class="blog-author">Equipo Observatorio Técnico</span>
              <span>Herramienta interactiva →</span>
            </div>
          </div>
        </a>""")
    return lista_json


def _generar_paginas_legales(dist_dir, cfg, base_url, urls_sitemap):
    tag = cfg["AMAZON_TAG"]
    adsense_client = cfg["ADSENSE_CLIENT"]
    esc = html.escape

    paginas = [
        (
            "sobre-nosotros.html",
            "Sobre Nosotros y Metodología | Observatorio Técnico",
            "Conoce quién está detrás de Observatorio Técnico y nuestra metodología editorial independiente para analizar equipamiento y eficiencia.",
            """
            <article class="card">
              <span class="badge">Editorial</span>
              <h1 style="margin:12px 0 12px;font-size:clamp(26px,3.6vw,38px);">Sobre Observatorio Técnico</h1>
              <p style="color:var(--text-muted);font-size:16px;">
                <strong>Observatorio Técnico</strong> (<code>observatoriotecnico.online</code>) es una publicación digital independiente editada en España y orientada a ofrecer comparativas técnicas claras, calculadoras prácticas y guías de compra útiles para taller, estudio doméstico, entrenamiento y eficiencia en el hogar.
              </p>
              <p style="color:var(--text-muted);font-size:16px;">
                Nuestro objetivo es evitar fichas comerciales infladas y ayudar a decidir con criterios verificables: tolerancias mecánicas, compatibilidad eléctrica y acústica en España, facilidad de mantenimiento y garantía legal vigente.
              </p>

              <h2 id="metodologia" style="font-size:24px;margin:28px 0 12px;">Metodología de análisis y comparación</h2>
              <div class="grid-2">
                <div class="card" style="margin-bottom:0;background:var(--bg);">
                  <h3 style="font-size:16px;color:var(--accent);">1. Criterios técnicos medibles</h3>
                  <p style="margin:0;font-size:14px;color:var(--text-muted);">Contrastamos especificaciones de fabricante, normativas aplicables en la UE (marcado CE, garantía de 3 años, seguridad eléctrica) y desgaste en uso continuado.</p>
                </div>
                <div class="card" style="margin-bottom:0;background:var(--bg);">
                  <h3 style="font-size:16px;color:var(--accent);">2. Transparencia de precios y afiliación</h3>
                  <p style="margin:0;font-size:14px;color:var(--text-muted);">No mostramos precios estáticos inventados. Enlazamos directamente a Amazon.es para consultar el importe real del momento. La afiliación nunca altera las puntuaciones.</p>
                </div>
              </div>
            </article>""",
        ),
        (
            "contacto.html",
            "Contacto | Observatorio Técnico",
            "Contacta con la redacción de Observatorio Técnico para correcciones técnicas, consultas editoriales o avisos legales.",
            f"""
            <article class="card">
              <span class="badge">Redacción</span>
              <h1 style="margin:12px 0 12px;font-size:clamp(26px,3.6vw,38px);">Contacto editorial</h1>
              <p style="color:var(--text-muted);font-size:16px;">
                Si detectas algún dato técnico que requiera actualización, tienes sugerencias para nuevas calculadoras o deseas contactar por motivos legales o de colaboración editorial, escríbenos directamente a <a href="mailto:{CONTACT_EMAIL}" style="color:var(--accent);font-weight:700;">{CONTACT_EMAIL}</a> o utiliza el siguiente formulario:
              </p>
              <form id="ot-contact-form" style="display:grid;gap:14px;margin-top:20px;">
                <div class="grid-2">
                  <label style="font-size:13px;font-weight:600;">Nombre o entidad
                    <input type="text" id="cf-name" required class="inp" placeholder="Tu nombre" />
                  </label>
                  <label style="font-size:13px;font-weight:600;">Correo electrónico
                    <input type="email" id="cf-email" required class="inp" placeholder="nombre@ejemplo.com" />
                  </label>
                </div>
                <label style="font-size:13px;font-weight:600;">Asunto
                  <input type="text" id="cf-subject" required class="inp" placeholder="Consulta editorial / Corrección técnica" />
                </label>
                <label style="font-size:13px;font-weight:600;">Mensaje
                  <textarea id="cf-msg" rows="5" required class="inp" placeholder="Detalla tu consulta o el enlace de la guía..."></textarea>
                </label>
                <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;">
                  <button type="submit" class="btn-primary">Enviar mensaje</button>
                  <a href="mailto:{CONTACT_EMAIL}" class="btn-sec">Abrir cliente de correo</a>
                </div>
                <div id="cf-feedback" class="calc-output" style="display:none;"></div>
              </form>
              <script>
                document.getElementById('ot-contact-form').addEventListener('submit', function(e){{
                  e.preventDefault();
                  var n=document.getElementById('cf-name').value.trim();
                  var em=document.getElementById('cf-email').value.trim();
                  var s=document.getElementById('cf-subject').value.trim();
                  var m=document.getElementById('cf-msg').value.trim();
                  var fb=document.getElementById('cf-feedback');
                  fb.style.display='block';
                  fb.textContent='Mensaje preparado para {CONTACT_EMAIL}. Si no se abre tu gestor de correo automáticamente, escríbenos directamente a esa dirección.';
                  window.location.href='mailto:{CONTACT_EMAIL}?subject='+encodeURIComponent(s)+'&body='+encodeURIComponent('De: '+n+' ('+em+')\\n\\n'+m);
                }});
              </script>
            </article>""",
        ),
        (
            "aviso-legal.html",
            "Aviso Legal | Observatorio Técnico",
            "Información general, condiciones de uso, propiedad intelectual y aviso de afiliación de observatoriotecnico.online.",
            f"""
            <article class="card">
              <span class="badge">Información Legal</span>
              <h1 style="margin:12px 0 12px;font-size:clamp(26px,3.6vw,38px);">Aviso Legal</h1>
              <p style="color:var(--text-muted);">En cumplimiento de la Ley 34/2002, de 11 de julio, de Servicios de la Sociedad de la Información y de Comercio Electrónico (LSSI-CE), se informa de los datos generales de este sitio web:</p>
              <ul style="color:var(--text-muted);display:grid;gap:8px;padding-left:18px;">
                <li><strong>Sitio web:</strong> <code>https://observatoriotecnico.online</code></li>
                <li><strong>Proyecto editorial:</strong> Observatorio Técnico (V3 Digitales)</li>
                <li><strong>Correo electrónico de contacto:</strong> <code>{CONTACT_EMAIL}</code></li>
              </ul>
              <h2 style="font-size:20px;margin:22px 0 8px;">1. Objeto y contenido informativo</h2>
              <p style="color:var(--text-muted);">Observatorio Técnico ofrece análisis comparativos, guías de compra y calculadoras orientativas con finalidad meramente informativa. Las especificaciones pueden ser actualizadas por los respectivos fabricantes sin previo aviso.</p>
              <h2 style="font-size:20px;margin:22px 0 8px;">2. Programa de Afiliados de Amazon</h2>
              <p style="color:var(--text-muted);">Este sitio participa en el Programa de Afiliados de Amazon EU (identificador <code>{esc(tag)}</code>). En calidad de Afiliado de Amazon, obtenemos ingresos por las compras adscritas que cumplen los requisitos aplicables, sin coste adicional para el usuario.</p>
              <h2 style="font-size:20px;margin:22px 0 8px;">3. Propiedad intelectual</h2>
              <p style="color:var(--text-muted);">Los textos editoriales, código de calculadoras, diseño y gráficos vectoriales propios están protegidos por la normativa de propiedad intelectual vigente.</p>
            </article>""",
        ),
        (
            "privacidad.html",
            "Política de Privacidad | Observatorio Técnico",
            "Política de privacidad, tratamiento de datos RGPD, uso de Google AdSense y cookies publicitarias de terceros en observatoriotecnico.online.",
            f"""
            <article class="card">
              <span class="badge">Privacidad y RGPD</span>
              <h1 style="margin:12px 0 12px;font-size:clamp(26px,3.6vw,38px);">Política de Privacidad</h1>
              <p style="color:var(--text-muted);">De conformidad con el Reglamento (UE) 2016/679 (RGPD) y la Ley Orgánica 3/2018 (LOPDGDD), te informamos sobre cómo tratamos los datos personales en <strong>Observatorio Técnico</strong> (<code>observatoriotecnico.online</code>).</p>
              <h2 style="font-size:20px;margin:22px 0 8px;">1. Responsable y contacto</h2>
              <p style="color:var(--text-muted);">Para cualquier consulta relacionada con privacidad o ejercicio de derechos (acceso, rectificación, supresión, limitación y oposición), puedes escribir a <code>{CONTACT_EMAIL}</code>.</p>
              <h2 style="font-size:20px;margin:22px 0 8px;">2. Publicidad de terceros: Google AdSense y DoubleClick</h2>
              <p style="color:var(--text-muted);">
                Este sitio web utiliza <strong>Google AdSense</strong> (editor <code>{esc(adsense_client)}</code>) para mostrar anuncios relevantes. Proveedores externos, incluido Google, utilizan cookies (como la cookie de <strong>DoubleClick / DART</strong>) para mostrar anuncios basados en las visitas anteriores de un usuario a este sitio web o a otros sitios web.
              </p>
              <p style="color:var(--text-muted);">
                El uso de cookies publicitarias permite a Google y a sus socios mostrar anuncios basados en tu navegación. Puedes inhabilitar la publicidad personalizada en cualquier momento visitando <a href="https://adssettings.google.com" rel="nofollow noopener" target="_blank" style="color:var(--accent);text-decoration:underline;">Configuración de anuncios de Google</a> o gestionando tus preferencias en nuestra <a href="./cookies.html" style="color:var(--accent);text-decoration:underline;">Política de Cookies</a>.
              </p>
              <h2 style="font-size:20px;margin:22px 0 8px;">3. Enlaces externos y analítica</h2>
              <p style="color:var(--text-muted);">Al pulsar enlaces hacia Amazon.es u otros comercios externos, dichos sitios aplican sus propias políticas de privacidad y cookies. Conservamos únicamente los datos enviados voluntariamente por correo electrónico el tiempo necesario para responder a tu consulta.</p>
            </article>""",
        ),
        (
            "cookies.html",
            "Política de Cookies | Observatorio Técnico",
            "Información detallada sobre el uso de cookies técnicas, de medición y publicitarias en observatoriotecnico.online con panel de gestión de consentimiento.",
            """
            <article class="card">
              <span class="badge">Consentimiento</span>
              <h1 style="margin:12px 0 12px;font-size:clamp(26px,3.6vw,38px);">Política de Cookies</h1>
              <p style="color:var(--text-muted);">Una cookie es un pequeño archivo que se almacena en tu navegador para recordar preferencias de uso o permitir funciones técnicas y publicitarias.</p>
              <h2 style="font-size:20px;margin:22px 0 8px;">Tipos de cookies utilizadas</h2>
              <ul style="color:var(--text-muted);display:grid;gap:8px;padding-left:18px;">
                <li><strong>Cookies técnicas necesarias:</strong> Guardan tu preferencia de consentimiento (<code>ot_cookie_consent_v1</code>) y aseguran la navegación básica.</li>
                <li><strong>Cookies publicitarias (Google AdSense / DoubleClick):</strong> Permiten gestionar la frecuencia de anuncios y personalizar publicidad cuando otorgas tu consentimiento.</li>
              </ul>

              <div class="card" style="background:var(--bg);margin-top:22px;">
                <h2 style="font-size:18px;margin-bottom:8px;">Panel de gestión de consentimiento</h2>
                <p style="font-size:14px;color:var(--text-muted);margin:0 0 14px;">Puedes modificar tu elección de cookies en cualquier momento mediante los siguientes botones:</p>
                <div style="display:flex;gap:10px;flex-wrap:wrap;">
                  <button type="button" class="btn-sec" onclick="otSetCookieConsent('necessary')">Guardar solo cookies necesarias</button>
                  <button type="button" class="btn-primary" onclick="otSetCookieConsent('all')">Aceptar todas las cookies</button>
                </div>
                <div id="cookie-status-msg" class="calc-output" style="display:none;"></div>
              </div>
            </article>""",
        ),
    ]

    for fn, title, desc, body_inner in paginas:
        canonical = f"{base_url}/{fn}"
        full_html = f"""<!DOCTYPE html>
<html lang="es">
{_render_head(title, desc, canonical, '.', adsense_client)}
<body>
{_render_navbar('.')}
  <main class="wrap-narrow">
    <nav class="breadcrumb" aria-label="Ruta de navegación">
      <a href="./index.html">Inicio</a>
      <span>/</span>
      <span style="color:var(--text);font-weight:600;">{esc(title.split('|')[0].strip())}</span>
    </nav>
    {body_inner}
  </main>
{_render_footer('.', tag)}
</body>
</html>"""
        with open(os.path.join(dist_dir, fn), "w", encoding="utf-8") as fl:
            fl.write(full_html)
        urls_sitemap.append(canonical)


def _sincronizar_guia_en_disco(nicho_slug, datos, cfg):
    carpeta = os.path.join(SITIOS_DIR, nicho_slug)
    os.makedirs(carpeta, exist_ok=True)
    tag = cfg["AMAZON_TAG"]
    adsense_client = cfg["ADSENSE_CLIENT"]

    with open(os.path.join(carpeta, "index.html"), "w", encoding="utf-8") as f:
        f.write(_render_pagina_pilar(nicho_slug, datos, tag, adsense_client))

    productos = datos.get("productos", [])
    for i, p in enumerate(productos):
        p_file = p.get("file") or f"{_slugify(p.get('nombre', f'producto-{i+1}'))}.html"
        otros = [op for j, op in enumerate(productos) if j != i][:3]
        with open(os.path.join(carpeta, p_file), "w", encoding="utf-8") as fp:
            fp.write(_render_pagina_producto(p, nicho_slug, datos.get("titulo", nicho_slug), datos, otros, tag, adsense_client))

    for fn in sorted(os.listdir(carpeta)):
        if fn in SUBPAGINAS_TEMATICAS:
            with open(os.path.join(carpeta, fn), "w", encoding="utf-8") as fs:
                fs.write(_render_subpagina_tematica(nicho_slug, fn, datos, tag, adsense_client))

    meta_payload = {
        "titulo": datos.get("titulo", nicho_slug),
        "categoria": _normalizar_categoria(datos.get("categoria", "Electrónica")),
        "productos": len(productos),
        "resumen": datos.get("resumen", ""),
        "cover": datos.get("cover") or _cover_de_categoria(datos.get("categoria", "Electrónica")),
        "lectura_min": datos.get("lectura_min", "6 min"),
    }
    with open(os.path.join(carpeta, "meta.json"), "w", encoding="utf-8") as fm:
        json.dump(meta_payload, fm, ensure_ascii=False, indent=2)


def _regenerar_portada_y_sitemap(dist_dir):
    cfg = _cargar_config_monetizacion()
    adsense_client = cfg["ADSENSE_CLIENT"]
    tag = cfg["AMAZON_TAG"]
    esc = html.escape

    for slug, g_datos in GUIAS_CURADAS.items():
        _sincronizar_guia_en_disco(slug, g_datos, cfg)

    nichos_dist = sorted(
        d for d in os.listdir(dist_dir)
        if not d.startswith(".")
        and d not in ("calculadoras", "assets", "__pycache__")
        and not d.startswith("equipamiento-tecnico-especializado-")
        and os.path.isdir(os.path.join(dist_dir, d))
    )

    urls_sitemap = [f"{BASE_URL}/"]
    sitemap_json = []
    tarjetas_portada = ""
    tarjetas_destacadas = ""
    total_productos = 0
    counts_by_cat = {slug: 0 for _, slug, _, _ in CATEGORIAS_INFO if slug != "calculadoras"}
    featured_slugs = {
        "kit-destornilladores-precision-moviles-por",
        "interfaz-audio-usb-behringer-umc204hd-home",
        "mancuernas-ajustables-entrenamiento-casa",
        "purificadores-aire-hogar-consumo-electrico",
        "monitores-ultrawide-productividad-programa",
        "sillas-ergonomicas-espalda-teletrabajo",
    }

    for d in nichos_dist:
        nicho_path = os.path.join(dist_dir, d)
        meta_path = os.path.join(nicho_path, "meta.json")
        titulo = d.replace("-", " ").title()
        cat = _inferir_categoria(titulo)
        resumen = "Análisis técnico comparativo con criterios de compra objetivos y guía práctica."
        cover = _cover_de_categoria(cat)
        lectura = "6 min"
        num_prods = 0
        if os.path.exists(meta_path):
            try:
                meta = json.load(open(meta_path, encoding="utf-8"))
                titulo = meta.get("titulo") or titulo
                cat = _normalizar_categoria(meta.get("categoria") or cat)
                resumen = meta.get("resumen") or resumen
                cover = meta.get("cover") or _cover_de_categoria(cat)
                lectura = meta.get("lectura_min") or lectura
                num_prods = int(meta.get("productos", 0) or 0)
            except Exception:
                pass
        if num_prods == 0:
            num_prods = len([f for f in os.listdir(nicho_path) if f.endswith(".html") and f != "index.html"])
        total_productos += num_prods
        cat_slug = next((s for n, s, _, _ in CATEGORIAS_INFO if n == cat), "tecnologia-productividad")
        counts_by_cat[cat_slug] = counts_by_cat.get(cat_slug, 0) + 1

        url_guia = f"{BASE_URL}/{d}/"
        urls_sitemap.append(url_guia)
        sitemap_json.append({"titulo": titulo, "url": url_guia, "categoria": cat})
        for fn in sorted(os.listdir(nicho_path)):
            if fn.endswith(".html") and fn != "index.html":
                urls_sitemap.append(f"{BASE_URL}/{d}/{fn}")

        card_html = f"""
        <a href="./{esc(d)}/" class="blog-card" data-guide-card data-cat="{esc(cat_slug)}" data-search="{esc(titulo + ' ' + cat + ' ' + resumen)}">
          <div class="blog-thumb">
            <img src="./assets/covers/{esc(cover)}" alt="{esc(titulo)}" loading="lazy" />
            <span class="badge badge-overlay">{esc(cat)}</span>
          </div>
          <div class="blog-body">
            <h3 class="blog-title">{esc(titulo)}</h3>
            <p class="blog-excerpt">{esc(resumen)}</p>
            <div class="blog-meta">
              <span class="blog-author">Equipo Observatorio Técnico</span>
              <span>{FECHA_ACTUALIZACION} · {esc(lectura)}</span>
            </div>
          </div>
        </a>"""
        tarjetas_portada += card_html
        if d in featured_slugs:
            tarjetas_destacadas += f"""
        <a href="./{esc(d)}/" class="blog-card">
          <div class="blog-thumb">
            <img src="./assets/covers/{esc(cover)}" alt="{esc(titulo)}" loading="lazy" />
            <span class="badge badge-overlay">{esc(cat)}</span>
          </div>
          <div class="blog-body">
            <h3 class="blog-title">{esc(titulo)}</h3>
            <p class="blog-excerpt">{esc(resumen)}</p>
            <div class="blog-meta">
              <span class="blog-author">Guía recomendada</span>
              <span>{esc(lectura)} →</span>
            </div>
          </div>
        </a>"""

    tarjetas_calc = []
    sitemap_json.extend(_generar_calculadoras_y_json(dist_dir, cfg, BASE_URL, urls_sitemap, tarjetas_calc))
    _generar_paginas_legales(dist_dir, cfg, BASE_URL, urls_sitemap)

    with open(os.path.join(dist_dir, "sitemap_urls.json"), "w", encoding="utf-8") as fj:
        json.dump(sitemap_json, fj, ensure_ascii=False, indent=2)

    areas_html = ""
    for nombre, slug, desc, _ in CATEGORIAS_INFO:
        icon = _ICONS_SVG.get(slug, "")
        if slug == "calculadoras":
            cnt_txt = f"{len(CALCULADORAS_CATALOGO)} herramientas"
            areas_html += f"""
        <a href="#calculadoras" class="area-card">
          <div class="area-card-top">
            <span class="dropdown-icon">{icon}</span>
            <span class="badge">{cnt_txt}</span>
          </div>
          <h3>{esc(nombre)}</h3>
          <p>{esc(desc)}</p>
        </a>"""
        else:
            cnt = counts_by_cat.get(slug, 0)
            cnt_txt = f"{cnt} guías" if cnt != 1 else "1 guía"
            areas_html += f"""
        <a href="#catalogo" class="area-card" data-cat-jump="{esc(slug)}">
          <div class="area-card-top">
            <span class="dropdown-icon">{icon}</span>
            <span class="badge">{cnt_txt}</span>
          </div>
          <h3>{esc(nombre)}</h3>
          <p>{esc(desc)}</p>
        </a>"""

    pills_html = '<button type="button" class="pill-btn active" data-cat-filter="all">Todas</button>'
    for nombre, slug, _, _ in CATEGORIAS_INFO:
        if slug != "calculadoras":
            pills_html += f'<button type="button" class="pill-btn" data-cat-filter="{esc(slug)}">{esc(nombre)}</button>'

    faqs_portada = [
        ("¿Cómo seleccionamos y analizamos los productos de cada guía?", "Partimos de necesidades reales en España (taller electrónico, estudio de audio, entrenamiento y hogar), comparando tolerancias, repuestos y compatibilidad europea antes de redactar cada tabla."),
        ("¿Por qué no publicamos precios fijos en euros?", "El precio de venta y los descuentos cambian a diario. Enlazamos directamente a la ficha y ofertas actualizadas de cada modelo concreto en Amazon.es para evitar cifras desfasadas."),
        ("¿Cómo se financia Observatorio Técnico?", "A través de publicidad contextual de Google AdSense y enlaces de afiliado de Amazon España (v3digitales-21). Ninguna marca paga por alterar nuestras valoraciones técnicas."),
        ("¿Cada cuánto se actualizan las guías y calculadoras?", "Revisamos periódicamente las especificaciones, retiramos contenido obsoleto y ampliamos las herramientas de cálculo según las consultas recibidas."),
        ("¿Las calculadoras técnicas funcionan sin registro?", "Sí. Todas nuestras calculadoras (AWG a mm², 1RM, autonomía de baterías y SNR de audio) se ejecutan directamente en tu navegador sin enviar datos a terceros."),
        ("¿Cómo puedo comunicar una corrección técnica?", f"Puedes escribir en cualquier momento a {CONTACT_EMAIL} o utilizar el formulario de nuestra página de Contacto."),
    ]
    faq_portada_html = _render_faq_doble_columna(faqs_portada, "Transparencia editorial, metodología de pruebas y funcionamiento del portal.")

    html_portada = f"""<!DOCTYPE html>
<html lang="es">
{_render_head('Observatorio Técnico — Análisis, Comparativas y Calculadoras Técnicas', 'Revista técnica editorial en español con comparativas objetivas de electrónica, home studio, gimnasio, hogar eficiente y calculadoras técnicas.', f'{BASE_URL}/', '.', adsense_client)}
<body>
{_render_navbar('.')}
  <main class="wrap">
    <section class="hero">
      <span class="badge">Revista Técnica Independiente · España</span>
      <h1>Análisis técnicos claros para elegir mejor tu equipamiento</h1>
      <p>Comparativas con modelos reales de electrónica, audio home studio, entrenamiento y eficiencia en el hogar, acompañadas de calculadoras técnicas gratuitas.</p>
      <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:16px;">
        <a href="#catalogo" class="btn-primary">Explorar Guías ({len(nichos_dist)})</a>
        <a href="#calculadoras" class="btn-sec">Calculadoras Técnicas ({len(CALCULADORAS_CATALOGO)})</a>
      </div>
      <div class="article-meta-bar" style="margin-top:0;">
        <span>Actualizado: {FECHA_ACTUALIZACION}</span>
        <span>·</span>
        <span>Sin precios estáticos inventados</span>
      </div>
    </section>

    <section id="areas-tematicas" aria-label="Mapa de áreas temáticas">
      <div class="section-head">
        <div>
          <span class="badge">Mapa de Áreas</span>
          <h2>¿Qué encontrarás en Observatorio Técnico?</h2>
          <p>Elige un bloque temático para ir directo a las guías comparativas de tu interés.</p>
        </div>
      </div>
      <div class="areas-grid">{areas_html}</div>
    </section>

    <section aria-label="Guías destacadas para empezar">
      <div class="section-head">
        <div>
          <span class="badge">Selección Editorial</span>
          <h2>Guías destacadas para empezar</h2>
          <p>Seis comparativas clave por su utilidad práctica en taller, estudio, hogar y entrenamiento.</p>
        </div>
      </div>
      <div class="blog-grid">{tarjetas_destacadas}</div>
    </section>

    <section id="catalogo" aria-label="Catálogo completo de guías">
      <div class="section-head">
        <div>
          <span class="badge">Archivo Completo</span>
          <h2>Catálogo completo de guías (<span id="guides-visible-count">{len(nichos_dist)}</span>)</h2>
          <p>Filtra por categoría o busca un equipo concreto para consultar su tabla comparativa.</p>
        </div>
        <div class="nav-search" style="min-width:240px;">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
          <input type="search" placeholder="Filtrar catálogo..." aria-label="Filtrar catálogo de guías" data-guide-search />
        </div>
      </div>
      <div class="filter-pills" style="margin-bottom:20px;">{pills_html}</div>
      <div class="blog-grid" id="guides-grid">{tarjetas_portada}</div>
      <div id="guides-empty" class="card" style="display:none;text-align:center;margin-top:20px;">
        <p style="margin:0;color:var(--text-muted);">No hay guías que coincidan con tu búsqueda actual.</p>
      </div>
    </section>

    <section id="calculadoras" style="margin-top:48px;">
      <div class="section-head">
        <div>
          <span class="badge">Utilidades Interactivas</span>
          <h2>Calculadoras Técnicas Gratuitas</h2>
          <p>Herramientas rápidas de cálculo para calibre AWG, fuerza 1RM, autonomía de baterías y ganancia SNR.</p>
        </div>
      </div>
      <div class="blog-grid">{"".join(tarjetas_calc)}</div>
    </section>

    {faq_portada_html}
  </main>
{_render_footer('.', tag)}
</body>
</html>"""

    with open(os.path.join(dist_dir, "index.html"), "w", encoding="utf-8") as fd:
        fd.write(html_portada)

    sitemap_items = "\n".join(f"  <url><loc>{u}</loc></url>" for u in urls_sitemap)
    with open(os.path.join(dist_dir, "sitemap.xml"), "w", encoding="utf-8") as fs:
        fs.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sitemap_items}\n</urlset>\n')

    with open(os.path.join(dist_dir, "robots.txt"), "w", encoding="utf-8") as fr:
        fr.write(
            "User-agent: *\nAllow: /\n"
            "Disallow: /.env\nDisallow: /.git/\nDisallow: /.dev/\n"
            f"Sitemap: {BASE_URL}/sitemap.xml\n"
        )


def generar_y_desplegar_nicho(nicho, client_groq=None, desplegar=True, categoria=None):
    nicho_slug = _slugify(nicho)
    cat = _normalizar_categoria(categoria or _inferir_categoria(nicho))
    cfg = _cargar_config_monetizacion()
    datos = GUIAS_CURADAS.get(nicho_slug) or _generar_datos_nicho_groq(nicho, cat, client_groq=client_groq)
    _sincronizar_guia_en_disco(nicho_slug, datos, cfg)
    _regenerar_portada_y_sitemap(SITIOS_DIR)

    return {
        "ok": True,
        "nicho": nicho,
        "slug": nicho_slug,
        "categoria": cat,
        "carpeta": os.path.join(SITIOS_DIR, nicho_slug),
        "paginas": 1 + len(datos.get("productos", [])),
        "url": f"{BASE_URL}/{nicho_slug}/",
        "estado_deploy": "Generado en raíz para GitHub Pages",
    }


def iniciar_scheduler_pasivo(client_groq=None, fn_avisar=None, intervalo_seg=43200):
    global _SCHEDULER_INICIADO
    if _SCHEDULER_INICIADO:
        return False
    _SCHEDULER_INICIADO = True

    def _bucle():
        while True:
            time.sleep(max(3600, int(intervalo_seg)))
            if not PILOTO_SEO_ACTIVO:
                continue
            try:
                for nicho, cat in obtener_nichos_pendientes(cantidad=2, client_groq=client_groq):
                    generar_y_desplegar_nicho(nicho, client_groq=client_groq, desplegar=False, categoria=cat)
            except Exception:
                pass

    threading.Thread(target=_bucle, daemon=True, name="seo-pasivo-12h").start()
    return True


if __name__ == "__main__":
    import sys
    if "--solo-portada" in sys.argv:
        _regenerar_portada_y_sitemap(SITIOS_DIR)
        print(json.dumps({"ok": True, "solo_portada": True}, ensure_ascii=False))
        sys.exit(0)
    groq_client = None
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if api_key:
        try:
            from groq import Groq
            groq_client = Groq(api_key=api_key)
        except Exception:
            pass
    lote = obtener_nichos_pendientes(cantidad=2, client_groq=groq_client)
    res = [generar_y_desplegar_nicho(n, client_groq=groq_client, desplegar=False, categoria=c) for n, c in lote]
    print(json.dumps({"ok": True, "lote": len(res), "nichos": [r["slug"] for r in res]}, ensure_ascii=False))
