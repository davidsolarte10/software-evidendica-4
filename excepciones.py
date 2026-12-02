
# Descripción: Creamos todas las xcepciones personalizadas para el sistema de Software FJ.


class ErrorSoftwareFJ(Exception):
    """Clase base para todos los errores propios del sistema."""
    pass


class DatoInvalidoError(ErrorSoftwareFJ):
    """Se lanza cuando un dato ingresado no cumple con el formato o valor esperado."""
    pass


class ParametroFaltanteError(ErrorSoftwareFJ):
    """Se lanza cuando falta un dato obligatorio para crear un objeto o hacer una operación."""
    pass


class OperacionNoPermitidaError(ErrorSoftwareFJ):
    """Se lanza cuando se intenta realizar una acción que no está permitida en el estado actual."""
    pass


class ReservaInvalidaError(ErrorSoftwareFJ):
    """Se lanza cuando los datos o condiciones de una reserva son incorrectos."""
    pass


class ServicioNoDisponibleError(ErrorSoftwareFJ):
    """Se lanza cuando el servicio solicitado no está disponible para reservar."""
    pass


class CalculoInconsistenteError(ErrorSoftwareFJ):
    """Se lanza cuando el resultado de un costo o tarifa da un valor negativo o ilógico."""
    pass