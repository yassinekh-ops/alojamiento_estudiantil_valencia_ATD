from socket import *  # Importa las funciones de red para sockets TCP
import subprocess  # Ejecuta los módulos de scraping respetando el entorno Python
import sys  # Obtiene la ruta exacta del intérprete de Python activo
import os  # Comprueba que existan los archivos CSV necesarios
import io  # Crea un búfer en memoria RAM (StringIO) para capturar salidas de consola
from contextlib import redirect_stdout  # Redirige los print() de Fase 3 a memoria para enviarlos por red
import pandas as pd  # Lee y filtra el dataset maestro limpio
import modulo_limpieza_filtrado as mlf  # Importa el módulo de Fase 3 igual que main.py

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


def filtrar_habitaciones_servidor(precio_str, ciudad_str, aire_str, gastos_str):
    """Replica el Buscador Interactivo (Opción 3 de main.py) devolviendo el resultado como texto."""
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

    # Construye el listado en una lista de texto para enviarlo completo por el socket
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
    # --- INICIO BLOQUE GENERADO CON IA ---
    # Protocolo de comandos delimitado por ';' para extraer la acción y sus parámetros
    partes = [p.strip() for p in mensaje.split(";")]
    comando = partes[0].upper()
    # --- FIN BLOQUE GENERADO CON IA ---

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

        # --- INICIO BLOQUE GENERADO CON IA ---
        # Desvía los print() de Fase 3 a un búfer en memoria RAM (StringIO) sin modificar mlf
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            mlf.limpiar_y_homogeneizar()
        logs.append(buffer.getvalue())
        # --- FIN BLOQUE GENERADO CON IA ---

        logs.append("🎉 ¡Pipeline completo ejecutado con éxito!")
        return "\n".join(logs)

    # Opción 2: Limpieza, Integración y Homogeneización (Fase 3)
    elif comando == "LIMPIAR":
        try:
            # --- INICIO BLOQUE GENERADO CON IA ---
            # Captura en memoria RAM los mensajes print() de Fase 3 para devolverlos por red
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                mlf.limpiar_y_homogeneizar()
            return "\n" + buffer.getvalue()
            # --- FIN BLOQUE GENERADO CON IA ---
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

        # --- INICIO BLOQUE GENERADO CON IA ---
        # Intercepta en memoria RAM la tabla comparativa de Pandas para enviarla al cliente
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            mlf.mostrar_resumen_comparativo()
        return "\n" + buffer.getvalue()
        # --- FIN BLOQUE GENERADO CON IA ---

    else:
        return "⚠️ Comando no reconocido. Usa: PIPELINE | LIMPIAR | FILTRAR; precio; ciudad; aire; gastos | RESUMEN"


# --- Capa de Red TCP (base de la Práctica 8) ---
socket_servidor = socket(AF_INET, SOCK_STREAM)  # Crea socket IPv4 orientado a conexión TCP
socket_servidor.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)  # Permite reutilizar el puerto al reiniciar
socket_servidor.bind(('', PUERTO))  # Escucha en todas las interfaces de red en el puerto 10000
socket_servidor.listen(5)  # Cola máxima de hasta 5 conexiones simultáneas en espera

print(f"🟢 Servidor TCP activo en el puerto {PUERTO} (esperando conexiones de cliente.py)...")

try:
    while True:
        # Acepta una conexión entrante y crea un socket dedicado para ese cliente
        socket_conexion, direccion = socket_servidor.accept()
        print(f"📩 Petición desde {direccion}")

        # Recibe el comando en UTF-8 y limpia saltos de línea (compatible con cliente.py y telnet)
        recibido = socket_conexion.recv(4096).decode("utf-8").rstrip("\r\n")
        print(f"   Comando: '{recibido}'")

        # Procesa el comando, envía la respuesta íntegra con sendall() y cierra la conexión del cliente
        respuesta = procesar_peticion(recibido)
        socket_conexion.sendall(respuesta.encode("utf-8"))
        socket_conexion.close()

except KeyboardInterrupt:
    print("\n🛑 Servidor detenido.")
finally:
    socket_servidor.close()  # Libera siempre el puerto 10000 al detener el servidor
