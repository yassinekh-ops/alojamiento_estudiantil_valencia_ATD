from socket import *  # Importa las funciones estándar de sockets TCP

SERVIDOR_IP = "localhost"
SERVIDOR_PUERTO = 10000


def enviar_al_servidor(comando):
    """Abre conexión TCP con servidor.py, envía el comando y recibe toda la respuesta."""
    # Capa base de conexión TCP (Práctica 8): crea el socket, conecta y envía el comando
    socket_cliente = socket(AF_INET, SOCK_STREAM)
    try:
        socket_cliente.connect((SERVIDOR_IP, SERVIDOR_PUERTO))
        socket_cliente.sendall(comando.encode("utf-8"))

        # --- INICIO BLOQUE GENERADO CON IA ---
        # Recepción por bloques de 4096 bytes (4 KB) en bucle hasta EOF para evitar cortes en tablas largas
        fragmentos = []
        while True:
            datos = socket_cliente.recv(4096)
            if not datos:  # El servidor cerró la conexión (fin de transmisión)
                break
            fragmentos.append(datos.decode("utf-8"))

        return "".join(fragmentos)
        # --- FIN BLOQUE GENERADO CON IA ---

    except ConnectionRefusedError:
        return "\n❌ ERROR: No se puede conectar con el servidor. Arranca primero 'python3 servidor.py'."
    finally:
        socket_cliente.close()  # Cierra siempre el socket tras recibir la respuesta


def menu_principal():
    """Mismo menú interactivo de 5 opciones que main.py, ejecutando todo en remoto vía TCP."""
    while True:
        print("\n" + "=" * 70)
        print("  ANALIZADOR DE ALOJAMIENTO ESTUDIANTIL - VALENCIA (CLIENTE TCP)")
        print("  Proyecto Individual | Mohamed Yassine Khelifi")
        print("=" * 70)
        print("1. Ejecutar Pipeline Completo (Scraping Fases 1 y 2 + Limpieza)")
        print("2. Ejecutar Limpieza, Integración y Homogeneización (Fase 3)")
        print("3. Buscador Interactivo (Filtrar habitaciones por criterios)")
        print("4. Ver Resumen Comparativo (Idealista vs HousingAnywhere)")
        print("5. Salir")

        opcion = input("\nSelecciona una opción (1-5): ").strip()

        if opcion == "1":
            confirmacion = input("Aviso: El scraping completo puede tardar 30-45 min. ¿Continuar? (s/n): ").strip().lower()
            if confirmacion != "s":
                print("Operación cancelada. Volviendo al menú principal.")
            else:
                print(enviar_al_servidor("PIPELINE"))

        elif opcion == "2":
            print(enviar_al_servidor("LIMPIAR"))

        elif opcion == "3":
            print("\n--- BUSCADOR INTERACTIVO DE HABITACIONES ---")
            precio = input("Precio máximo mensual en € (pulsa Enter para no limitar): ").strip()
            ciudad = input("Ciudad (ej. Valencia, Burjassot - Enter para todas): ").strip()
            aire = input("¿Requiere aire acondicionado? (s/n - Enter para cualquiera): ").strip().lower()
            gastos = input("¿Gastos incluidos? (s/n - Enter para cualquiera): ").strip().lower()
            # Serializa los 4 filtros con el protocolo delimitado por ';'
            comando = f"FILTRAR; {precio}; {ciudad}; {aire}; {gastos}"
            print(enviar_al_servidor(comando))

        elif opcion == "4":
            print(enviar_al_servidor("RESUMEN"))

        elif opcion == "5":
            print("👋 Saliendo del programa...")
            break
        else:
            print("⚠️ Opción no válida. Por favor, elige un número del 1 al 5.")


if __name__ == "__main__":
    menu_principal()
