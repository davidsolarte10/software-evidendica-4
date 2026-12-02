# Descripción: Clase Reserva para gestionar cliente, servicio, duración,
# estado y operaciones de confirmar, cancelar y procesar con manejo de excepciones.

from entidades import Cliente, EntidadGeneral
from excepciones import (
    CalculoInconsistenteError,
    DatoInvalidoError,
    ErrorSoftwareFJ,
    OperacionNoPermitidaError,
    ParametroFaltanteError,
    ReservaInvalidaError,
)
from servicios import Servicio


class Reserva(EntidadGeneral):
    """Representa una reserva de un servicio realizada por un cliente en Software FJ."""

    ESTADOS_VALIDOS = ("PENDIENTE", "CONFIRMADA", "CANCELADA", "PROCESADA")

    def __init__(self, id_reserva: str, cliente: Cliente, servicio: Servicio, duracion: float):
        # Llamo al constructor de EntidadGeneral para validar y guardar el ID.
        super().__init__(id_reserva)

        # Valido que el cliente exista y sea una instancia válida de Cliente.
        if cliente is None:
            raise ParametroFaltanteError("La reserva requiere un cliente.")
        if not isinstance(cliente, Cliente):
            raise DatoInvalidoError("El cliente asignado a la reserva no es válido.")

        # Valido que el servicio exista y sea una instancia válida de Servicio.
        if servicio is None:
            raise ParametroFaltanteError("La reserva requiere un servicio.")
        if not isinstance(servicio, Servicio):
            raise DatoInvalidoError("El servicio asignado a la reserva no es válido.")

        # Valido que la duración sea un número positivo.
        if duracion is None:
            raise ParametroFaltanteError("La duración de la reserva es obligatoria.")
        if not isinstance(duracion, (int, float)) or isinstance(duracion, bool) or duracion <= 0:
            raise ReservaInvalidaError("La duración de la reserva debe ser mayor que cero.")

        self._cliente = cliente
        self._servicio = servicio
        self._duracion = float(duracion)
        self._estado = "PENDIENTE"
        self._costo_total = 0.0

    @property
    def cliente(self) -> Cliente:
        return self._cliente

    @property
    def servicio(self) -> Servicio:
        return self._servicio

    @property
    def duracion(self) -> float:
        return self._duracion

    @property
    def estado(self) -> str:
        return self._estado

    @property
    def costo_total(self) -> float:
        return self._costo_total

    def confirmar(self, descuento_porcentaje: float = 0.0, impuesto_porcentaje: float = 0.0) -> float:
        """Confirma la reserva verificando disponibilidad y calculando el costo."""
        if self._estado == "CANCELADA":
            raise OperacionNoPermitidaError(f"No se puede confirmar la reserva '{self.id_entidad}' porque está cancelada.")
        if self._estado == "PROCESADA":
            raise OperacionNoPermitidaError(f"La reserva '{self.id_entidad}' ya fue procesada.")

        try:
            # Compruebo si el servicio sigue disponible antes de confirmar.
            self._servicio.verificar_disponibilidad()
            costo = self._servicio.calcular_costo(
                cantidad=self._duracion,
                descuento_porcentaje=descuento_porcentaje,
                impuesto_porcentaje=impuesto_porcentaje,
            )
        except ErrorSoftwareFJ as error_origen:
            # Encadeno la excepción original para conservar la causa exacta del fallo.
            raise ReservaInvalidaError(
                f"No fue posible confirmar la reserva '{self.id_entidad}'."
            ) from error_origen

        self._costo_total = costo
        self._estado = "CONFIRMADA"
        return self._costo_total

    def cancelar(self, motivo: str = "Sin motivo especificado"):
        """Cancela la reserva si su estado actual lo permite."""
        if self._estado == "PROCESADA":
            raise OperacionNoPermitidaError(
                f"No se puede cancelar la reserva '{self.id_entidad}' porque ya fue procesada."
            )
        if self._estado == "CANCELADA":
            raise OperacionNoPermitidaError(f"La reserva '{self.id_entidad}' ya se encuentra cancelada.")

        self._estado = "CANCELADA"
        self._motivo_cancelacion = motivo

    def procesar(self, descuento_porcentaje: float = 0.0, impuesto_porcentaje: float = 0.0) -> float:
        """Procesa definitivamente la reserva y deja su costo final validado."""
        if self._estado == "CANCELADA":
            raise OperacionNoPermitidaError(
                f"No se puede procesar la reserva '{self.id_entidad}' porque está cancelada."
            )
        if self._estado == "PROCESADA":
            raise OperacionNoPermitidaError(f"La reserva '{self.id_entidad}' ya fue procesada anteriormente.")

        try:
            if self._estado == "PENDIENTE":
                self.confirmar(
                    descuento_porcentaje=descuento_porcentaje,
                    impuesto_porcentaje=impuesto_porcentaje,
                )
            else:
                # Si ya estaba confirmada, recalculo con los parámetros indicados.
                self._costo_total = self._servicio.calcular_costo(
                    cantidad=self._duracion,
                    descuento_porcentaje=descuento_porcentaje,
                    impuesto_porcentaje=impuesto_porcentaje,
                )

            if self._costo_total <= 0:
                raise CalculoInconsistenteError("El costo total de una reserva procesada debe ser mayor que cero.")

            self._estado = "PROCESADA"
            return self._costo_total
        except ErrorSoftwareFJ as error_origen:
            raise ReservaInvalidaError(
                f"Error al procesar la reserva '{self.id_entidad}'."
            ) from error_origen

    def resumen(self) -> str:
        """Implementa el método abstracto de EntidadGeneral."""
        return (
            f"Reserva [{self.id_entidad}] | Estado: {self._estado} | "
            f"Cliente: {self._cliente.nombre} | Servicio: {self._servicio.nombre} | "
            f"Duración: {self._duracion} | Total: ${self._costo_total}"
        )