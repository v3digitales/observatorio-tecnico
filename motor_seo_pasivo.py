"""
motor_seo_pasivo.py - Red Editorial de Comparativas Amazon Afiliados España (0 EUR).

Cumplimiento estricto Amazon Associates España (tag=v3digitales-21):
- Todos los enlaces usan ?tag=v3digitales-21 y rel="nofollow sponsored noopener".
- Cero precios numéricos estáticos inventados: botones "Ver precio y ofertas en Amazon.es".
- Micro-herramienta interactiva en HTML/JS puro adaptada al nicho (Electrónica, Home Studio, Gimnasio).
- Generación de 2 nichos por ejecución en nube + sitemap.xml y robots.txt actualizados.
"""

import os
import re
import json
import html
import time
import shutil
import threading
import subprocess
import unicodedata
from urllib.parse import quote_plus

JARVIS_DIR = os.path.dirname(os.path.abspath(__file__))
SITIOS_DIR = JARVIS_DIR
CONFIG_PASIVO_PATH = os.path.join(JARVIS_DIR, "config_pasivo.json")
COLA_DINAMICA_PATH = os.path.join(SITIOS_DIR, "cola_nichos_dinamica.json")

_SCHEDULER_INICIADO = False
PILOTO_SEO_ACTIVO = True

COLA_NICHOS_EVERGREEN = [
    # Electrónica y reparación
    ("baterias 9v 6f22 multimetro vc830l", "Electrónica"),
    ("kit destornilladores precision moviles portatiles", "Electrónica"),
    ("estano nucleo resina flux soldadura electronica", "Electrónica"),
    ("malla desoldadora cobre reparacion placas", "Electrónica"),
    # Home Studio económico
    ("interfaz audio usb behringer umc204hd home studio", "Home Studio"),
    ("microfono condensador xlr behringer c1 podcast", "Home Studio"),
    ("monitores estudio 4 pulgadas produccion musical", "Home Studio"),
    ("brazo articulado microfono filtro antipop estudio", "Home Studio"),
    # Gimnasio en casa y calistenia
    ("cinturon lastre calistenia dominadas fondos", "Gimnasio"),
    ("munequeras powerlifting entrenamiento fuerza", "Gimnasio"),
    ("straps levantamiento pesas gimnasio agarre", "Gimnasio"),
    ("pistola masaje mini fascia recuperacion muscular", "Gimnasio"),
    ("bascula precision cocina macros fitia", "Gimnasio"),
]


def _slugify(texto):
    t = unicodedata.normalize("NFKD", (texto or "guia").strip()).encode("ascii", "ignore").decode("ascii")
    s = re.sub(r"[^a-zA-Z0-9]+", "-", t.lower()).strip("-")
    return s[:42] or "guia"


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
        "ADSENSE_CLIENT": os.environ.get("ADSENSE_CLIENT", "").strip() or "ca-pub-0000000000000000",
    }
    if os.path.exists(CONFIG_PASIVO_PATH):
        try:
            with open(CONFIG_PASIVO_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            if data.get("AMAZON_TAG"):
                cfg["AMAZON_TAG"] = data["AMAZON_TAG"].strip()
            if data.get("ADSENSE_CLIENT"):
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
    return "Gimnasio"


def _expandir_cola_con_groq(existentes, client_groq=None):
    if not client_groq:
        return []
    try:
        prompt = (
            "Genera 15 nichos long-tail con alta intención de compra en España para Electrónica, Home Studio o Gimnasio en casa.\n"
            f"Evita duplicar: {', '.join(sorted(existentes)[:25])}.\n"
            "Devuelve SOLO JSON array de objetos con claves: nicho (sin tildes) y categoria (Electrónica|Home Studio|Gimnasio)."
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
            nuevos = [(str(it["nicho"]).strip(), str(it.get("categoria") or _inferir_categoria(it["nicho"])).strip()) for it in items if isinstance(it, dict) and it.get("nicho")]
            if nuevos:
                with open(COLA_DINAMICA_PATH, "w", encoding="utf-8") as f:
                    json.dump(nuevos, f, ensure_ascii=False, indent=2)
                return nuevos
    except Exception:
        pass
    return []


def obtener_nichos_pendientes(cantidad=2, client_groq=None):
    dist_dir = os.path.join(SITIOS_DIR, "dist")
    existentes = set()
    if os.path.isdir(dist_dir):
        existentes = {d for d in os.listdir(dist_dir) if not d.startswith(".") and os.path.isdir(os.path.join(dist_dir, d))}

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
            elegidos.append((nicho, cat))
        if len(elegidos) >= cantidad:
            return elegidos

    if len(elegidos) < cantidad:
        for nicho, cat in _expandir_cola_con_groq(existentes, client_groq=client_groq):
            slug = _slugify(nicho)
            if slug not in existentes and slug not in {_slugify(e[0]) for e in elegidos}:
                elegidos.append((nicho, cat))
            if len(elegidos) >= cantidad:
                break

    while len(elegidos) < cantidad:
        idx = len(existentes) + len(elegidos) + 1
        elegidos.append((f"equipamiento tecnico especializado {idx}", "Electrónica"))
    return elegidos


def siguiente_nicho_pendiente(client_groq=None):
    return obtener_nichos_pendientes(cantidad=1, client_groq=client_groq)[0][0]


def _generar_datos_nicho_groq(nicho, categoria, client_groq=None):
    """Genera comparativa técnica SIN inventar precios numéricos estáticos."""
    fallback = {
        "titulo": f"Guía técnica y comparativa de {nicho} en España",
        "resumen": f"Análisis técnico orientado a compra real sobre {nicho}, comparando materiales, compatibilidad y durabilidad sin precios estáticos.",
        "categoria": categoria,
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
            f"Redacta una comparativa técnica en español de España sobre '{nicho}' (categoría: {categoria}).\n"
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
                return data
    except Exception:
        pass
    return fallback


def _widget_micro_herramienta(categoria):
    """Micro-herramienta interactiva HTML/JS puro sin dependencias externas."""
    if categoria == "Electrónica":
        return """
        <section class="card" style="border-color:#334155;">
          <h2 style="margin-bottom:8px;">Micro-Herramienta: Calculadora de Caída de Tensión y Escala VC830L</h2>
          <p style="font-size:13px;color:#94A3B8;margin-bottom:14px;">Calcula V = I × R y verifica al instante qué escala seleccionar en tu multímetro VC830L.</p>
          <div class="grid-3">
            <label style="font-size:12px;">Corriente I (Amperios)<input id="mh-i" type="number" step="0.01" value="0.5" oninput="calcElec()" class="inp"/></label>
            <label style="font-size:12px;">Resistencia R (Ohmios)<input id="mh-r" type="number" step="0.1" value="10" oninput="calcElec()" class="inp"/></label>
            <label style="font-size:12px;">Tensión esperada<div id="mh-out" class="font-mono" style="padding:10px;background:#0F172A;border-radius:8px;margin-top:4px;color:#38BDF8;font-weight:700;">5.00 V · Escala DCV 20V</div></label>
          </div>
          <script>
            function calcElec(){
              const i=parseFloat(document.getElementById('mh-i').value||0), r=parseFloat(document.getElementById('mh-r').value||0), v=i*r;
              const esc = v<=0.2?'DCV 200mV':v<=2?'DCV 2000mV':v<=20?'DCV 20V':v<=200?'DCV 200V':'DCV 1000V';
              document.getElementById('mh-out').textContent = v.toFixed(2)+' V · Escala '+esc;
            }
          </script>
        </section>"""
    if categoria == "Home Studio":
        return """
        <section class="card" style="border-color:#334155;">
          <h2 style="margin-bottom:8px;">Micro-Herramienta: Selector de Ganancia Phantom +48V y Cableado</h2>
          <p style="font-size:13px;color:#94A3B8;margin-bottom:14px;">Configura tu cadena de audio antes de grabar para evitar clipping o ruido de fondo.</p>
          <div class="grid-2">
            <label style="font-size:12px;">Tipo de micrófono
              <select id="hs-mic" onchange="calcStudio()" class="inp">
                <option value="cond">Condensador XLR (ej. Behringer C-1)</option>
                <option value="din">Dinámico XLR</option>
              </select>
            </label>
            <label style="font-size:12px;">Ajuste recomendado
              <div id="hs-out" class="font-mono" style="padding:10px;background:#0F172A;border-radius:8px;margin-top:4px;color:#34D399;font-weight:700;">Activar +48V · Cable XLR balanceado · Gain 55%</div>
            </label>
          </div>
          <script>
            function calcStudio(){
              const m=document.getElementById('hs-mic').value;
              document.getElementById('hs-out').textContent = m==='cond'
                ? 'Activar +48V · Cable XLR balanceado · Gain 50-60%'
                : 'Desactivar +48V · Cable XLR balanceado · Gain 70-80%';
            }
          </script>
        </section>"""
    return """
    <section class="card" style="border-color:#334155;">
      <h2 style="margin-bottom:8px;">Micro-Herramienta: Calculadora de 1RM y Lastre (Calistenia / PPL)</h2>
      <p style="font-size:13px;color:#94A3B8;margin-bottom:14px;">Estima tu 1RM teórico (fórmula Epley) y tu carga recomendada para series de hipertrofia (75%).</p>
      <div class="grid-3">
        <label style="font-size:12px;">Peso total o lastre (kg)<input id="gym-w" type="number" step="1" value="20" oninput="calcGym()" class="inp"/></label>
        <label style="font-size:12px;">Repeticiones limpias<input id="gym-reps" type="number" min="1" max="20" value="8" oninput="calcGym()" class="inp"/></label>
        <label style="font-size:12px;">Resultado estimado<div id="gym-out" class="font-mono" style="padding:10px;background:#0F172A;border-radius:8px;margin-top:4px;color:#FBBF24;font-weight:700;">1RM: 25.3 kg · Serie 75%: 19.0 kg</div></label>
      </div>
      <script>
        function calcGym(){
          const w=parseFloat(document.getElementById('gym-w').value||0), r=parseFloat(document.getElementById('gym-reps').value||1);
          const rm = r<=1 ? w : w*(1+r/30);
          document.getElementById('gym-out').textContent = '1RM: '+rm.toFixed(1)+' kg · Serie 75%: '+(rm*0.75).toFixed(1)+' kg';
        }
      </script>
    </section>"""


_CSS_DARK = """
<style>
  *, *::before, *::after { box-sizing: border-box; }
  body { margin: 0; background: #0B0F17; color: #F1F5F9; font-family: 'Plus Jakarta Sans', system-ui, sans-serif; line-height: 1.6; }
  a { color: inherit; text-decoration: none; }
  h1, h2, h3 { font-family: 'Plus Jakarta Sans', system-ui, sans-serif; margin-top: 0; color: #FFFFFF; }
  .font-mono { font-family: 'JetBrains Mono', ui-monospace, monospace; }
  .wrap { max-width: 1060px; margin: 0 auto; padding: 24px 20px; }
  .site-header { position: sticky; top: 0; z-index: 30; background: rgba(11,15,23,0.92); backdrop-filter: blur(10px); border-bottom: 1px solid #1E293B; }
  .header-inner { max-width: 1060px; margin: 0 auto; padding: 14px 20px; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; }
  .card { background: #111827; border: 1px solid #1E293B; border-radius: 16px; padding: 22px; margin-bottom: 20px; }
  .grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px; }
  .grid-3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; }
  .inp { width: 100%; margin-top: 6px; padding: 9px 12px; border-radius: 8px; border: 1px solid #334155; background: #0B0F17; color: #F8FAFC; font-size: 14px; }
  .badge { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 11px; font-weight: 700; background: rgba(245,158,11,0.16); color: #FBBF24; border: 1px solid rgba(245,158,11,0.35); }
  .btn-amazon { display: inline-block; padding: 10px 18px; border-radius: 10px; background: #FF9900; color: #0B0F17; font-size: 13px; font-weight: 800; }
  .btn-amazon:hover { background: #E68A00; }
  .btn-sec { display: inline-block; padding: 10px 16px; border-radius: 10px; border: 1px solid #334155; color: #CBD5E1; font-size: 13px; font-weight: 600; }
  .table-wrap { overflow-x: auto; background: #111827; border: 1px solid #1E293B; border-radius: 16px; margin-bottom: 24px; }
  table { width: 100%; border-collapse: collapse; font-size: 14px; text-align: left; }
  th { background: #0F172A; color: #94A3B8; font-size: 12px; text-transform: uppercase; padding: 12px 16px; border-bottom: 1px solid #1E293B; }
  td { padding: 14px 16px; border-bottom: 1px solid #1E293B; color: #E2E8F0; }
  .site-footer { border-top: 1px solid #1E293B; background: #0B0F17; margin-top: 40px; padding: 24px 20px; font-size: 12px; color: #94A3B8; }
</style>
"""


def _url_amazon(query, amazon_tag):
    return f"https://www.amazon.es/s?k={quote_plus(query or '')}&tag={quote_plus(amazon_tag)}"


def _render_pagina_pilar(nicho_slug, datos, amazon_tag, adsense_client):
    esc = html.escape
    productos = datos.get("productos", [])
    widget_html = _widget_micro_herramienta(datos.get("categoria", "Electrónica"))
    filas_tabla = ""
    tarjetas_html = ""

    for p in productos:
        p_slug = _slugify(p.get("nombre", "producto"))
        p_url = f"./{p_slug}.html"
        amz_url = _url_amazon(p.get("busqueda_amazon") or p.get("nombre"), amazon_tag)
        punt = float(p.get("puntuacion", 9.0) or 9.0)
        filas_tabla += f"""
        <tr>
          <td><a href="{esc(p_url)}" style="font-weight:700;text-decoration:underline;">{esc(p.get('nombre', ''))}</a></td>
          <td><span class="badge">{esc(p.get('veredicto', ''))}</span></td>
          <td class="font-mono">{punt:.1f} / 10</td>
          <td>{esc(p.get('gama', 'Recomendado'))}</td>
          <td style="text-align:right;"><a href="{esc(amz_url)}" rel="nofollow sponsored noopener" target="_blank" class="btn-amazon">Ver precio y ofertas en Amazon.es</a></td>
        </tr>"""

        pros_li = "".join(f"<li>+ {esc(x)}</li>" for x in p.get("pros", []))
        contras_li = "".join(f"<li>- {esc(x)}</li>" for x in p.get("contras", []))
        tarjetas_html += f"""
        <article class="card">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap;margin-bottom:10px;">
            <div>
              <span class="badge">{esc(p.get('veredicto', ''))}</span>
              <h3 style="margin-top:8px;margin-bottom:4px;"><a href="{esc(p_url)}">{esc(p.get('nombre', ''))}</a></h3>
            </div>
            <span class="font-mono" style="color:#38BDF8;font-weight:700;">Nota: {punt:.1f} / 10</span>
          </div>
          <p style="font-size:14px;color:#CBD5E1;">{esc(p.get('resumen', ''))}</p>
          <div class="grid-2" style="font-size:13px;margin:14px 0;">
            <div><strong style="color:#34D399;">Pros</strong><ul style="padding-left:16px;margin:6px 0;">{pros_li}</ul></div>
            <div><strong style="color:#FB7185;">Contras</strong><ul style="padding-left:16px;margin:6px 0;">{contras_li}</ul></div>
          </div>
          <div style="display:flex;gap:10px;flex-wrap:wrap;">
            <a href="{esc(amz_url)}" rel="nofollow sponsored noopener" target="_blank" class="btn-amazon">Ver precio y ofertas en Amazon.es</a>
            <a href="{esc(p_url)}" class="btn-sec">Ver ficha técnica</a>
          </div>
        </article>"""

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(datos.get('titulo', nicho_slug))}</title>
  <meta name="description" content="{esc(datos.get('resumen', ''))}" />
  <meta name="google-adsense-account" content="{esc(adsense_client)}" />
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap" rel="stylesheet" />
  {_CSS_DARK}
</head>
<body>
  <header class="site-header">
    <div class="header-inner">
      <a href="../index.html" style="font-weight:800;font-size:18px;">Observatorio Técnico</a>
      <a href="../index.html" class="btn-sec">Todas las guías</a>
    </div>
  </header>
  <main class="wrap">
    <div style="font-size:12px;color:#94A3B8;margin-bottom:14px;"><a href="../index.html">Inicio</a> / {esc(datos.get('categoria', 'Guía'))}</div>
    <h1 style="font-size:32px;margin-bottom:10px;">{esc(datos.get('titulo', ''))}</h1>
    <p style="color:#94A3B8;margin-bottom:24px;">{esc(datos.get('resumen', ''))}</p>
    {widget_html}
    <div class="table-wrap">
      <table>
        <thead><tr><th>Modelo</th><th>Veredicto</th><th>Puntuación</th><th>Gama</th><th style="text-align:right;">Disponibilidad</th></tr></thead>
        <tbody>{filas_tabla}</tbody>
      </table>
    </div>
    {tarjetas_html}
  </main>
  <footer class="site-footer">
    <div class="wrap" style="padding:0;">En calidad de Afiliado de Amazon, obtengo ingresos por las compras adscritas que cumplen los requisitos aplicables (tag: {esc(amazon_tag)}). Contacto comercial: v3digitales@gmail.com</div>
  </footer>
</body>
</html>"""


def _render_pagina_producto(p, nicho_titulo, datos, otros_productos, amazon_tag, adsense_client):
    esc = html.escape
    amz_url = _url_amazon(p.get("busqueda_amazon") or p.get("nombre"), amazon_tag)
    punt = float(p.get("puntuacion", 9.0) or 9.0)
    specs_rows = "".join(f"<tr><td style='color:#94A3B8;font-weight:600;'>{esc(k)}</td><td class='font-mono'>{esc(str(v))}</td></tr>" for k, v in (p.get("specs") or {}).items())
    otros_links = "".join(f"<a href='./{esc(_slugify(op.get('nombre', 'prod')))}.html' class='card' style='margin-bottom:0;display:block;font-weight:700;'>{esc(op.get('nombre', ''))}</a>" for op in otros_productos)

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(p.get('nombre', ''))} — Análisis Técnico</title>
  <meta name="google-adsense-account" content="{esc(adsense_client)}" />
  {_CSS_DARK}
</head>
<body>
  <header class="site-header">
    <div class="header-inner">
      <a href="../index.html" style="font-weight:800;font-size:18px;">Observatorio Técnico</a>
      <a href="./index.html" class="btn-sec">Volver a la comparativa</a>
    </div>
  </header>
  <main class="wrap">
    <div style="font-size:12px;color:#94A3B8;margin-bottom:14px;"><a href="../index.html">Inicio</a> / <a href="./index.html">{esc(nicho_titulo)}</a> / {esc(p.get('nombre', ''))}</div>
    <section class="card">
      <span class="badge">{esc(p.get('veredicto', ''))}</span>
      <h1 style="margin-top:10px;margin-bottom:8px;">{esc(p.get('nombre', ''))}</h1>
      <p style="color:#CBD5E1;">{esc(p.get('resumen', ''))}</p>
      <p class="font-mono" style="color:#38BDF8;font-weight:700;">Valoración técnica: {punt:.1f} / 10</p>
      <a href="{esc(amz_url)}" rel="nofollow sponsored noopener" target="_blank" class="btn-amazon">Ver precio y ofertas en Amazon.es</a>
    </section>
    <div class="table-wrap"><table><tbody>{specs_rows}</tbody></table></div>
    <div class="grid-3">{otros_links}</div>
  </main>
  <footer class="site-footer">
    <div class="wrap" style="padding:0;">En calidad de Afiliado de Amazon, obtengo ingresos por las compras adscritas que cumplen los requisitos aplicables (tag: {esc(amazon_tag)}). Contacto comercial: v3digitales@gmail.com</div>
  </footer>
</body>
</html>"""


CALCULADORAS_CATALOGO = [
    {
        "slug": "calculadora-awg-mm2-amperaje",
        "titulo": "Calculadora de Calibre AWG a mm² y Amperaje Máximo",
        "categoria": "Electrónica",
        "desc": "Convierte calibres AWG a sección en mm² y estima el amperaje seguro en cobre.",
        "herramientas": [
            ("Crimpadora de terminales y punteras", "crimpadora terminales cable electronica"),
            ("Pelacables automático de precisión", "pelacables automatico precision"),
            ("Multímetro digital VC830L", "multimetro digital vc830l"),
        ],
        "html_widget": """
        <div class="card">
          <h2>Conversor AWG a mm² y Corriente Máxima</h2>
          <label style="font-size:13px;">Selecciona calibre AWG:
            <select id="awg-sel" onchange="calcAWG()" class="inp">
              <option value="24">24 AWG</option><option value="22">22 AWG</option><option value="20">20 AWG</option>
              <option value="18" selected>18 AWG</option><option value="16">16 AWG</option><option value="14">14 AWG</option>
              <option value="12">12 AWG</option><option value="10">10 AWG</option>
            </select>
          </label>
          <div id="awg-out" class="font-mono" style="margin-top:14px;padding:12px;background:#0B0F17;border-radius:8px;color:#38BDF8;font-weight:700;">Sección: 0.82 mm² · Amperaje máx. chasis: 16 A</div>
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
        "titulo": "Calculadora de Fuerza 1RM y Reparto de Discos en Barra Olímpica",
        "categoria": "Gimnasio",
        "desc": "Calcula tu repetición máxima y los discos exactos por cada lado en barra de 20 kg.",
        "herramientas": [
            ("Cinturón de palanca Powerlifting", "cinturon palanca powerlifting"),
            ("Straps de levantamiento acolchados", "straps levantamiento pesas"),
            ("Muñequeras rígidas de fuerza", "munequeras powerlifting"),
        ],
        "html_widget": """
        <div class="card">
          <h2>1RM y Discos por Lado (Barra 20 kg)</h2>
          <div class="grid-2">
            <label style="font-size:13px;">Peso levantado (kg)<input id="rm-w" type="number" value="100" oninput="calcRM()" class="inp"/></label>
            <label style="font-size:13px;">Repeticiones<input id="rm-r" type="number" value="5" min="1" max="20" oninput="calcRM()" class="inp"/></label>
          </div>
          <div id="rm-out" class="font-mono" style="margin-top:14px;padding:12px;background:#0B0F17;border-radius:8px;color:#FBBF24;font-weight:700;">1RM: 116.7 kg · Discos/lado para 100 kg: 20 + 20 kg</div>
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
        "titulo": "Calculadora de Autonomía de Baterías mAh / Wh y Consumo en Vatios",
        "categoria": "Electrónica",
        "desc": "Calcula los Wh reales y las horas de duración según el consumo de tu proyecto o equipo.",
        "herramientas": [
            ("Baterías 9V y pilas recargables 18650", "bateria 18650 recargable cargador"),
            ("Cargador inteligente de baterías Li-Ion", "cargador baterias li-ion 18650"),
            ("Tester comprobador de capacidad USB/baterías", "tester capacidad baterias"),
        ],
        "html_widget": """
        <div class="card">
          <h2>Autonomía Real en Horas y Vatios-Hora</h2>
          <div class="grid-3">
            <label style="font-size:13px;">Capacidad (mAh)<input id="bat-mah" type="number" value="3000" oninput="calcBat()" class="inp"/></label>
            <label style="font-size:13px;">Voltaje nominal (V)<input id="bat-v" type="number" step="0.1" value="3.7" oninput="calcBat()" class="inp"/></label>
            <label style="font-size:13px;">Consumo carga (W)<input id="bat-w" type="number" step="0.1" value="2.5" oninput="calcBat()" class="inp"/></label>
          </div>
          <div id="bat-out" class="font-mono" style="margin-top:14px;padding:12px;background:#0B0F17;border-radius:8px;color:#34D399;font-weight:700;">Energía: 11.10 Wh · Autonomía aprox.: 4.44 h</div>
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
        "titulo": "Calculadora de Ganancia y Relación Señal/Ruido (SNR) para Home Studio",
        "categoria": "Home Studio",
        "desc": "Estima el margen dinámico y ajuste de ganancia para micrófonos de condensador e interfaces USB.",
        "herramientas": [
            ("Interfaz USB Behringer UMC204HD", "Behringer UMC204HD interfaz audio usb"),
            ("Cable XLR balanceado profesional", "cable xlr balanceado microfono"),
            ("Filtro antipop de doble malla", "filtro antipop estudio microfono"),
        ],
        "html_widget": """
        <div class="card">
          <h2>Estimador de Ganancia y SNR</h2>
          <div class="grid-2">
            <label style="font-size:13px;">Nivel de señal deseada (dBFS)<input id="sn-sig" type="number" value="-12" oninput="calcSNR()" class="inp"/></label>
            <label style="font-size:13px;">Piso de ruido interfaz (dBFS)<input id="sn-noise" type="number" value="-78" oninput="calcSNR()" class="inp"/></label>
          </div>
          <div id="sn-out" class="font-mono" style="margin-top:14px;padding:12px;background:#0B0F17;border-radius:8px;color:#38BDF8;font-weight:700;">SNR efectiva: 66.0 dB · Margen limpio para voz</div>
        </div>
        <script>
          function calcSNR(){
            const s=parseFloat(document.getElementById('sn-sig').value||-12), n=parseFloat(document.getElementById('sn-noise').value||-78);
            const snr=s-n;
            document.getElementById('sn-out').textContent='SNR efectiva: '+snr.toFixed(1)+' dB · '+(snr>=60?'Margen limpio para voz':'Sube ganancia o acerca el micro');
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

    for c in CALCULADORAS_CATALOGO:
        links_herr = "".join(
            f"<a href='{esc(_url_amazon(q, tag))}' rel='nofollow sponsored noopener' target='_blank' class='btn-amazon' style='margin-right:8px;margin-bottom:8px;'>{esc(nom)}</a>"
            for nom, q in c["herramientas"]
        )
        page_html = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="UTF-8"/><meta name="viewport" content="width=device-width,initial-scale=1.0"/>
<title>{esc(c['titulo'])}</title>{_CSS_DARK}</head>
<body>
  <header class="site-header"><div class="header-inner">
    <a href="../index.html" style="font-weight:800;font-size:18px;">Observatorio Técnico</a>
    <a href="../index.html" class="btn-sec">Volver al directorio</a>
  </div></header>
  <main class="wrap">
    <span class="badge">{esc(c['categoria'])} · Calculadora</span>
    <h1 style="margin-top:10px;margin-bottom:8px;">{esc(c['titulo'])}</h1>
    <p style="color:#94A3B8;margin-bottom:20px;">{esc(c['desc'])}</p>
    {c['html_widget']}
    <section class="card">
      <h2 style="font-size:18px;margin-bottom:10px;">Herramientas recomendadas en Amazon.es</h2>
      <div style="display:flex;flex-wrap:wrap;">{links_herr}</div>
    </section>
  </main>
  <footer class="site-footer"><div class="wrap" style="padding:0;">En calidad de Afiliado de Amazon, obtengo ingresos por las compras adscritas que cumplen los requisitos aplicables (tag: {esc(tag)}). Contacto comercial: v3digitales@gmail.com</div></footer>
</body></html>"""
        with open(os.path.join(calc_dir, f"{c['slug']}.html"), "w", encoding="utf-8") as fc:
            fc.write(page_html)
        url_calc = f"{base_url}/calculadoras/{c['slug']}.html"
        urls_sitemap.append(url_calc)
        lista_json.append({"titulo": c["titulo"], "url": url_calc, "categoria": c["categoria"]})
        tarjetas_portada_extra.append(
            f"<a href='./calculadoras/{esc(c['slug'])}.html' class='card' style='margin-bottom:0;display:block;border-color:#334155;'>"
            f"<span class='badge'>{esc(c['categoria'])} · Calculadora</span>"
            f"<h3 style='margin-top:10px;font-size:17px;'>{esc(c['titulo'])}</h3>"
            f"<span style='font-size:12px;color:#34D399;'>Abrir herramienta →</span></a>"
        )
    return lista_json


def _regenerar_portada_y_sitemap(dist_dir):
    base_url = "https://v3digitales.github.io/observatorio-tecnico"
    cfg = _cargar_config_monetizacion()
    nichos_dist = sorted(
        d for d in os.listdir(dist_dir)
        if not d.startswith(".") and d not in ("calculadoras", "__pycache__") and os.path.isdir(os.path.join(dist_dir, d))
    )
    urls_sitemap = [f"{base_url}/"]
    sitemap_json = []
    tarjetas_portada = ""
    total_productos = 0

    for d in nichos_dist:
        nicho_path = os.path.join(dist_dir, d)
        meta_path = os.path.join(nicho_path, "meta.json")
        titulo = d.replace("-", " ").title()
        cat = _inferir_categoria(titulo)
        num_prods = 0
        if os.path.exists(meta_path):
            try:
                meta = json.load(open(meta_path, encoding="utf-8"))
                titulo = meta.get("titulo") or titulo
                cat = meta.get("categoria") or cat
                num_prods = int(meta.get("productos", 0) or 0)
            except Exception:
                pass
        if num_prods == 0:
            num_prods = len([f for f in os.listdir(nicho_path) if f.endswith(".html") and f != "index.html"])
        total_productos += num_prods
        url_guia = f"{base_url}/{d}/"
        urls_sitemap.append(url_guia)
        sitemap_json.append({"titulo": titulo, "url": url_guia, "categoria": cat})
        for fn in sorted(os.listdir(nicho_path)):
            if fn.endswith(".html") and fn != "index.html":
                urls_sitemap.append(f"{base_url}/{d}/{fn}")

        tarjetas_portada += f"""
        <a href="./{html.escape(d)}/" class="card" style="margin-bottom:0;display:block;">
          <span class="badge">{html.escape(cat)}</span>
          <h3 style="margin-top:10px;font-size:17px;">{html.escape(titulo)}</h3>
          <span style="font-size:12px;color:#38BDF8;">Abrir guía ({num_prods} modelos) →</span>
        </a>"""

    tarjetas_calc = []
    sitemap_json.extend(_generar_calculadoras_y_json(dist_dir, cfg, base_url, urls_sitemap, tarjetas_calc))
    tarjetas_portada += "".join(tarjetas_calc)

    with open(os.path.join(dist_dir, "sitemap_urls.json"), "w", encoding="utf-8") as fj:
        json.dump(sitemap_json, fj, ensure_ascii=False, indent=2)

    html_portada = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Observatorio Técnico — Comparativas Amazon España</title>
  {_CSS_DARK}
</head>
<body>
  <header class="site-header">
    <div class="header-inner">
      <span style="font-weight:800;font-size:20px;">Observatorio Técnico</span>
      <span class="font-mono" style="font-size:12px;color:#94A3B8;">{len(nichos_dist)} guías · {total_productos} productos</span>
    </div>
  </header>
  <main class="wrap">
    <div class="grid-3">{tarjetas_portada}</div>
  </main>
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
            f"Sitemap: {base_url}/sitemap.xml\n"
        )


def generar_y_desplegar_nicho(nicho, client_groq=None, desplegar=True, categoria=None):
    nicho_slug = _slugify(nicho)
    cat = categoria or _inferir_categoria(nicho)
    carpeta = os.path.join(SITIOS_DIR, nicho_slug)
    os.makedirs(carpeta, exist_ok=True)
    cfg = _cargar_config_monetizacion()
    datos = _generar_datos_nicho_groq(nicho, cat, client_groq=client_groq)
    productos = datos.get("productos", [])

    with open(os.path.join(carpeta, "index.html"), "w", encoding="utf-8") as f:
        f.write(_render_pagina_pilar(nicho_slug, datos, cfg["AMAZON_TAG"], cfg["ADSENSE_CLIENT"]))
    for i, p in enumerate(productos):
        p_slug = _slugify(p.get("nombre", f"producto-{i+1}"))
        otros = [op for j, op in enumerate(productos) if j != i][:3]
        with open(os.path.join(carpeta, f"{p_slug}.html"), "w", encoding="utf-8") as fp:
            fp.write(_render_pagina_producto(p, datos.get("titulo", nicho), datos, otros, cfg["AMAZON_TAG"], cfg["ADSENSE_CLIENT"]))
    with open(os.path.join(carpeta, "meta.json"), "w", encoding="utf-8") as fm:
        json.dump({"titulo": datos.get("titulo", nicho), "categoria": cat, "productos": len(productos)}, fm, ensure_ascii=False)

    _regenerar_portada_y_sitemap(SITIOS_DIR)

    return {
        "ok": True,
        "nicho": nicho,
        "slug": nicho_slug,
        "categoria": cat,
        "carpeta": carpeta,
        "paginas": 1 + len(productos),
        "url": f"https://v3digitales.github.io/observatorio-tecnico/{nicho_slug}/",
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
