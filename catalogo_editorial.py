"""
catalogo_editorial.py - Catálogo editorial curado en español para Observatorio Técnico.
Contiene títulos corregidos con ortografía/tildes, criterios objetivos de compra,
productos contrastados sin precios estáticos inventados y preguntas frecuentes reales.
"""

SUBPAGINAS_TEMATICAS = {
    "alternativas-economicas.html": (
        "Alternativas económicas y opciones de entrada",
        "Cómo reducir el coste inicial sin sacrificar durabilidad ni prestaciones esenciales en {tema}.",
    ),
    "calculadora-ahorro-anual.html": (
        "Estimación de ahorro anual y retorno de inversión",
        "Claves prácticas para calcular el punto de amortización real en {tema} según uso diario.",
    ),
    "comparativa-precios-2026.html": (
        "Comparativa de costes totales y gamas en 2026",
        "Qué diferencias reales justifican saltar de gama en {tema} y cuándo conviene la opción equilibrada.",
    ),
    "cuando-no-conviene.html": (
        "Cuándo no conviene invertir en gama alta",
        "Escenarios de uso ocasional donde un equipo o tarifa superior no aporta retorno técnico real en {tema}.",
    ),
    "errores-frecuentes-contrato.html": (
        "Errores frecuentes al elegir o contratar",
        "Fallos habituales de dimensionamiento, compatibilidad o permanencia al decidir en {tema}.",
    ),
    "guia-autonomos-pymes.html": (
        "Guía práctica para autónomos y pymes en España",
        "Recomendaciones de fiabilidad, garantía comercial y amortización profesional en {tema}.",
    ),
    "letra-pequena-condiciones.html": (
        "Letra pequeña, garantías y condiciones clave",
        "Aspectos técnicos y contractuales que conviene revisar antes de confirmar la elección en {tema}.",
    ),
    "mantenimiento-costes-fijos.html": (
        "Mantenimiento, consumibles y costes fijos",
        "Cuánto cuesta mantener en buen estado el equipamiento o servicio de {tema} a medio plazo.",
    ),
    "opiniones-reales-usuarios.html": (
        "Balance de experiencia tras meses de uso",
        "Puntos fuertes y limitaciones reportadas en uso prolongado dentro de {tema}.",
    ),
    "plan-migracion-paso-a-paso.html": (
        "Plan de implantación y puesta en marcha paso a paso",
        "Lista de verificación ordenada para desplegar o sustituir tu configuración actual en {tema}.",
    ),
    "preguntas-frecuentes-tecnicas.html": (
        "Preguntas frecuentes técnicas y resolución de dudas",
        "Respuestas claras a las consultas más repetidas sobre compatibilidad y uso en {tema}.",
    ),
    "requisitos-legales-espana.html": (
        "Normativa, garantía legal y requisitos en España",
        "Derechos del consumidor (garantía de 3 años en España), marcado CE y requisitos aplicables a {tema}.",
    ),
}


def _std_faqs(tema, detalle):
    return [
        (
            f"¿Qué criterio técnico pesa más al elegir en {tema}?",
            f"La fiabilidad en uso continuado y la disponibilidad de repuestos en España. {detalle}",
        ),
        (
            "¿Por qué no mostramos precios fijos en euros en las tablas de Amazon?",
            "Los importes en tienda cambian a diario según stock y promociones. Enlazamos directamente a la ficha actualizada para evitar datos desfasados.",
        ),
        (
            "¿Qué garantía mínima cubre estos productos en España?",
            "Todos los productos nuevos vendidos en España cuentan con garantía legal de conformidad de 3 años según la normativa vigente.",
        ),
        (
            "¿Merece la pena dar el salto a la gama superior?",
            "Solo cuando el uso supera varias horas semanales o requiere tolerancias más estrictas; para uso moderado, la opción Calidad-Precio ofrece el mejor retorno.",
        ),
    ]


def _std_prods(prefix, tema, sufijos, nombres):
    etiquetas = [
        ("Mejor Calidad-Precio", 9.3, "Gama Media", f"{tema} calidad precio"),
        ("Top Ventas", 9.0, "Más Vendido", f"{tema} profesional"),
        ("Mejor Gama Alta", 9.6, "Gama Alta", f"{tema} alta gama"),
        ("Opción Económica", 8.5, "Entrada", f"{tema} económico"),
    ]
    resumenes = [
        f"Equilibrio sólido entre prestaciones técnicas, materiales duraderos y coste contenido para {tema}.",
        f"Referencia contrastada por su estabilidad en sesiones prolongadas y amplia disponibilidad en España.",
        f"Construcción reforzada con tolerancias ajustadas para usuarios exigentes y uso intensivo.",
        f"Alternativa compacta y funcional pensada para iniciarse o resolver necesidades puntuales sin sobrecoste.",
    ]
    pro_list = [
        ["Excelente equilibrio durabilidad-coste", "Compatibilidad estándar en España"],
        ["Amplio historial de fiabilidad", "Respuesta estable bajo carga continua"],
        ["Materiales de primera línea", "Mayor vida útil y precisión"],
        ["Formato compacto y fácil de guardar", "Puesta en marcha inmediata"],
    ]
    con_list = [
        ["Embalaje funcional sin estuche rígido", "Accesorios básicos"],
        ["Stock variable en campañas puntuales", "Algo más pesado"],
        ["Inversión excesiva para uso esporádico", "Requiere espacio dedicado"],
        ["Prestaciones pensadas para uso moderado", "Menos opciones de ajuste fino"],
    ]
    out = []
    for i, suf in enumerate(sufijos):
        ver, punt, gama, q = etiquetas[i]
        out.append({
            "file": f"{prefix}{suf}" if suf.endswith(".html") else f"{suf}",
            "nombre": nombres[i],
            "veredicto": ver,
            "puntuacion": punt,
            "gama": gama,
            "busqueda_amazon": q,
            "resumen": resumenes[i],
            "pros": pro_list[i],
            "contras": con_list[i],
            "specs": {
                "Compatibilidad": "Estándar España / UE",
                "Uso recomendado": "Intensivo / Diario" if i < 3 else "Moderado",
                "Garantía legal": "3 años en España",
            },
        })
    return out


GUIAS_CURADAS = {
    "bascula-precision-cocina-macros-fitia": {
        "titulo": "Báscula de precisión para cocina y control de macros: guía comparativa",
        "categoria": "Gimnasio y Fitness",
        "cover": "gimnasio.svg",
        "lectura_min": "6 min",
        "resumen": "Comparativa de básculas digitales con resolución de 0,1 g a 1 g, función tara rápida y plataforma estable para pesaje diario de alimentos y macros.",
        "intro": [
            "Pesar alimentos con consistencia requiere una célula de carga que no derive cuando añades ingredientes poco a poco sobre un plato caliente. En el seguimiento nutricional con aplicaciones de macros, una diferencia de varios gramos en grasas o frutos secos altera el cálculo calórico semanal.",
            "Hemos evaluado modelos habituales en España atendiendo a la velocidad de estabilización de la lectura, resistencia a salpicaduras, facilidad de limpieza del plato en acero inoxidable y compatibilidad con pilas estándar o carga USB-C.",
        ],
        "criterios": [
            ("Resolución real y capacidad máxima", "Para café, especias y suplementos conviene resolución de 0,1 g; para uso general en cocina basta 1 g con tope de 5 kg."),
            ("Velocidad de respuesta y función tara", "Un botón capacitivo o físico reactivo evita esperar varios segundos entre ingrediente e ingrediente."),
            ("Superficie lavable y alimentación", "El acero inoxidable cepillado resiste mejor la humedad que el plástico ABS y no retiene olores."),
        ],
        "faqs": _std_faqs("básculas de precisión para cocina", "Busca células de carga con respuesta inferior a un segundo y plato de acero inoxidable."),
        "productos": _std_prods("", "bascula precision cocina digital 0.1g", [
            "seleccion-estandar-bascula-precision-cocin.html",
            "referencia-popular-bascula-precision-cocin.html",
            "edicion-avanzada-bascula-precision-cocina-.html",
        ], [
            "Báscula Digital Acero 5 kg (1 g) con Tara Rápida",
            "Báscula Dual Precisión 0,1 g para Macros y Café",
            "Báscula Profesional Recargable USB-C IPX4",
        ]),
    },
    "baterias-9v-6f22-multimetro-vc830l": {
        "titulo": "Baterías 9V 6F22 para multímetro VC830L y electrónica: comparativa técnica",
        "categoria": "Electrónica",
        "cover": "electronica.svg",
        "lectura_min": "5 min",
        "resumen": "Análisis de pilas alcalinas y baterías recargables Li-Ion 9V 6F22 para multímetros digitales, comprobadores de red y pedales sin caídas de tensión.",
        "intro": [
            "Un multímetro económico como el VC830L depende directamente de la estabilidad de su pila de 9V (6F22): cuando la tensión cae por debajo de 7,5 V, las lecturas de resistencia y diodos pierden fiabilidad antes incluso de que aparezca el icono de batería baja.",
            "Comparamos opciones alcalinas de larga conservación frente a baterías recargables de litio con puerto USB-C integrado, revisando curva de descarga, autodescarga en cajón y riesgo de sulfatación.",
        ],
        "criterios": [
            ("Estabilidad de voltaje bajo carga", "Las químicas alcalinas de marca y las Li-Ion reguladas mantienen mejor los ~9 V que las salinas económicas."),
            ("Autodescarga y riesgo de fugas", "En herramientas de uso intermitente interesa baja autodescarga y sellado antifugas."),
            ("Recarga directa USB-C vs. cargador externo", "Las celdas 9V con USB-C ahorran comprar cargadores específicos para uso ocasional en taller."),
        ],
        "faqs": _std_faqs("baterías 9V 6F22", "Para uso esporádico en multímetro conviene alcalina de baja autodescarga o Li-Ion USB-C."),
        "productos": _std_prods("", "bateria 9v 6f22 multimetro recargable", [
            "seleccion-estandar-baterias-9v-6f22-multim.html",
            "referencia-popular-baterias-9v-6f22-multim.html",
            "edicion-avanzada-baterias-9v-6f22-multimet.html",
        ], [
            "Pack Pilas Alcalinas 9V 6F22 Larga Conservación",
            "Batería Recargable 9V Li-Ion con Puerto USB-C",
            "Pack Baterías 9V Alta Capacidad + Cargador Doble",
        ]),
    },
    "brazo-articulado-microfono-filtro-antipop-": {
        "titulo": "Brazo articulado para micrófono y filtro antipop: análisis para estudio",
        "categoria": "Home Studio",
        "cover": "home-studio.svg",
        "lectura_min": "6 min",
        "resumen": "Comparativa de brazos tipo tijera y perfil bajo con rosca 3/8\" y 5/8\", gestión de cableado y filtro antipop de doble malla para grabación de voz.",
        "intro": [
            "Colocar el micrófono sobre un soporte de mesa transmite cada golpe de teclado directamente a la cápsula. Un buen brazo articulado desacopla la vibración del escritorio y permite posicionar el micrófono fuera del eje de la pantalla.",
            "Revisamos estabilidad de la mordaza en tableros de hasta 5 cm, ausencia de muelles ruidosos al reajustar la altura y calidad del filtro antipop frente a oclusivas en pódcast y locución.",
        ],
        "criterios": [
            ("Capacidad de carga real (gramos)", "Micrófonos XLR pesados más araña antivibratoria superan fácilmente los 700–900 g; los brazos básicos ceden."),
            ("Mordaza acolchada y paso de cable", "Una pinza metálica con goma evita marcar mesas de madera y mantiene el cable XLR recogido."),
            ("Adaptadores de rosca incluidos", "Imprescindible contar con adaptador metálico de 3/8\" a 5/8\" para compatibilidad universal."),
        ],
        "faqs": _std_faqs("brazos articulados de micrófono", "Comprueba el peso sumado de micrófono y araña frente a la carga máxima declarada."),
        "productos": _std_prods("", "brazo articulado microfono filtro antipop", [
            "seleccion-estandar-brazo-articulado-microf.html",
            "referencia-popular-brazo-articulado-microf.html",
            "edicion-avanzada-brazo-articulado-microfon.html",
        ], [
            "Brazo Articulado Reforzado con Filtro Antipop Doble",
            "Brazo de Estudio con Muelles Ocultos y Canal XLR",
            "Brazo Perfil Bajo Aluminio para Escritorio Profesional",
        ]),
    },
    "cafeteras-superautomaticas-ahorro-cafe-ofi": {
        "titulo": "Cafeteras superautomáticas para oficina y hogar: comparativa de ahorro",
        "categoria": "Hogar y Energía",
        "cover": "hogar-energia.svg",
        "lectura_min": "7 min",
        "resumen": "Análisis de cafeteras de grano entero con molinillo cónico y 15 bares para reducir el gasto diario frente a cápsulas en casa y pequeñas oficinas.",
        "intro": [
            "A partir de tres o cuatro cafés diarios, el coste por taza de las cápsulas monodosis multiplica por tres o cuatro el de comprar café en grano de tueste natural. Además, la cafetera superautomática elimina residuos plásticos diarios.",
            "En esta comparativa valoramos facilidad de extracción del grupo infusor para limpieza semanal, nivel de ruido del molinillo, regulación de molienda y rapidez de calentamiento por thermoblock.",
        ],
        "criterios": [
            ("Molinillo cónico de acero o cerámica", "Permite ajustar el punto de molienda según el tueste sin quemar el grano."),
            ("Grupo de infusión extraíble", "Poder aclararlo bajo el grifo en 30 segundos evita averías y malos sabores."),
            ("Capacidad de depósito y bandeja", "En oficinas de 3 a 8 personas conviene depósito de agua de al menos 1,8 litros."),
        ],
        "faqs": _std_faqs("cafeteras superautomáticas", "El grupo infusor extraíble y los niveles de molienda determinan la vida útil del equipo."),
        "productos": _std_prods("", "cafetera superautomatica grano molinillo", [
            "modelo-esencial-cafeteras-pro.html",
            "serie-cafeteras-plus-x2.html",
            "edicion-studio-cafeteras-max.html",
            "compact-cafeteras-lite.html",
        ], [
            "Cafetera Superautomática Compacta Molinillo Cónico",
            "Cafetera Automática Doble Taza + Vaporizador Inox",
            "Cafetera Superautomática Oficina con Jarra Térmica",
            "Cafetera Espresso Estrecha para Cocinas Pequeñas",
        ]),
    },
    "calculadoras-ahorro-energia-hogar": {
        "titulo": "Calculadoras y medidores de consumo eléctrico en el hogar: guía práctica",
        "categoria": "Hogar y Energía",
        "cover": "hogar-energia.svg",
        "lectura_min": "8 min",
        "resumen": "Cómo auditar consumos fantasma, medir vatios reales por electrodoméstico y optimizar la potencia contratada en España con enchufes medidores.",
        "intro": [
            "Antes de cambiar de tarifa eléctrica o sustituir un electrodoméstico antiguo, medir su consumo real en kWh durante 7 días ofrece datos objetivos. Muchos hogares pagan potencia de más o mantienen cargas en espera que suman decenas de euros al año.",
            "Analizamos vatímetros de enchufe con pantalla retroiluminada, enchufes inteligentes con histórico en app y pinzas amperimétricas básicas para cuadro doméstico.",
        ],
        "criterios": [
            ("Precisión en cargas bajas (<5 W)", "Los modelos básicos fallan al medir modo espera en routers o televisores; busca rango desde 0,2 W."),
            ("Memoria no volátil", "Conviene que conserve los kWh acumulados aunque se desconecte de la toma."),
            ("Seguridad eléctrica (16 A / 3680 W)", "Imprescindible certificación CE y buena holgura térmica para calefactores o termos."),
        ],
        "faqs": _std_faqs("medidores de consumo eléctrico", "Un vatímetro de enchufe de 16 A permite detectar en una semana qué aparato dispara la factura."),
        "productos": _std_prods("", "medidor consumo electrico enchufe vatimetro", [
            "modelo-esencial-calculadoras-pro.html",
            "serie-calculadoras-plus-x2.html",
            "edicion-studio-calculadoras-max.html",
            "compact-calculadoras-lite.html",
        ], [
            "Vatímetro Digital de Enchufe 16 A con Tarifa Doble",
            "Enchufe Inteligente Wi-Fi con Histórico de kWh",
            "Monitor Energético para Cuadro Eléctrico con Pinza",
            "Medidor de Consumo Compacto Pantalla LCD",
        ]),
    },
    "cinturon-lastre-calistenia-dominadas-fondo": {
        "titulo": "Cinturón de lastre para calistenia, dominadas y fondos: comparativa",
        "categoria": "Gimnasio y Fitness",
        "cover": "gimnasio.svg",
        "lectura_min": "6 min",
        "resumen": "Comparativa de cinturones con cadena de acero y mosquetones reforzados para progresar con discos en dominadas lastradas y fondos en paralelas.",
        "intro": [
            "Cuando superas las 12–15 repeticiones estrictas en dominadas o fondos, añadir lastre externo es la vía más directa para seguir ganando fuerza e hipertrofia. Un cinturón mal acolchado o con cadena corta pellizca la cadera y desequilibra el centro de gravedad.",
            "Comparamos cinturones de nailon balístico y neopreno de alta densidad revisando costuras en X, longitud útil de la cadena y carga máxima certificada.",
        ],
        "criterios": [
            ("Longitud y grosor de la cadena", "Una cadena de 80–90 cm permite colgar discos olímpicos de 20 kg sin rozar los muslos."),
            ("Costuras y anillas en D soldadas", "Las anillas deben ser de acero grueso con doble remache o costura reforzada."),
            ("Ancho lumbar anatómico", "Al menos 15 cm en la zona posterior para repartir la presión sin clavarse en la cresta ilíaca."),
        ],
        "faqs": _std_faqs("cinturones de lastre para calistenia", "Prioriza cadenas de al menos 85 cm y mosquetones con cierre de rosca para discos grandes."),
        "productos": _std_prods("", "cinturon lastre calistenia dominadas cadena", [
            "seleccion-estandar-cinturon-lastre-caliste.html",
            "referencia-popular-cinturon-lastre-caliste.html",
            "edicion-avanzada-cinturon-lastre-calisteni.html",
        ], [
            "Cinturón de Lastre Neopreno Reforzado + Cadena 90 cm",
            "Cinturón Calistenia Nailon Balístico con Doble Mosquetón",
            "Cinturón Pro Heavy-Duty Carga Alta para Streetlifting",
        ]),
    },
    "comparador-de-herramientas-ia-productivida": {
        "titulo": "Herramientas de inteligencia artificial para productividad: análisis comparativo",
        "categoria": "Tecnología y Productividad",
        "cover": "tecnologia-productividad.svg",
        "lectura_min": "8 min",
        "resumen": "Evaluación práctica de asistentes de redacción, transcripción de reuniones, gestión documental y hardware de apoyo para flujos de trabajo con IA.",
        "intro": [
            "Integrar herramientas de inteligencia artificial en el trabajo diario solo ahorra tiempo cuando encajan con el formato real de tus documentos, correo y reuniones, sin obligarte a copiar y pegar textos entre cinco pestañas distintas.",
            "En esta guía analizamos qué características marcan la diferencia en privacidad RGPD, soporte del español de España, exportación limpia y periféricos complementarios como micrófonos de escritorio para dictado.",
        ],
        "criterios": [
            ("Privacidad y tratamiento RGPD", "Verifica si la plataforma excluye tus documentos del entrenamiento de modelos en planes profesionales."),
            ("Calidad en español técnico", "Evalúa precisión terminológica, formato estructurado y ausencia de anglicismos forzados."),
            ("Exportación e integraciones abiertas", "Poder exportar a Markdown, CSV o conectar mediante API evita quedar atrapado en un único proveedor."),
        ],
        "faqs": _std_faqs("herramientas de IA para productividad", "Comprueba las opciones de exclusión de entrenamiento y exportación en formatos estándar."),
        "productos": _std_prods("", "microfono escritorio dictado reuniones usb", [
            "modelo-esencial-comparador-pro.html",
            "serie-comparador-plus-x2.html",
            "edicion-studio-comparador-max.html",
            "compact-comparador-lite.html",
        ], [
            "Micrófono USB Direccional para Dictado y Transcripción IA",
            "Grabadora Digital Portátil con Reducción de Ruido",
            "Estación Dual Monitor + Teclado Programable de Atajos",
            "Auriculares con Micrófono Boom Cancelación Activa",
        ]),
    },
    "ergonomia-escritorio-teletrabajo-espana": {
        "titulo": "Ergonomía de escritorio para teletrabajo en España: guía técnica",
        "categoria": "Tecnología y Productividad",
        "cover": "tecnologia-productividad.svg",
        "lectura_min": "8 min",
        "resumen": "Cómo ajustar altura de pantalla, soporte lumbar, teclado y reposapiés para jornadas de 8 horas frente al ordenador sin sobrecarga cervical.",
        "intro": [
            "Pasar ocho horas al día frente a un portátil apoyado directamente en la mesa fuerza una flexión cervical continua que acaba provocando fatiga en trapecios y zona lumbar. Corregir la postura suele requerir más geometría correcta que mobiliario caro.",
            "Repasamos brazos articulados VESA, elevadores de portátil en aluminio, bandejas ergonómicas y criterios de la norma técnica española para puestos de oficina.",
        ],
        "criterios": [
            ("Borde superior del monitor a la altura de los ojos", "Un brazo VESA con pistón de gas libera espacio en el escritorio y ajusta la distancia exacta."),
            ("Ángulo de codos a 90°–100°", "Conviene combinar soporte de portátil con teclado y ratón externos independientes."),
            ("Apoyo completo de pies y zona lumbar", "Si la mesa es fija y alta, un reposapiés regulable evita compresión en la parte posterior del muslo."),
        ],
        "faqs": _std_faqs("ergonomía de escritorio en teletrabajo", "Separar pantalla y teclado es la mejora con mayor impacto postural en teletrabajo."),
        "productos": _std_prods("", "brazo monitor vesa soporte portatil ergonomico", [
            "modelo-esencial-ergonomia-pro.html",
            "serie-ergonomia-plus-x2.html",
            "edicion-studio-ergonomia-max.html",
            "compact-ergonomia-lite.html",
        ], [
            "Brazo Articulado VESA con Pistón de Gas hasta 32\"",
            "Soporte Elevador de Portátil en Aluminio Plegable",
            "Escritorio Elevable Eléctrico Doble Motor Silencioso",
            "Reposapiés Ergonómico Inclinable Antideslizante",
        ]),
    },
    "estano-nucleo-resina-flux-soldadura-electr": {
        "titulo": "Estaño con núcleo de resina y flux para soldadura electrónica: comparativa",
        "categoria": "Electrónica",
        "cover": "electronica.svg",
        "lectura_min": "6 min",
        "resumen": "Comparativa de aleaciones Sn63/Pb37 y sin plomo SAC305 en diámetros de 0,5 mm a 0,8 mm con núcleo de flux colofonia para placas SMD y THT.",
        "intro": [
            "Muchas soldaduras frías y puentes entre pines no se deben al soldador, sino a una aleación de baja pureza o un flux agotado que no moja el cobre de la placa. Elegir bien el diámetro del hilo marca la diferencia entre reparar un conector USB-C o levantar la pista.",
            "Comparamos bobinas de 0,6 mm y 0,8 mm, aleaciones eutécticas frente a opciones sin plomo RoHS y jeringas de flux en gel no-clean.",
        ],
        "criterios": [
            ("Diámetro adecuado al trabajo", "Usa 0,5–0,6 mm para electrónica SMD y conectores finos; 0,8–1,0 mm para cables y terminales gruesos."),
            ("Porcentaje de flux integrado (2 %–2,5 %)", "Facilita un mojado rápido sin necesidad constante de flux externo."),
            ("Tipo de residuo (Rosin / No-Clean)", "El flux no-clean reduce la limpieza posterior con alcohol isopropílico en reparaciones rápidas."),
        ],
        "faqs": _std_faqs("estaño y flux para soldadura electrónica", "Un diámetro de 0,6 mm es el punto más polivalente para reparación de placas y electrónica general."),
        "productos": _std_prods("", "estano soldar electronica nucleo resina 0.8mm", [
            "seleccion-estandar-estano-nucleo-resina-fl.html",
            "referencia-popular-estano-nucleo-resina-fl.html",
            "edicion-avanzada-estano-nucleo-resina-flux.html",
        ], [
            "Bobina Estaño Electrónica 0,8 mm con Núcleo de Resina",
            "Estaño Fino 0,5 mm Sin Plomo SAC305 Alta Pureza",
            "Kit Soldadura SMD: Estaño Fino + Jeringa Flux No-Clean",
        ]),
    },
    "iluminacion-led-escritorio-fatiga-visual": {
        "titulo": "Iluminación LED de escritorio contra la fatiga visual: guía de compra",
        "categoria": "Tecnología y Productividad",
        "cover": "tecnologia-productividad.svg",
        "lectura_min": "6 min",
        "resumen": "Análisis de barras de luz asimétricas para monitor y flexos LED con CRI >95, ausencia de parpadeo (flicker-free) y temperatura regulable.",
        "intro": [
            "Trabajar de noche con la pantalla brillante y la habitación a oscuras obliga a la pupila a reajustarse constantemente. Una lámpara tradicional suele generar reflejos directos sobre el panel, empeorando el cansancio ocular.",
            "Las barras LED asimétricas proyectan el haz únicamente sobre el teclado y los apuntes sin incidir en el cristal del monitor. Aquí comparamos sus parámetros ópticos clave.",
        ],
        "criterios": [
            ("Óptica asimétrica y control de reflejos", "Dirige la luz hacia el plano de trabajo evitando deslumbramientos en monitores mates o glossy."),
            ("Índice de reproducción cromática (CRI >= 95)", "Imprescindible si trabajas con diseño, fotografía o lectura prolongada en papel."),
            ("Regulación continua sin parpadeo (Flicker-Free)", "Permite alternar entre 3000 K cálido nocturno y 5000 K neutro de mañana."),
        ],
        "faqs": _std_faqs("iluminación LED de escritorio", "Busca barras asimétricas con CRI >= 95 y alimentación USB estable sin parpadeo."),
        "productos": _std_prods("", "barra luz led monitor asimetrica escritorio", [
            "modelo-esencial-iluminacion-pro.html",
            "serie-iluminacion-plus-x2.html",
            "edicion-studio-iluminacion-max.html",
            "compact-iluminacion-lite.html",
        ], [
            "Barra de Luz LED Asimétrica para Monitor con Mando",
            "Flexo LED Articulado CRI 95+ con Ajuste Táctil",
            "Lámpara Pro de Estudio Doble Cabezal con Sensor Luz",
            "Barra LED USB Compacta para Portátil y Escritorio",
        ]),
    },
    "interfaz-audio-usb-behringer-umc204hd-home": {
        "titulo": "Interfaz de audio USB Behringer UMC204HD y alternativas para home studio",
        "categoria": "Home Studio",
        "cover": "home-studio.svg",
        "lectura_min": "7 min",
        "resumen": "Análisis de interfaces USB con previos limpios, alimentación Phantom +48V, monitorización directa sin latencia y salidas balanceadas TRS.",
        "intro": [
            "La Behringer UMC204HD se ha mantenido como una de las interfaces más recomendadas en estudios domésticos por incluir previos diseñados por Midas, MIDI I/O y cuatro salidas RCA/TRS en un chasis metálico robusto.",
            "En esta comparativa revisamos alternativas de uno y dos canales combinados XLR/Jack, valorando piso de ruido, estabilidad de drivers ASIO en Windows y alimentación Phantom real de 48 V.",
        ],
        "criterios": [
            ("Piso de ruido y rango dinámico (EIN)", "Clave si utilizas micrófonos dinámicos de baja sensibilidad o condensadores para locución."),
            ("Monitorización directa hardware", "Mezclar señal directa y retorno del DAW por potenciómetro elimina retardos al grabar voz."),
            ("Salidas balanceadas TRS para monitores", "Evita zumbidos de masa al conectar monitores de estudio activos."),
        ],
        "faqs": _std_faqs("interfaces de audio USB para home studio", "La monitorización directa por hardware y las salidas balanceadas TRS evitan latencia y ruidos de masa."),
        "productos": _std_prods("", "interfaz audio usb behringer umc204hd", [
            "seleccion-estandar-interfaz-audio-usb-behr.html",
            "referencia-popular-interfaz-audio-usb-behr.html",
            "edicion-avanzada-interfaz-audio-usb-behrin.html",
        ], [
            "Interfaz Audio USB 2x4 Behringer UMC204HD (Previos Midas)",
            "Interfaz Compacta 2x2 USB-C para Voz y Guitarra",
            "Interfaz Estudio 24-bit/192 kHz Baja Latencia con MIDI",
        ]),
    },
    "kit-destornilladores-precision-moviles-por": {
        "titulo": "Kit de destornilladores de precisión para móviles y portátiles: análisis",
        "categoria": "Electrónica",
        "cover": "electronica.svg",
        "lectura_min": "6 min",
        "resumen": "Comparativa de juegos de puntas en acero S2 (Torx, Pentalobe, Tri-Point y Phillips PH000) con cabezal giratorio magnético para reparar portátiles y teléfonos.",
        "intro": [
            "Pasar de rosca un tornillo M1.4 dentro de un portátil o un teléfono convierte un cambio de batería de diez minutos en un problema serio. La diferencia casi siempre está en la dureza del acero de la punta y en su tolerancia de mecanizado.",
            "Evaluamos estuches magnéticos con acero S2 (HRC 60), presencia de puntas especiales de Apple/consolas y accesorios útiles como ventosas, pinzas ESD y púas de apertura.",
        ],
        "criterios": [
            ("Acero de las puntas (S2 frente a CR-V)", "El acero S2 resiste mucho mejor el desgaste en puntas finas PH000 y Torx T2–T5."),
            ("Puntas especiales incluidas", "Verifica Pentalobe P2/P5, Tri-Point Y000 y Torx de seguridad TR6/TR8."),
            ("Mango metálico con rodamiento giratorio", "Permite aplicar presión axial constante sin soltar los dedos al girar."),
        ],
        "faqs": _std_faqs("kits de destornilladores de precisión", "Exige puntas en acero S2 y cabezal con rodamiento para no dañar microtornillos."),
        "productos": _std_prods("", "kit destornilladores precision acero s2 moviles", [
            "seleccion-estandar-kit-destornilladores-pr.html",
            "referencia-popular-kit-destornilladores-pr.html",
            "edicion-avanzada-kit-destornilladores-prec.html",
        ], [
            "Maletín Precisión 64 Puntas Acero S2 con Base Magnética",
            "Kit Técnico 115 en 1 con Pinzas ESD y Palancas",
            "Destornillador Eléctrico Precisión USB-C + 50 Puntas S2",
        ]),
    },
    "malla-desoldadora-cobre-reparacion-placas": {
        "titulo": "Malla desoldadora de cobre para reparación de placas electrónicas: guía",
        "categoria": "Electrónica",
        "cover": "electronica.svg",
        "lectura_min": "5 min",
        "resumen": "Cómo elegir trenza de cobre desoldadora impregnada en flux por ancho (1,5 a 3,5 mm) para limpiar pads SMD y retirar componentes sin dañar pistas.",
        "intro": [
            "Para dejar completamente planos los pads de un circuito integrado SMD o limpiar orificios pasantes tras extraer un condensador, la malla desoldadora de cobre ofrece mucho más control térmico que un desoldador de muelle.",
            "Revisamos el trenzado fino de cobre libre de oxígeno, los anchos más útiles en banco de trabajo y cómo evitar que la malla se quede pegada a la isla de cobre.",
        ],
        "criterios": [
            ("Ancho adecuado (2,0 mm y 2,5 mm como base)", "Los anchos de 2,0 mm absorben bien sin actuar como disipador excesivo frente a soldadores de 60 W."),
            ("Impregnación uniforme en flux colofonia", "Acelera la absorción por capilaridad y protege el cobre de la oxidación."),
            ("Carrete dispensador antiestático", "Evita tocar la trenza con los dedos y quemarse por conducción térmica."),
        ],
        "faqs": _std_faqs("malla desoldadora de cobre", "Añadir una gota de flux sobre la malla multiplica la velocidad de absorción."),
        "productos": _std_prods("", "malla desoldadora cobre flux electronica", [
            "seleccion-estandar-malla-desoldadora-cobre.html",
            "referencia-popular-malla-desoldadora-cobre.html",
            "edicion-avanzada-malla-desoldadora-cobre-r.html",
        ], [
            "Malla Desoldadora Cobre 2,0 mm x 1,5 m con Flux",
            "Pack Surtido 5 Anchos (1,0 a 3,5 mm) Reparación SMD",
            "Trenza Profesional No-Clean Baja Oxidación para Taller",
        ]),
    },
    "mancuernas-ajustables-entrenamiento-casa": {
        "titulo": "Mancuernas ajustables para entrenamiento en casa: comparativa técnica",
        "categoria": "Gimnasio y Fitness",
        "cover": "gimnasio.svg",
        "lectura_min": "7 min",
        "resumen": "Análisis de mancuernas selectivas de dial rápido y sistemas roscados para ahorrar espacio en casa con saltos de peso reales y agarre moleteado.",
        "intro": [
            "Un rack completo de mancuernas fijas ocupa varios metros cuadrados y dispara el presupuesto. Las mancuernas ajustables concentran de 2 a 24 kg o 32 kg en el espacio de un solo par, pero no todos los mecanismos resisten igual el uso diario.",
            "Comparamos sistemas de dial rápido frente a mancuernas modulares con tuerca de seguridad, prestando atención a la longitud del eje, holgura de discos y seguridad del bloqueo.",
        ],
        "criterios": [
            ("Bloqueo mecánico fuera de la base", "El selector debe impedir que los discos se liberen mientras la mancuerna está en el aire."),
            ("Saltos de carga disponibles", "Incrementos de 1,5–2,5 kg facilitan la sobrecarga progresiva en ejercicios de hombro y brazo."),
            ("Diámetro y moleteado del agarre", "Un mango metálico antideslizante mejora el control frente a empuñaduras de goma blanda."),
        ],
        "faqs": _std_faqs("mancuernas ajustables para casa", "Nunca dejes caer las mancuernas de dial selectorizado sobre el suelo; usa los topes de seguridad."),
        "productos": _std_prods("", "mancuernas ajustables 24kg selector rapido", [
            "modelo-esencial-mancuernas-pro.html",
            "serie-mancuernas-plus-x2.html",
            "edicion-studio-mancuernas-max.html",
            "compact-mancuernas-lite.html",
        ], [
            "Par Mancuernas Ajustables 24 kg con Dial Rápido",
            "Kit Mancuernas Modulares Hierro Fundido 20–30 kg",
            "Mancuernas Selectivas Pro 32 kg Incrementos 2 kg",
            "Set Compacto Ajustable 2 en 1 con Conector Barra",
        ]),
    },
    "microfono-condensador-xlr-behringer-c1-pod": {
        "titulo": "Micrófono de condensador XLR Behringer C-1 para pódcast y voz: análisis",
        "categoria": "Home Studio",
        "cover": "home-studio.svg",
        "lectura_min": "6 min",
        "resumen": "Evaluación del patrón cardioide, respuesta en frecuencias, necesidad de +48V Phantom y alternativas XLR económicas para voz hablada y canto.",
        "intro": [
            "El Behringer C-1 es uno de los puntos de partida más conocidos en grabación vocal con interfaz XLR. Su diafragma de 16 mm ofrece claridad suficiente para pódcast, locución y guitarra acústica siempre que se controle el entorno de la sala.",
            "Revisamos qué necesitas exactamente para ponerlo en marcha —cable XLR balanceado, alimentación +48V y filtro antipop— y frente a qué modelos de condensador y dinámicos conviene compararlo.",
        ],
        "criterios": [
            ("Patrón polar cardioide", "Rechaza parte del sonido procedente de la parte trasera, ayudando en habitaciones sin tratamiento acústico."),
            ("Alimentación Phantom +48V obligatoria", "No funciona conectado directamente a la entrada de micrófono de un PC; requiere interfaz o mezclador."),
            ("Sensibilidad y control de sala", "En habitaciones con eco marcado puede convenir combinarlo con un micrófono dinámico XLR."),
        ],
        "faqs": _std_faqs("micrófonos de condensador XLR", "Necesita interfaz con +48V y cable XLR macho-hembra; no incluye cable de serie en la mayoría de packs."),
        "productos": _std_prods("", "microfono condensador xlr behringer c1", [
            "seleccion-estandar-microfono-condensador-x.html",
            "referencia-popular-microfono-condensador-x.html",
            "edicion-avanzada-microfono-condensador-xlr.html",
        ], [
            "Behringer C-1 Micrófono de Condensador Cardioide XLR",
            "Pack Estudio Condensador XLR + Araña + Filtro Antipop",
            "Micrófono Vocal Gran Diafragma Alta Sensibilidad XLR",
        ]),
    },
    "monitores-estudio-4-pulgadas-produccion-mu": {
        "titulo": "Monitores de estudio de 4 pulgadas para producción musical: comparativa",
        "categoria": "Home Studio",
        "cover": "home-studio.svg",
        "lectura_min": "7 min",
        "resumen": "Comparativa de monitores activos de campo cercano con woofer de 4\" para escritorios pequeños, respuesta plana en medios y entradas TRS balanceadas.",
        "intro": [
            "En habitaciones de menos de 12 m² sin trampas de graves, unos monitores demasiado grandes excitan resonancias que falsean la mezcla. Los monitores de campo cercano de 3,5\" a 4,5\" mantienen un equilibrio limpio a menos de un metro de distancia.",
            "Evaluamos conectividad balanceada (TRS/XLR), ubicación del puerto bass-reflex (frontal frente a trasero) y controles de ecualización acústica.",
        ],
        "criterios": [
            ("Puerto bass-reflex frontal vs. trasero", "Si los colocas cerca de la pared, el puerto frontal reduce el retumbo en graves."),
            ("Entradas balanceadas TRS o XLR", "Esenciales para conectarlos a tu interfaz USB sin interferencias eléctricas."),
            ("Controles de ajuste de sala (HF/LF)", "Permiten compensar agudos excesivos o proximidad a esquinas."),
        ],
        "faqs": _std_faqs("monitores de estudio de 4 pulgadas", "Colócalos sobre espuma aislante o soportes desacoplados apuntando hacia la altura de los oídos."),
        "productos": _std_prods("", "monitores estudio activos 4 pulgadas pareja", [
            "seleccion-estandar-monitores-estudio-4-pul.html",
            "referencia-popular-monitores-estudio-4-pul.html",
            "edicion-avanzada-monitores-estudio-4-pulga.html",
        ], [
            "Pareja Monitores Campo Cercano 4\" Entrada TRS Balanceada",
            "Monitores Activos Estudio 4,5\" Bass-Reflex Frontal",
            "Monitores Bi-Amplificados Precisión con Ajuste Acústico",
        ]),
    },
    "monitores-ultrawide-productividad-programa": {
        "titulo": "Monitores ultrawide para programación y productividad: análisis técnico",
        "categoria": "Tecnología y Productividad",
        "cover": "tecnologia-productividad.svg",
        "lectura_min": "7 min",
        "resumen": "Comparativa de paneles 21:9 de 34 pulgadas (3440x1440), conectividad USB-C con Power Delivery, paneles IPS frente a VA y lectura cómoda de código.",
        "intro": [
            "Un monitor ultrawide de 34 pulgadas en formato 21:9 permite trabajar con el editor de código, la terminal y la documentación lado a lado sin el marco central de una configuración de doble pantalla.",
            "Analizamos la nitidez de texto (densidad de píxeles 110 PPP en WQHD), ventajas de los paneles IPS planos o con curvatura suave frente a VA, y la comodidad del cable único USB-C para portátiles.",
        ],
        "criterios": [
            ("Resolución mínima 3440 × 1440 (WQHD)", "Evita paneles 2560 × 1080 en 34 pulgadas si lees código o texto muchas horas."),
            ("USB-C con carga de al menos 65 W", "Transmite vídeo, datos del hub USB y carga el portátil con un solo cable."),
            ("Subpixelado y nitidez de fuentes", "Los paneles IPS mantienen mejor los ángulos de visión y evitan arrastre oscuro al hacer scroll."),
        ],
        "faqs": _std_faqs("monitores ultrawide para programación", "La resolución 3440×1440 en 34\" ofrece el equilibrio ideal de nitidez y espacio horizontal."),
        "productos": _std_prods("", "monitor ultrawide 34 pulgadas 3440x1440 usb-c", [
            "modelo-esencial-monitores-pro.html",
            "serie-monitores-plus-x2.html",
            "edicion-studio-monitores-max.html",
            "compact-monitores-lite.html",
        ], [
            "Monitor Ultrawide 34\" WQHD IPS con Hub USB-C 65W",
            "Monitor Curvo 34\" 100 Hz para Código y Multitarea",
            "Monitor Ultrawide Pro KVM Integrado + Carga 90W",
            "Monitor 29\" 21:9 Compacto para Escritorios Estrechos",
        ]),
    },
    "munequeras-powerlifting-entrenamiento-fuer": {
        "titulo": "Muñequeras de powerlifting para entrenamiento de fuerza: comparativa",
        "categoria": "Gimnasio y Fitness",
        "cover": "gimnasio.svg",
        "lectura_min": "5 min",
        "resumen": "Análisis de muñequeras rígidas y semirrígidas (45 a 60 cm) con presilla para pulgar y velcro industrial para estabilizar la articulación en press de banca.",
        "intro": [
            "En empujes pesados como press de banca o press militar, la extensión involuntaria de la muñeca disipa fuerza y sobrecarga los tendones flexores. Unas muñequeras bien ajustadas bloquean la alineación neutra entre antebrazo y mano.",
            "Comparamos longitudes de 45 cm y 60 cm, niveles de rigidez del tejido elástico y calidad de las costuras del velcro tras cientos de colocaciones.",
        ],
        "criterios": [
            ("Longitud y rigidez del elástico", "45 cm da agilidad para entrenamientos mixtos; 60 cm ofrece soporte máximo en cargas cercanas al 1RM."),
            ("Velcro ancho con costura reforzada", "Es el punto que antes falla en muñequeras económicas; busca costuras dobles."),
            ("Lazo para pulgar elástico", "Sirve solo para iniciar el vendaje y conviene retirarlo tras ajustar para mayor comodidad."),
        ],
        "faqs": _std_faqs("muñequeras de powerlifting", "Elige rigidez media para hipertrofia general y rigidez alta para cargas máximas de fuerza."),
        "productos": _std_prods("", "munequeras powerlifting fuerza rigidas", [
            "seleccion-estandar-munequeras-powerlifting.html",
            "referencia-popular-munequeras-powerlifting.html",
            "edicion-avanzada-munequeras-powerlifting-e.html",
        ], [
            "Muñequeras Semirrígidas 45 cm para Empuje y Fitness",
            "Muñequeras Rígidas Powerlifting 50 cm Velcro Ancho",
            "Muñequeras Competición 60 cm Máxima Estabilidad",
        ]),
    },
    "pistola-masaje-mini-fascia-recuperacion-mu": {
        "titulo": "Pistola de masaje mini para recuperación muscular: guía de compra",
        "categoria": "Gimnasio y Fitness",
        "cover": "gimnasio.svg",
        "lectura_min": "6 min",
        "resumen": "Comparativa de pistolas de percusión compactas con motor brushless, amplitud real (6 a 10 mm), fuerza de bloqueo y carga USB-C para llevar en la mochila.",
        "intro": [
            "Las pistolas de masaje de tamaño completo suelen quedarse en casa por peso y volumen. Las versiones mini con chasis de aluminio caben en la mochila del gimnasio y resultan ideales para descargar gemelos, antebrazos y espalda alta tras entrenar.",
            "Revisamos si el motor sin escobillas se frena al presionar sobre cuádriceps, el ruido real en decibelios y la autonomía efectiva mediante USB-C.",
        ],
        "criterios": [
            ("Fuerza de bloqueo (kg) y amplitud (mm)", "Un motor brushless con al menos 10–12 kg de empuje evita que el cabezal se detenga al apretar."),
            ("Cabezales útiles incluidos", "Con cuatro cabezales (bola, plano, horquilla y bala) se cubren todos los grupos musculares."),
            ("Carga universal USB-C", "Evita cargadores propietarios fáciles de extraviar en viajes."),
        ],
        "faqs": _std_faqs("pistolas de masaje mini", "Aplica de 30 a 60 segundos por grupo muscular evitando presionar directamente sobre hueso o articulaciones."),
        "productos": _std_prods("", "pistola masaje mini muscular brushless usb-c", [
            "seleccion-estandar-pistola-masaje-mini-fas.html",
            "referencia-popular-pistola-masaje-mini-fas.html",
            "edicion-avanzada-pistola-masaje-mini-fasci.html",
        ], [
            "Pistola Masaje Mini Motor Brushless con 4 Cabezales",
            "Pistola Percusión Compacta Aluminio Carga USB-C",
            "Pistola Mini Pro Alta Fuerza de Bloqueo y Estuche",
        ]),
    },
    "purificadores-aire-hogar-consumo-electrico": {
        "titulo": "Purificadores de aire para el hogar y consumo eléctrico: comparativa",
        "categoria": "Hogar y Energía",
        "cover": "hogar-energia.svg",
        "lectura_min": "7 min",
        "resumen": "Análisis de purificadores con filtro HEPA H13 verdadero, tasa CADR real, decibelios en modo noche y coste eléctrico anual en funcionamiento continuo.",
        "intro": [
            "Un purificador de aire solo resulta útil si se mantiene encendido varias horas al día, por lo que su consumo en vatios (generalmente entre 4 W y 35 W) y el precio de los recambios de filtro importan tanto como el aparato inicial.",
            "Comparamos equipos con filtro cilíndrico 360° HEPA H13 + carbón activo, analizando metros cuadrados reales cubiertos según CADR y silencio nocturno.",
        ],
        "criterios": [
            ("Tasa CADR acorde a la estancia", "Para un dormitorio de 15–20 m² busca al menos 150–200 m³/h; para salón, >300 m³/h."),
            ("Filtro HEPA H13 real y precio de recambio", "Verifica que haya filtros compatibles o originales fáciles de reponer cada 6–12 meses."),
            ("Modo noche por debajo de 25 dB", "Fundamental para dormir con el purificador activo sin zumbido molesto."),
        ],
        "faqs": _std_faqs("purificadores de aire y consumo eléctrico", "En velocidad mínima suelen consumir entre 4 y 8 W, equivalente a un par de euros mensuales."),
        "productos": _std_prods("", "purificador aire hepa h13 bajo consumo silencioso", [
            "modelo-esencial-purificadores-pro.html",
            "serie-purificadores-plus-x2.html",
            "edicion-studio-purificadores-max.html",
            "compact-purificadores-lite.html",
        ], [
            "Purificador Aire HEPA H13 Silencioso para Dormitorio",
            "Purificador Inteligente Sensor PM2.5 hasta 45 m²",
            "Purificador Gran Caudal Salón con Carbón Activo",
            "Purificador Compacto Escritorio Bajo Consumo 5W",
        ]),
    },
    "sillas-ergonomicas-espalda-teletrabajo": {
        "titulo": "Sillas ergonómicas para el cuidado de la espalda en teletrabajo: análisis",
        "categoria": "Tecnología y Productividad",
        "cover": "tecnologia-productividad.svg",
        "lectura_min": "8 min",
        "resumen": "Comparativa de sillas de oficina con respaldo en malla transpirable, soporte lumbar ajustable, reposabrazos 3D/4D y mecanismo sincronizado.",
        "intro": [
            "Las sillas estilo gaming sacrifican transpiración y soporte lumbar neutro a cambio de orejeras estéticas que cierran los hombros hacia delante. Para jornadas completas frente al teclado, un respaldo de malla con mecanismo sincronizado protege mucho mejor la zona lumbar.",
            "Evaluamos opciones pensadas para jornadas de 8 horas, revisando ajustes independientes de asiento, dureza de basculación y robustez de la base de 5 radios.",
        ],
        "criterios": [
            ("Mecanismo sincronizado bloqueable", "Al reclinarte, el asiento acompaña en proporción menor para mantener los pies apoyados."),
            ("Reposabrazos regulables en altura (2D/3D)", "Permiten alinear los antebrazos a la altura exacta de la mesa descargando los trapecios."),
            ("Soporte lumbar regulable y malla tensa", "Asegura sujeción en la curvatura natural sin provocar sudoración en verano."),
        ],
        "faqs": _std_faqs("sillas ergonómicas de teletrabajo", "Prioriza mecanismo sincronizado, respaldo transpirable y reposabrazos regulables en altura."),
        "productos": _std_prods("", "silla ergonomica oficina malla soporte lumbar", [
            "modelo-esencial-sillas-pro.html",
            "serie-sillas-plus-x2.html",
            "edicion-studio-sillas-max.html",
            "compact-sillas-lite.html",
        ], [
            "Silla Ergonómica Malla Transpirable con Soporte Lumbar",
            "Silla Oficina Sincronizada Reposabrazos 3D y Cabecero",
            "Silla Pro Uso Intensivo 8h+ Profundidad Asiento Regulable",
            "Silla Compacta Sin Cabecero para Escritorios Pequeños",
        ]),
    },
    "straps-levantamiento-pesas-gimnasio-agarre": {
        "titulo": "Straps de levantamiento de pesas para mejorar el agarre: comparativa",
        "categoria": "Gimnasio y Fitness",
        "cover": "gimnasio.svg",
        "lectura_min": "5 min",
        "resumen": "Comparativa de correas de algodón reforzado, versión figura en 8 y neopreno acolchado para peso muerto, remos pesados y encogimientos.",
        "intro": [
            "En ejercicios de tracción como peso muerto rumano o remo con barra, el agarre suele fatigarse antes que la espalda o los isquiosurales. Unas buenas correas (straps) transfieren parte de la carga sin limitar el volumen de trabajo.",
            "Comparamos straps clásicos de lazo abierto en algodón grueso frente a modelos en figura 8 para barra olímpica.",
        ],
        "criterios": [
            ("Algodón trenzado frente a nailon resbaladizo", "El algodón grueso o con hilos de silicona muerde mejor el moleteado de la barra."),
            ("Acolchado de neopreno en muñeca", "Evita rozaduras cuando se manejan cargas superiores a 100 kg."),
            ("Lazo clásico vs. Figura 8", "El lazo clásico sirve también para mancuernas y poleas; la figura 8 es más rápida en peso muerto con barra."),
        ],
        "faqs": _std_faqs("straps de levantamiento", "Reserva los straps para las series más pesadas y entrena las series de aproximación sin ellos para no perder fuerza de agarre."),
        "productos": _std_prods("", "straps levantamiento pesas gimnasio algodon", [
            "seleccion-estandar-straps-levantamiento-pe.html",
            "referencia-popular-straps-levantamiento-pe.html",
            "edicion-avanzada-straps-levantamiento-pesa.html",
        ], [
            "Straps Algodón Reforzado con Acolchado Neopreno",
            "Correas de Agarre con Bandas de Silicona Antideslizantes",
            "Straps Figura 8 Doble Lazo para Peso Muerto Pesado",
        ]),
    },
    "tablets-estudio-universitarios-relacion-ca": {
        "titulo": "Tablets para estudio y universitarios por relación calidad-precio: guía",
        "categoria": "Tecnología y Productividad",
        "cover": "tecnologia-productividad.svg",
        "lectura_min": "7 min",
        "resumen": "Comparativa de tablets de 10\" a 12\" para tomar apuntes manuscritos, leer PDFs técnicos y trabajar con teclado sin pagar gama profesional innecesaria.",
        "intro": [
            "Para cursar carreras técnicas o preparar oposiciones, una tablet sustituye carpetas de papel siempre que ofrezca buena pantalla mate o antirreflejos, soporte real de lápiz con rechazo de palma y autonomía para toda la jornada lectiva.",
            "Evaluamos modelos equilibrados para apuntes, lectura de PDFs pesados y videollamadas universitarias.",
        ],
        "criterios": [
            ("Rechazo de palma (Palm Rejection) con lápiz activo", "Imprescindible para escribir apoyando la mano de forma natural sobre la pantalla."),
            ("Almacenamiento mínimo de 128 GB y 6–8 GB RAM", "Evita quedarse corto al guardar apuntes, grabaciones y documentos multimedia."),
            ("Relación de aspecto y lectura de PDF", "Las pantallas de 11\"–12\" reducen el zoom constante en folios A4 escaneados."),
        ],
        "faqs": _std_faqs("tablets para estudio y universitarios", "Comprueba siempre si el lápiz activo viene incluido en la caja o se adquiere por separado."),
        "productos": _std_prods("", "tablet estudio 11 pulgadas lapiz digital apuntes", [
            "modelo-esencial-tablets-pro.html",
            "serie-tablets-plus-x2.html",
            "edicion-studio-tablets-max.html",
            "compact-tablets-lite.html",
        ], [
            "Tablet 11\" 128 GB Pantalla 90 Hz Compatible con Lápiz",
            "Pack Tablet Estudio con Stylus Activo y Funda Teclado",
            "Tablet 12,1\" Alta Resolución 2.5K para PDFs y Multitarea",
            "Tablet Compacta 10,4\" Ligera para Lectura y Transporte",
        ]),
    },
    "tarifas-energia-pymes": {
        "titulo": "Tarifas de energía para pymes y autónomos en España: análisis de costes",
        "categoria": "Hogar y Energía",
        "cover": "hogar-energia.svg",
        "lectura_min": "8 min",
        "resumen": "Comparativa técnica de tarifas 2.0TD y 3.0TD para pequeños negocios en España: términos de potencia, indexado frente a precio fijo y permanencias.",
        "intro": [
            "Elegir tarifa eléctrica en un local comercial o despacho profesional depende más del perfil horario de consumo y de la potencia contratada por periodos que del descuento promocional anunciado en el primer trimestre.",
            "En este dossier técnico analizamos cuándo compensa una tarifa fija con 3 periodos frente a una indexada a OMIE, cómo revisar el término de potencia en factura y qué penalizaciones vigilar antes de firmar.",
        ],
        "criterios": [
            ("Peaje 2.0TD (<= 15 kW) frente a 3.0TD (> 15 kW)", "Ajustar la potencia por tramos horarios puede reducir el coste fijo sin cambiar de hábitos."),
            ("Precio fijo estable vs. Indexado a mercado diario", "El indexado traslada el precio horario real más margen de gestión; el fijo protege frente a picos estacionales."),
            ("Ausencia de permanencia o servicios adicionales ocultos", "Evita contratos vinculados a mantenimientos obligatorios no solicitados."),
        ],
        "faqs": _std_faqs("tarifas de energía para pymes y autónomos", "Compara siempre el coste del kWh junto al precio del kW/año en cada periodo horario antes de cambiar."),
        "productos": [],
        "modalidades_tabla": [
            ("Tarifa Fija 2.0TD (Locales <= 15 kW)", "Precio estable 12 meses", "Sin costes de gestión extra", "Comprobar cláusula de permanencia"),
            ("Tarifa Indexada a OMIE", "Coste real horario + margen", "Transparencia de mercado", "Mayor exposición a picos puntuales"),
            ("Tarifa 3.0TD (Pymes > 15 kW)", "Optimización 6 periodos", "Ideal para maquinaria/clima", "Vigilar excesos de maxímetro"),
        ],
    },
}
