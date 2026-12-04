import time
import pandas as pd
from bs4 import BeautifulSoup # Analiza (parsea) el código HTML para buscar etiquetas y extraer textos.
from selenium import webdriver # Permite abrir y controlar automáticamente el navegador Chrome.
from selenium.webdriver.chrome.service import Service # Gestiona el proceso en segundo plano que arranca el driver de Chrome.
from webdriver_manager.chrome import ChromeDriverManager # Descarga y configura automáticamente el chromedriver compatible con tu Chrome.

# URL inicial de búsqueda en Idealista (habitaciones en Valencia)
url_actual = "https://www.idealista.com/en/alquiler-habitacion/valencia-valencia/con-fecha-desde_2027-09-01,fecha-hasta_2028-06-30/"

print("Arrancando el motor de Selenium en modo sigiloso...")

# --- INICIO BLOQUE GENERADO CON IA ---
# Configuración anti-bot: oculta las marcas de automatización de Chrome
opciones = webdriver.ChromeOptions()
opciones.add_experimental_option("excludeSwitches", ["enable-automation"])
opciones.add_experimental_option('useAutomationExtension', False)
opciones.add_argument("--disable-blink-features=AutomationControlled")

# Descarga/gestiona automáticamente el chromedriver compatible y abre el navegador
servicio = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=servicio, options=opciones)

# Inyecta JS antes de cargar la web para ocultar navigator.webdriver
driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
  "source": """
    Object.defineProperty(navigator, 'webdriver', {
      get: () => undefined
    })
  """
})
# --- FIN BLOQUE GENERADO CON IA ---

# Lista donde se acumulan todas las habitaciones y contador de páginas
lista_habitaciones = []
pagina_num = 1

try:
    # Recorre hasta las 4 primeras páginas de resultados
    while pagina_num <= 4:
        print(f"\n--- Navegando a la página {pagina_num} ---")
        driver.get(url_actual)
        
        # Pausa de 15s para cargar la página (y resolver captcha manualmente si aparece)
        time.sleep(15) 
        
        # Descarga el HTML completo de la página y lo pasa a BeautifulSoup para analizarlo
        html_crudo = driver.page_source
        soup = BeautifulSoup(html_crudo, "html.parser")
        
        # Busca todas las tarjetas de anuncios (<article class="item">)
        anuncios = soup.find_all("article", class_="item")
        print(f"Encontrados {len(anuncios)} anuncios en la página {pagina_num}.")
        
        for anuncio in anuncios:
            try:
                # --- INICIO BLOQUE GENERADO CON IA ---
                # Extrae el precio, elimina texto/símbolos (€/month, comas) y convierte a entero
                precio_tag = anuncio.find("span", class_="item-price")
                precio_texto = precio_tag.get_text() if precio_tag else "0"
                precio_limpio = int(precio_texto.replace("€/month", "").replace("€/mes", "").replace("€", "").replace(",", "").strip())
                
                # Extrae el título de la zona y construye la URL completa del anuncio
                titulo_tag = anuncio.find("a", class_="item-link")
                titulo_texto = titulo_tag.get_text().strip() if titulo_tag else "Zona desconocida"
                enlace = "https://www.idealista.com" + titulo_tag['href'] if (titulo_tag and 'href' in titulo_tag.attrs) else "Sin enlace"
                
                # Extrae la lista de detalles básicos (metros, planta, etc.)
                detalles = anuncio.find_all("span", class_="item-detail")
                detalles_texto = [d.get_text().strip() for d in detalles]
                
                # Busca la descripción en las posibles etiquetas/clases y limpia saltos de línea
                desc_tag = anuncio.find("div", class_="item-description") or anuncio.find("p", class_="description")
                if not desc_tag:
                    desc_tag = anuncio.find(class_="item-description")
                descripcion_texto = desc_tag.get_text().strip().replace("\n", " ") if desc_tag else "Sin descripción"
                # --- FIN BLOQUE GENERADO CON IA ---
                
                # Guarda la habitación estructurada en la lista general
                habitacion = {
                    "precio_eur": precio_limpio,
                    "titulo_zona": titulo_texto,
                    "detalles_basicos": detalles_texto,
                    "descripcion": descripcion_texto,
                    "url": enlace,
                    "fuente": "Idealista"
                }
                
                lista_habitaciones.append(habitacion)
                
            except Exception as e:
                continue
        
        # Lógica de paginación: busca el botón "Siguiente" y extrae su enlace
        boton_siguiente = soup.find("a", class_="icon-arrow-right-after")
        
        if boton_siguiente and 'href' in boton_siguiente.attrs:
            url_actual = "https://www.idealista.com" + boton_siguiente['href']
            pagina_num += 1
            print("¡Botón 'Siguiente' encontrado! Preparando salto...")
        else:
            print("\nNo se ha encontrado el botón 'Siguiente' o hemos llegado a la última página.")
            break

except Exception as e:
    print(f"Ocurrió un error en el proceso: {e}")

finally:
    # Cierra siempre Chrome al terminar o si ocurre un error
    driver.quit()
    print("Navegador cerrado.")

# Exporta los resultados extraídos a un archivo CSV
if len(lista_habitaciones) > 0:
    df_idealista = pd.DataFrame(lista_habitaciones)
    df_idealista.to_csv("idealista_valencia_completo.csv", index=False, encoding="utf-8")
    print(f"\n¡MISIÓN CUMPLIDA! Se han guardado {len(df_idealista)} habitaciones en total en 'idealista_valencia_completo.csv'")
else:
    print("\nNo se extrajeron datos.")