from socket import *  # Importa las funciones de red para sockets TCP (Práctica L8)
import subprocess  # Ejecuta los módulos de scraping respetando el entorno Python
import sys  # Obtiene la ruta exacta del intérprete de Python activo
import os  # Comprueba que existan los archivos CSV necesarios
import io  # Captura los mensajes print() de modulo_limpieza_filtrado
from contextlib import redirect_stdout  # Redirige la salida de consola para enviarla al cliente
import pandas as pd  # Lee y filtra el dataset maestro limpio
import modulo_limpieza_filtrado as mlf  # Importa tu módulo real de Fase 3 igual que main.py

PUERTO = 10000
ARCHIVO_CSV = "dataset_master_valencia_limpio.csv"


def ejecutar_script(nombre_archivo):
    """Ejecuta un módulo de scraping respetando el entorno de Python actual."""
    lineas = [f"\n🚀 Ejecutando módulo: {nombre_archivo} ..."]
    resultado = subprocess.run([sys.executable, nombre_archivo])
    if resultado.returncode == 0:
        lineas.append(f"✅ {nombre_archivo} finalizado correctamente.")
    else:
        lineas.append(f"⚠️ {nombre_archivo} terminó con errores (código {resultado.returncode}).")
    return "\n".join(lineas)


# --- INICIO BLOQUE GENERADO CON IA ---
def filtrar_habitaciones_servidor(precio_str, ciudad_str, aire_str, gastos_str):
    """Replica exactamente el Buscador Interactivo (Opción 3 de main.py) con los 4 criterios."""
    if not os.path.exists(ARCHIVO_CSV):
        return f"❌ No se encuentra '{ARCHIVO_CSV}'. Ejecuta primero la Opción 2."

    df = pd.read_csv(ARCHIVO_CSV, encoding="utf-8-sig")

    # 1. Filtro de precio máximo
    if precio_str != "":
        try:
            precio_max = float(precio_str)
            df = df[df["precio"] <= precio_max]
        except ValueError:
            return "⚠️ Precio no válido. Introduce un número o pulsa Enter para no limitar."

    # 2. Filtro de ciudad
    if ciudad_str != "":
        df = df[df["ciudad"].astype(str).str.lower().str.contains(ciudad_str.lower(), na=False)]

    # 3. Filtro de aire acondicionado
    if aire_str.lower() == "s":
        df = df[df["aire_acondicionado"] == True]
    elif aire_str.lower() == "n":
        df = df[df["aire_acondicionado"] == False]

    # 4. Filtro de gastos incluidos
    if gastos_str.lower() == "s":
        df = df[df["gastos_incluidos"] == True]
    elif gastos_str.lower() == "n":
        df = df[df["gastos_incluidos"] == False]

    df = df.sort_values(by="precio", ascending=True)

    if df.empty:
        return "\n❌ No se encontraron habitaciones con esos criterios."

    salida = [f"\n🔎 Mostrando {len(df)} habitaciones (ordenadas por precio):\n"]
    for idx, (_, fila) in enumerate(df.iterrows(), start=1):
        aire_txt = "Sí" if fila["aire_acondicionado"] else "No"
        cama_txt = "Doble" if fila["cama_doble"] else "Individual/Otra"
        gastos_txt = "Incluidos" if fila["gastos_incluidos"] else "No incluidos"
        salida.append(
            f"{idx}. [{fila['fuente']}] {int(fila['precio'])} €/mes - {fila['ciudad']} ({fila['zona_calle']})\n"
            f"   Aire Acond.: {aire_txt} | Cama: {cama_txt} | Gastos: {gastos_txt}\n"
            f"   🔗 Enlace: {fila['url']}\n"
        )
    return "\n".join(salida)


def procesar_peticion(mensaje):
    """Ejecuta en el servidor la opción elegida por el cliente (formato COMANDO; param1; ...)."""
    partes = [p.strip() for p in mensaje.split(";")]
    comando = partes[0].upper()

    # Opción 1: Pipeline Completo
    if comando == "PIPELINE":
        logs = ["\n=== INICIANDO PIPELINE COMPLETO DE EXTRACCIÓN Y LIMPIEZA ==="]
        for script in [
            "scraper_housinganywhere.py",
            "scraper_idealista.py",
            "fase2_housing.py",
            "fase2_idealista.py",
        ]:
            logs.append(ejecutar_script(script))
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            mlf.limpiar_y_homogeneizar()
        logs.append(buffer.getvalue())
        logs.append("🎉 ¡Pipeline completo ejecutado con éxito!")
        return "\n".join(logs)

    # Opción 2: Limpieza, Integración y Homogeneización (Fase 3)
    elif comando == "LIMPIAR":
        try:
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                mlf.limpiar_y_homogeneizar()
            return "\n" + buffer.getvalue()
        except FileNotFoundError as e:
            return f"\n❌ Faltan los CSV de Fase 2 en esta carpeta para regenerar desde cero: {e}"

    # Opción 3: Buscador Interactivo (4 filtros exactos de main.py)
    elif comando == "FILTRAR":
        precio_str = partes[1] if len(partes) > 1 else ""
        ciudad_str = partes[2] if len(partes) > 2 else ""
        aire_str = partes[3] if len(partes) > 3 else ""
        gastos_str = partes[4] if len(partes) > 4 else ""
        return filtrar_habitaciones_servidor(precio_str, ciudad_str, aire_str, gastos_str)

    # Opción 4: Ver Resumen Comparativo (Idealista vs HousingAnywhere)
    elif comando == "RESUMEN":
        if not os.path.exists(ARCHIVO_CSV):
            return f"\n❌ No se encuentra '{ARCHIVO_CSV}' en esta carpeta."
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            mlf.mostrar_resumen_comparativo()
        return "\n" + buffer.getvalue()

    else:
        return "⚠️ Comando no reconocido. Usa: PIPELINE | LIMPIAR | FILTRAR; precio; ciudad; aire; gastos | RESUMEN"
# --- FIN BLOQUE GENERADO CON IA ---


# Servidor TCP (Práctica L8 ATD)
socket_servidor = socket(AF_INET, SOCK_STREAM)
socket_servidor.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
socket_servidor.bind(('', PUERTO))
socket_servidor.listen(5)

print(f"🟢 Servidor TCP activo en el puerto {PUERTO} (esperando conexiones de cliente.py)...")

try:
    while True:
        socket_conexion, direccion = socket_servidor.accept()
        print(f"📩 Petición desde {direccion}")

        recibido = socket_conexion.recv(4096).decode("utf-8").rstrip("\r\n")
        print(f"   Comando: '{recibido}'")

        respuesta = procesar_peticion(recibido)
        socket_conexion.sendall(respuesta.encode("utf-8"))
        socket_conexion.close()

except KeyboardInterrupt:
    print("\n🛑 Servidor detenido.")
finally:
    socket_servidor.close()