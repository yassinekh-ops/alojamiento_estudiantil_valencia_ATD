import pandas as pd
import time
import random
from bs4 import BeautifulSoup # Analiza (parsea) el código HTML para buscar etiquetas y extraer textos.
from selenium.webdriver.common.by import By # Indica cómo localizar elementos en la web (por etiqueta, XPath, clase, etc.).

# Lee el CSV generado en la Fase 1 de Idealista para obtener las URLs
print("1. Leyendo el archivo CSV de Idealista...")
df_idealista = pd.read_csv("idealista_valencia_completo.csv", encoding="utf-8")
total_filas = len(df_idealista)

print("\n2. Arrancando Chrome en modo INDETECTABLE...")

# --- INICIO BLOQUE GENERADO CON IA ---
# Arranca undetected_chromedriver, que parchea Chrome automáticamente para esquivar anti-bots (DataDome)
import undetected_chromedriver as uc # Versión modificada de Selenium que oculta huellas de bot ante protecciones como DataDome.
opciones = uc.ChromeOptions()
driver = uc.Chrome(options=opciones)
# --- FIN BLOQUE GENERADO CON IA ---

# Lista donde se guardarán las descripciones completas en el mismo orden del CSV
descripciones_extraidas = []

try:
    # Recorre cada anuncio fila por fila
    for index, fila in df_idealista.iterrows():
        url_anuncio = fila['url']
        print(f"\n--- [{index + 1}/{total_filas}] Extrayendo anuncio ---")
        
        # Si no hay enlace válido, guarda el aviso y pasa al siguiente anuncio
        if pd.isna(url_anuncio) or url_anuncio == "Sin enlace":
            descripciones_extraidas.append("Sin enlace")
            continue
            
        driver.get(url_anuncio)
        
        # Pausa aleatoria entre 10.5 y 18.2 segundos para evitar patrones predecibles de bot
        espera_humana = random.uniform(10.5, 18.2)
        print(f"Esperando {espera_humana:.1f} segundos...")
        time.sleep(espera_humana)
        
        # Scroll suave para simular lectura humana
        driver.execute_script("window.scrollBy(0, 400);")
        time.sleep(1)
        
        # --- INICIO BLOQUE GENERADO CON IA ---
        # Ejecuta JS en la página para localizar y pulsar botones de "Leer más" o "Texto completo"
        try:
            driver.execute_script("""
                let botones = document.querySelectorAll('button, a, span, div');
                for (let b of botones) {
                    let texto = b.innerText.toLowerCase();
                    if (texto.includes('leer más') || texto.includes('read more') || texto.includes('texto completo')) {
                        b.click();
                        break;
                    }
                }
            """)
            time.sleep(1.5) # Espera a que se despliegue el texto oculto
        except Exception:
            pass
# --- FIN BLOQUE GENERADO CON IA ---

        # Extrae el HTML y busca párrafos (<p>) o bloques (<div>) con más de 100 caracteres
        html_crudo = driver.page_source
        soup2 = BeautifulSoup(html_crudo, "html.parser")
        textos_candidatos = [etiqueta.get_text().strip() for etiqueta in soup2.find_all(["p", "div"]) if len(etiqueta.get_text().strip()) > 100]
        
        # Selecciona el bloque de texto más largo asumiendo que es la descripción principal
        if textos_candidatos:
            descripcion_probable = max(textos_candidatos, key=len)
            print("¡Descripción capturada con éxito!")
        else:
            descripcion_probable = "No se encontró descripción"
            print("Aviso: No se encontró la descripción.")

        descripciones_extraidas.append(descripcion_probable)

except Exception as e:
    # Si ocurre un error o bloqueo a mitad, rellena el resto para no perder lo extraído
    print(f"\nError en el bucle: {e}")
    while len(descripciones_extraidas) < total_filas:
        descripciones_extraidas.append("Error en extracción")

finally:
    # Cierra siempre el navegador al terminar o fallar
    driver.quit()
    print("\nNavegador cerrado.")

# Añade la columna con las descripciones profundas y exporta el CSV final
df_idealista['descripcion_profunda'] = descripciones_extraidas
df_idealista.to_csv("idealista_valencia_final.csv", index=False, encoding="utf-8-sig")
print("¡Fase 2 de Idealista Completada! Archivo 'idealista_valencia_final.csv' creado.")