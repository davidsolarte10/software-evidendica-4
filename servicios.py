# Descripción: Creamos tres servicios derivados de Software FJ
# y el cálculo de costos con parámetros opcionales y validación.

from abc import abstractmethod
from entidades import EntidadGeneral
from excepciones import (
    CalculoInconsistenteError,
    DatoInvalidoError,
    ParametroFaltanteError,
    ServicioNoDisponibleError,
)


class Servicio(EntidadGeneral):
    """Clase abstracta base para los servicios ofrecidos por Software FJ."""

    def __init__(self, id_servicio: str, nombre: str, tarifa_base: float, disponible: bool = True):
        # Valido primero los parámetros del servicio.
        self.validar_parametros(nombre=nombre, tarifa_base=tarifa_base, disponible=disponible)
        super().__init__(id_servicio)
        self._nombre = str(nombre).strip()
        self._tarifa_base = float(tarifa_base)
        self._disponible = bool(disponible)

    @property
    def nombre(self) -> str:
        """Devuelve el nombre del servicio."""
        return self._nombre

    @property
    def tarifa_base(self) -> float:
        """Devuelve la tarifa base del servicio."""
        return self._tarifa_base

    @property
    def disponible(self) -> bool:
        """Indica si el servicio está disponible para reservar."""
        return self._disponible

    @disponible.setter
    def disponible(self, estado: bool):
        """Actualiza la disponibilidad del servicio validando que sea booleano."""
        if not isinstance(estado, bool):
            raise DatoInvalidoError("El estado de disponibilidad debe ser verdadero o falso (bool).")
        self._disponible = estado

    def verificar_disponibilidad(self):
        """Lanza una excepción si el servicio no está disponible."""
        if not self._disponible:
            raise ServicioNoDisponibleError(f"El servicio '{self._nombre}' no está disponible en este momento.")

    def validar_parametros(self, **kwargs):
        """Valida parámetros comunes de un servicio; puede extenderse en clases hijas."""
        nombre = kwargs.get("nombre")
        tarifa_base = kwargs.get("tarifa_base")
        disponible = kwargs.get("disponible", True)

        if nombre is None or not str(nombre).strip():
            raise ParametroFaltanteError("El nombre del servicio es obligatorio.")
        if tarifa_base is None:
            raise ParametroFaltanteError("La tarifa base del servicio es obligatoria.")
        if not isinstance(tarifa_base, (int, float)) or isinstance(tarifa_base, bool):
            raise DatoInvalidoError("La tarifa base debe ser un valor numérico.")
        if tarifa_base <= 0:
            raise CalculoInconsistenteError("La tarifa base debe ser mayor que cero.")
        if not isinstance(disponible, bool):
            raise DatoInvalidoError("La disponibilidad inicial debe ser un valor booleano.")

    def calcular_costo(self, cantidad: float, descuento_porcentaje: float = 0.0, impuesto_porcentaje: float = 0.0) -> float:
        """
        Calcula el costo total según la duración/cantidad y parámetros opcionales
        de descuento e impuesto (simula métodos sobrecargados con valores por defecto).
        """
        if not isinstance(cantidad, (int, float)) or isinstance(cantidad, bool) or cantidad <= 0:
            raise DatoInvalidoError("La cantidad o duración debe ser un número mayor que cero.")
        if descuento_porcentaje < 0 or descuento_porcentaje >= 100:
            raise CalculoInconsistenteError("El descuento debe estar entre 0 y menos del 100%.")
        if impuesto_porcentaje < 0:
            raise CalculoInconsistenteError("El impuesto no puede ser negativo.")

        subtotal = self._calcular_subtotal(cantidad)
        con_descuento = subtotal * (1 - (descuento_porcentaje / 100))
        total = con_descuento * (1 + (impuesto_porcentaje / 100))

        # Verifico que el cálculo final sea consistente.
        if total < 0:
            raise CalculoInconsistenteError("El costo calculado resultó negativo e inconsistente.")

        return round(float(total), 2)

    @abstractmethod
    def _calcular_subtotal(self, cantidad: float) -> float:
        """Cada servicio define cómo calcula su subtotal según su tipo."""
        pass

    @abstractmethod
    def describir(self) -> str:
        """Devuelve una descripción detallada del servicio."""
        pass

    def resumen(self) -> str:
        """Implementa el método abstracto de EntidadGeneral."""
        estado_texto = "Disponible" if self._disponible else "No disponible"
        return f"Servicio [{self.id_entidad}] - {self.nombre} (${self.tarifa_base}) [{estado_texto}]"


class ReservaSala(Servicio):
    """Servicio derivado para reserva de salas de reuniones o capacitación."""

    def __init__(self, id_servicio: str, nombre: str, tarifa_base: float, capacidad_personas: int, disponible: bool = True):
        if capacidad_personas is None:
            raise ParametroFaltanteError("La capacidad de la sala es obligatoria.")
        if not isinstance(capacidad_personas, int) or isinstance(capacidad_personas, bool) or capacidad_personas <= 0:
            raise DatoInvalidoError("La capacidad de la sala debe ser un entero mayor que cero.")
        super().__init__(id_servicio, nombre, tarifa_base, disponible)
        self._capacidad_personas = capacidad_personas

    @property
    def capacidad_personas(self) -> int:
        return self._capacidad_personas

    def _calcular_subtotal(self, cantidad: float) -> float:
        """En salas, la cantidad representa horas de uso."""
        return self._tarifa_base * cantidad

    def describir(self) -> str:
        """Sobrescribe describir() para mostrar detalles de la sala."""
        return (
            f"Reserva de Sala '{self.nombre}' (Capacidad: {self._capacidad_personas} personas, "
            f"Tarifa/hora: ${self.tarifa_base})."
        )


class AlquilerEquipo(Servicio):
    """Servicio derivado para alquiler de equipos tecnológicos."""

    def __init__(self, id_servicio: str, nombre: str, tarifa_base: float, tipo_equipo: str, disponible: bool = True):
        if not tipo_equipo or not str(tipo_equipo).strip():
            raise ParametroFaltanteError("El tipo de equipo es obligatorio.")
        super().__init__(id_servicio, nombre, tarifa_base, disponible)
        self._tipo_equipo = str(tipo_equipo).strip()

    @property
    def tipo_equipo(self) -> str:
        return self._tipo_equipo

    def _calcular_subtotal(self, cantidad: float) -> float:
        """En alquiler de equipos, la cantidad representa días de alquiler."""
        return self._tarifa_base * cantidad

    def describir(self) -> str:
        """Sobrescribe describir() para mostrar detalles del equipo."""
        return (
            f"Alquiler de Equipo '{self.nombre}' (Tipo: {self._tipo_equipo}, "
            f"Tarifa/día: ${self.tarifa_base})."
        )


class AsesoriaEspecializada(Servicio):
    """Servicio derivado para asesorías técnicas o de software especializadas."""

    def __init__(self, id_servicio: str, nombre: str, tarifa_base: float, area_especialidad: str, disponible: bool = True):
        if not area_especialidad or not str(area_especialidad).strip():
            raise ParametroFaltanteError("El área de especialidad es obligatoria.")
        super().__init__(id_servicio, nombre, tarifa_base, disponible)
        self._area_especialidad = str(area_especialidad).strip()

    @property
    def area_especialidad(self) -> str:
        return self._area_especialidad

    def _calcular_subtotal(self, cantidad: float) -> float:
        """En asesorías, la cantidad representa horas/sesiones de asesoría."""
        return self._tarifa_base * cantidad

    def describir(self) -> str:
        """Sobrescribe describir() para mostrar detalles de la asesoría."""
        return (
            f"Asesoría Especializada '{self.nombre}' (Área: {self._area_especialidad}, "
            f"Tarifa/sesión: ${self.tarifa_base})."
        )