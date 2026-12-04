import time
import re #regex
import pandas as pd
from selenium import webdriver # Permite abrir y controlar automáticamente el navegador Chrome.
from selenium.webdriver.chrome.service import Service # Gestiona el proceso en segundo plano que arranca el driver de Chrome.
from webdriver_manager.chrome import ChromeDriverManager # Descarga y configura automáticamente el chromedriver compatible con tu Chrome.
from selenium.webdriver.common.by import By # Indica cómo localizar elementos en la web (por etiqueta, XPath, clase, etc.).

# URL base de búsqueda en Valencia (habitaciones privadas)
url_base = "https://housinganywhere.com/es/s/Valencia--España/habitaciones-privadas?calendarMode=exact&endDate=2028-06-30&startDate=2027-09-01&view=noMap"

print("Arrancando Selenium en modo sigiloso para HousingAnywhere...")

# --- INICIO BLOQUE GENERADO CON IA ---
# Configuración anti-bot: oculta las banderas de automatización de Chrome para evitar bloqueos
opciones = webdriver.ChromeOptions()
opciones.add_experimental_option("excludeSwitches", ["enable-automation"])
opciones.add_experimental_option('useAutomationExtension', False)
opciones.add_argument("--disable-blink-features=AutomationControlled")

# Descarga el driver compatible y abre Chrome con nuestras opciones
servicio = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=servicio, options=opciones)

# Inyecta un script de JavaScript antes de cargar la web para borrar la propiedad navigator.webdriver que delata a Selenium
driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
  "source": "Object.defineProperty(navigator, 'webdriver', { get: () => undefined })"
})
# --- FIN BLOQUE GENERADO CON IA ---

# Estructuras para guardar resultados y evitar anuncios duplicados (set)
lista_habitaciones = []
textos_procesados = set()
pagina_num = 1

try:
    # Bucle de paginación: recorre las 6 primeras páginas de resultados
    while pagina_num <= 6:
        print(f"\n--- Navegando a la página {pagina_num} ---")
        url_actual = f"{url_base}&page={pagina_num}"
        driver.get(url_actual)
        time.sleep(8) 
# --- INICIO BLOQUE GENERADO CON IA ---
        # Scroll progresivo para forzar la carga dinámica (lazy loading) de las tarjetas
        print("Haciendo scroll como un humano para cargar imágenes ocultas...")
        for _ in range(6):
            driver.execute_script("window.scrollBy(0, 800);")
            time.sleep(1.5)
# --- FIN BLOQUE GENERADO CON IA ---          
        # Captura todas las etiquetas <img> de la página actual
        lista_imagenes = driver.find_elements(By.TAG_NAME, "img")
        habitaciones_en_esta_pagina = 0
        
        # Filtra solo las imágenes que pertenecen a anuncios de habitaciones no repetidos
        for i in lista_imagenes:
            texto_alt = i.get_attribute("alt")
            
            if texto_alt and "alquiler por" in texto_alt and texto_alt not in textos_procesados:
                textos_procesados.add(texto_alt)
                
                try:
                    # --- INICIO BLOQUE GENERADO CON IA ---
                    # Limpia espacios HTML (\xa0) y extrae precio y ubicación con Regex
                    texto_limpio = texto_alt.replace('\xa0', ' ')
                    patron = r"por\s+(\d+)\s*€.*?en\s+(.*)"
                    coincidencia = re.search(patron, texto_limpio)
                    
                    if coincidencia:
                        precio_limpio = int(coincidencia.group(1))
                        ubicacion_str = coincidencia.group(2)
                        
                        # Separa ciudad y calle si vienen divididas por coma
                        if ", " in ubicacion_str:
                            ciudad = ubicacion_str.split(", ")[0].strip()
                            calle = ubicacion_str.split(", ")[1].strip()
                        else:
                            ciudad = ubicacion_str.strip()
                            calle = "Desconocida"
                            
                        # Sube por el HTML (XPath) hasta la etiqueta <a> padre para obtener la URL del anuncio
                        try:
                            enlace_padre = i.find_element(By.XPATH, "./ancestor::a")
                            url_parcial = enlace_padre.get_attribute("href")
                            
                            # Convierte rutas relativas (/es/...) en URLs completas
                            if url_parcial and url_parcial.startswith("/"):
                                url_completa = "https://housinganywhere.com" + url_parcial
                            else:
                                url_completa = url_parcial
                        except Exception:
                            url_completa = "Sin enlace"
                    # --- FIN BLOQUE GENERADO CON IA ---
                        
                        # Guarda los datos estructurados de la habitación en la lista
                        habitacion = {
                            "precio_eur": precio_limpio,
                            "ciudad": ciudad,
                            "calle": calle,
                            "url": url_completa,
                            "fuente": "HousingAnywhere"
                        }
                        
                        lista_habitaciones.append(habitacion)
                        habitaciones_en_esta_pagina += 1
                        
                except Exception:
                    continue
                    
        print(f"Guardadas {habitaciones_en_esta_pagina} habitaciones únicas de la página {pagina_num}.")
        pagina_num += 1

finally:
    # Cierra siempre el navegador al terminar o si ocurre un error
    driver.quit()
    print("\nNavegador cerrado.")

# Exporta todos los registros extraídos a un archivo CSV
if len(lista_habitaciones) > 0:
    df_housing = pd.DataFrame(lista_habitaciones)
    df_housing.to_csv("housing_valencia_completo.csv", index=False, encoding="utf-8")
    print(f"\n¡ÉXITO TOTAL! Se han guardado {len(df_housing)} habitaciones con sus URLs en 'housing_valencia_completo.csv'")
else:
    print("\nNo se extrajeron datos.")