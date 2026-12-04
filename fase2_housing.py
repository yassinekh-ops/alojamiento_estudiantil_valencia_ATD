import pandas as pd
import time
from bs4 import BeautifulSoup # Analiza (parsea) el código HTML para buscar etiquetas y extraer textos.
from selenium import webdriver # Permite abrir y controlar automáticamente el navegador Chrome.
from selenium.webdriver.chrome.service import Service # Gestiona el proceso en segundo plano que arranca el driver de Chrome.
from webdriver_manager.chrome import ChromeDriverManager # Descarga y configura automáticamente el chromedriver compatible con tu Chrome.
from selenium.webdriver.common.by import By # Indica cómo localizar elementos en la web (por etiqueta, XPath, clase, etc.).

# Lee el CSV generado en la Fase 1 para obtener la lista de URLs
print("1. Leyendo el archivo CSV con TODAS las habitaciones...")
df_housing = pd.read_csv("housing_valencia_completo.csv", encoding="utf-8")
total_filas = len(df_housing)
print(f"Total de habitaciones a procesar: {total_filas}")

print("\n2. Arrancando el motor de Selenium...")

# --- INICIO BLOQUE GENERADO CON IA ---
# Configuración anti-bot: oculta las marcas de automatización de Chrome
opciones = webdriver.ChromeOptions()
opciones.add_experimental_option("excludeSwitches", ["enable-automation"])
opciones.add_experimental_option('useAutomationExtension', False)
opciones.add_argument("--disable-blink-features=AutomationControlled")

# Gestiona el chromedriver compatible y abre el navegador
servicio = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=servicio, options=opciones)

# Inyecta JS antes de cargar cualquier web para ocultar navigator.webdriver
driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
  "source": "Object.defineProperty(navigator, 'webdriver', { get: () => undefined })"
})
# --- FIN BLOQUE GENERADO CON IA ---

# Lista donde se guardará la descripción profunda de cada habitación en orden
descripciones_extraidas = []

try:
    # Recorre cada fila del DataFrame (anuncio por anuncio)
    for index, fila in df_housing.iterrows():
        url_anuncio = fila['url']
        print(f"\n--- [{index + 1}/{total_filas}] Extrayendo anuncio ---")
        
        # Si el anuncio no tiene URL válida, guarda "Sin enlace" y salta al siguiente
        if pd.isna(url_anuncio) or url_anuncio == "Sin enlace":
            print("No hay enlace válido. Saltando...")
            descripciones_extraidas.append("Sin enlace")
            continue
            
        driver.get(url_anuncio)
        time.sleep(6) 
        
        # --- INICIO BLOQUE GENERADO CON IA ---
        # Ejecuta JS en la página para localizar y pulsar botones de "Leer más" / "Read more"
        try:
            driver.execute_script("""
                let botones = document.querySelectorAll('button, a, span');
                for (let b of botones) {
                    let texto = b.innerText.toLowerCase();
                    if (texto.includes('read more') || texto.includes('leer más') || texto.includes('mostrar más')) {
                        b.click();
                        break;
                    }
                }
            """)
            time.sleep(1) # Pausa para que se despliegue el texto oculto
            print("Botón de 'Leer más' detectado y pulsado.")
        except Exception:
            pass

        # Analiza el HTML y filtra todos los párrafos (<p>) con más de 50 caracteres
        html_crudo = driver.page_source
        soup2 = BeautifulSoup(html_crudo, "html.parser")
        textos_parrafos = [p.get_text().strip() for p in soup2.find_all("p") if len(p.get_text().strip()) > 50]
        
        # Selecciona el párrafo más largo asumiendo que corresponde a la descripción principal
        if textos_parrafos:
            descripcion_probable = max(textos_parrafos, key=len)
            print("¡Descripción capturada con éxito!")
        else:
            descripcion_probable = "No se encontró descripción"
            print("Aviso: No se encontró la descripción.")
        # --- FIN BLOQUE GENERADO CON IA ---
            
        descripciones_extraidas.append(descripcion_probable)

except Exception as e:
    # Si ocurre un fallo a mitad del proceso, rellena el resto para no perder lo ya extraído
    print(f"\nError en el bucle: {e}")
    while len(descripciones_extraidas) < total_filas:
        descripciones_extraidas.append("Error en extracción")

finally:
    # Cierra siempre Chrome al terminar o fallar
    driver.quit()
    print("\nNavegador cerrado.")

# Añade la nueva columna al DataFrame original y guarda el CSV final de Fase 2
print("\n3. Guardando los datos maestros en un nuevo archivo...")
df_housing['descripcion_profunda'] = descripciones_extraidas

df_housing.to_csv("housing_valencia_final.csv", index=False, encoding="utf-8-sig")
print("¡Fase 2 Completada! Archivo 'housing_valencia_final.csv' creado con éxito.")