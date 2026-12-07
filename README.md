# Buscador y Análisis de Alojamiento Estudiantil en Valencia (ETL + TCP)

**Asignatura:** Adquisición y Transmisión de Datos (ATD) — Grado en Ciencia de Datos (UPV)  
**Autor:** Mohamed Yassine Khelifi  

---

## Acceso Rápido a la Documentación
* **[Memoria Técnica Completa (PDF)](docs/Memoria_Proyecto_ATD.pdf)** — Arquitectura, diseño ETL, análisis estadístico y evidencias en Polilabs.
* **[Ficha Técnica del Proyecto (PDF)](docs/Ficha_Tecnica_ATD_UPV.pdf)** — Resumen ejecutivo, inventario de código y especificaciones técnicas.
* **[Dataset Maestro Limpio (CSV)](dataset_master_valencia_limpio.csv)** — **233 habitaciones** unificadas y depuradas (`120` Idealista + `113` HousingAnywhere).

---

## Descripción del Sistema
Pipeline modular de extremo a extremo que extrae anuncios de alquiler de habitaciones para estudiantes en Valencia desde **Idealista** y **HousingAnywhere**, unifica sus esquemas, aplica minería de textos mediante expresiones regulares (ES/EN) y habilita consultas interactivas tanto en **local** como en **red mediante sockets TCP**.

### Arquitectura en 4 Fases
1. **Fase 1 · Extracción Superficial (`scraper_idealista.py`, `scraper_housinganywhere.py`):** Captura de precio, ubicación y URL superando *lazy loading* mediante *scroll* JS y paginación dinámica.
2. **Fase 2 · Extracción Profunda (`fase2_idealista.py`, `fase2_housing.py`):** Despliegue de botones *"Leer más"* con JavaScript y evasión anti-bot (**DataDome**) mediante `undetected-chromedriver` y retardos aleatorios.
3. **Fase 3 · Limpieza y Minería de Textos (`modulo_limpieza_filtrado.py`):** Homogeneización a 9 columnas, filtrado de precios válidos (`100 € – 2000 €`) y extracción de 4 variables booleanas (`aire_acondicionado`, `cama_doble`, `gastos_incluidos`, `solo_estudiantes`).
4. **Fase 4 · Consulta Local y Red TCP (`main.py`, `servidor.py`, `cliente.py`):** Orquestador CLI local de 5 opciones y arquitectura Cliente-Servidor sobre TCP (puerto `10000`) validada en Linux (**Polilabs UPV**).

---

## Resultados Clave del Mercado (233 Habitaciones)

| Métrica | Idealista (`120` hab.) | HousingAnywhere (`113` hab.) |
| :--- | :---: | :---: |
| **Precio medio mensual** | **455,20 €** (`295 € – 790 €`) | **449,76 €** (`300 € – 699 €`) |
| **Aire acondicionado** | **45,0 %** | **18,6 %** |
| **Cama doble** | **71,7 %** | **52,2 %** |

---

## Instalación y Ejecución

```bash
pip install -r requirements.txt
```

### 1. Ejecución Local Unificada
```bash
python main.py
```

### 2. Ejecución Cliente-Servidor TCP (Puerto 10000)
En una terminal (servidor):
```bash
python servidor.py
```
En otra terminal (cliente):
```bash
python cliente.py
```

---

## Transparencia en el Uso de IA
Se ha utilizado **Google Gemini** como asistente técnico (*copilot*) para depuración, sintaxis y documentación. Todo bloque asistido está delimitado explícitamente en el código fuente mediante las etiquetas `# --- INICIO BLOQUE GENERADO CON IA ---` y `# --- FIN BLOQUE GENERADO CON IA ---`.
