# Descripción: Creamos la entrada del Software FJ. Configura el archivo de logs,
# gestiona listas en memoria y simula más de 10 operaciones válidas e inválidas.

import logging
from entidades import Cliente
from excepciones import ErrorSoftwareFJ
from reservas import Reserva
from servicios import AlquilerEquipo, AsesoriaEspecializada, ReservaSala


def configurar_logger(archivo_log: str = "software_fj.log") -> logging.Logger:
    """Configura y devuelve un logger para guardar eventos y errores en un archivo."""
    logger = logging.getLogger("SoftwareFJLogger")
    logger.setLevel(logging.INFO)

    # Evito duplicar manejadores si se vuelve a llamar la función.
    if not logger.handlers:
        formato = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

        # Manejador para guardar en archivo de texto/log.
        manejador_archivo = logging.FileHandler(archivo_log, mode="w", encoding="utf-8")
        manejador_archivo.setFormatter(formato)
        logger.addHandler(manejador_archivo)

        # Manejador para ver también los mensajes en la consola.
        manejador_consola = logging.StreamHandler()
        manejador_consola.setFormatter(formato)
        logger.addHandler(manejador_consola)

    return logger


def registrar_excepcion_encadenada(logger: logging.Logger, contexto: str, exc: BaseException):
    """Registra una excepción y, si existe, también la excepción original encadenada."""
    if exc.__cause__ is not None:
        logger.error(
            f"{contexto} -> Error principal ({type(exc).__name__}): {exc} "
            f"| Causa original ({type(exc.__cause__).__name__}): {exc.__cause__}"
        )
    else:
        logger.error(f"{contexto} -> Error ({type(exc).__name__}): {exc}")


def ejecutar_simulacion():
    """Ejecuta 12 operaciones completas para probar el sistema sin base de datos."""
    logger = configurar_logger("software_fj.log")
    logger.info("=== INICIO DE SIMULACIÓN - SISTEMA SOFTWARE FJ ===")

    # Listas en memoria (sin usar base de datos).
    clientes = []
    servicios = []
    reservas = []
    operaciones_completadas = 0

    def ejecutar_operacion(numero: int, descripcion: str, accion):
        """Ejecuta una operación usando try / except / else / finally."""
        nonlocal operaciones_completadas
        logger.info(f"--- Operación #{numero}: {descripcion} ---")
        try:
            resultado = accion()
        except ErrorSoftwareFJ as err:
            registrar_excepcion_encadenada(logger, f"Fallo en Operación #{numero}", err)
        except Exception as err:
            logger.error(f"Error inesperado en Operación #{numero} ({type(err).__name__}): {err}")
        else:
            # Este bloque se ejecuta solo si NO hubo excepciones en try.
            logger.info(f"Operación #{numero} exitosa: {resultado}")
        finally:
            # Este bloque siempre se ejecuta, haya habido error o no.
            operaciones_completadas += 1
            logger.info(f"Fin de intento de Operación #{numero} (Total corridas: {operaciones_completadas}).")

    # 1. Registro válido de cliente.
    def op1():
        c1 = Cliente("CLI-01", "Laura Gómez", "laura.gomez@correo.com", "3104567890")
        clientes.append(c1)
        return c1.resumen()

    # 2. Registro inválido de cliente (correo sin formato correcto).
    def op2():
        c_malo = Cliente("CLI-02", "Carlos Ruiz", "carlos_sin_arroba.com", "3112223344")
        clientes.append(c_malo)
        return c_malo.resumen()

    # 3. Registro válido de segundo cliente.
    def op3():
        c2 = Cliente("CLI-03", "Andrés Pérez", "andres.perez@empresa.co", "3209876543")
        clientes.append(c2)
        return c2.resumen()

    # 4. Registro inválido de cliente (falta nombre).
    def op4():
        c_vacio = Cliente("CLI-04", "   ", "valido@correo.com", "3150001122")
        clientes.append(c_vacio)
        return c_vacio.resumen()

    # 5. Creación correcta de servicio: Reserva de sala.
    def op5():
        s1 = ReservaSala("SRV-01", "Sala Ejecutiva A", 50000, 12, disponible=True)
        servicios.append(s1)
        return s1.describir()

    # 6. Creación correcta de servicio: Alquiler de equipo.
    def op6():
        s2 = AlquilerEquipo("SRV-02", "Proyector HD", 35000, "Audiovisual", disponible=True)
        servicios.append(s2)
        return s2.describir()

    # 7. Creación correcta de servicio: Asesoría especializada (inicialmente no disponible).
    def op7():
        s3 = AsesoriaEspecializada("SRV-03", "Consultoría Cloud", 120000, "Arquitectura", disponible=False)
        servicios.append(s3)
        return s3.describir()

    # 8. Creación incorrecta de servicio (tarifa negativa -> cálculo inconsistente).
    def op8():
        s_malo = ReservaSala("SRV-04", "Sala Beta", -15000, 8, disponible=True)
        servicios.append(s_malo)
        return s_malo.describir()

    # 9. Reserva exitosa y procesada con descuento e impuesto opcionales (sobrecarga/variante).
    def op9():
        r1 = Reserva("RES-01", clientes[0], servicios[0], duracion=3)
        total = r1.procesar(descuento_porcentaje=10.0, impuesto_porcentaje=19.0)
        reservas.append(r1)
        return f"{r1.resumen()} | Costo con 10% desc y 19% IVA: ${total}"

    # 10. Reserva fallida porque el servicio no está disponible (excepción encadenada).
    def op10():
        r2 = Reserva("RES-02", clientes[0], servicios[2], duracion=2)
        r2.confirmar()
        reservas.append(r2)
        return r2.resumen()

    # 11. Reserva exitosa que luego se cancela de forma válida.
    def op11():
        r3 = Reserva("RES-03", clientes[1], servicios[1], duracion=2)
        r3.confirmar()
        r3.cancelar("Cambio de fecha del cliente")
        reservas.append(r3)
        return r3.resumen()

    # 12. Intento de cancelar una reserva ya procesada (operación no permitida).
    def op12():
        reservas[0].cancelar("Intentar cancelar reserva ya procesada")
        return reservas[0].resumen()

    operaciones = [
        (1, "Registrar cliente válido (Laura Gómez)", op1),
        (2, "Intentar registrar cliente con correo inválido", op2),
        (3, "Registrar cliente válido (Andrés Pérez)", op3),
        (4, "Intentar registrar cliente sin nombre", op4),
        (5, "Crear servicio ReservaSala válido", op5),
        (6, "Crear servicio AlquilerEquipo válido", op6),
        (7, "Crear servicio AsesoriaEspecializada no disponible", op7),
        (8, "Intentar crear servicio con tarifa negativa", op8),
        (9, "Crear y procesar reserva válida con descuento e impuesto", op9),
        (10, "Intentar confirmar reserva de servicio no disponible", op10),
        (11, "Crear reserva válida y cancelarla", op11),
        (12, "Intentar cancelar una reserva ya procesada", op12),
    ]

    for num, desc, func in operaciones:
        ejecutar_operacion(num, desc, func)

    logger.info("=== RESUMEN FINAL DEL SISTEMA SOFTWARE FJ ===")
    logger.info(f"Clientes registrados en memoria: {len(clientes)}")
    logger.info(f"Servicios registrados en memoria: {len(servicios)}")
    logger.info(f"Reservas registradas en memoria: {len(reservas)}")
    logger.info(f"Operaciones ejecutadas sin detener el programa: {operaciones_completadas}")


if __name__ == "__main__":
    ejecutar_simulacion()