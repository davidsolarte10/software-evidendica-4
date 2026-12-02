# Descripción:Creamos la Clase abstracta general y clase Cliente con encapsulación y validaciones.

from abc import ABC, abstractmethod
from excepciones import DatoInvalidoError, ParametroFaltanteError


class EntidadGeneral(ABC):
    """Clase abstracta base para entidades generales del sistema de Software FJ."""

    def __init__(self, id_entidad: str):
        # Valido que el ID no venga vacío ni solo con espacios.
        if not id_entidad or not str(id_entidad).strip():
            raise ParametroFaltanteError("El ID de la entidad es obligatorio.")
        self._id_entidad = str(id_entidad).strip()

    @property
    def id_entidad(self) -> str:
        """Permite consultar el ID de forma segura."""
        return self._id_entidad

    @abstractmethod
    def resumen(self) -> str:
        """Método obligatorio que cada clase hija debe implementar."""
        pass


class Cliente(EntidadGeneral):
    """Representa un cliente de Software FJ con datos encapsulados y validados."""

    def __init__(self, id_cliente: str, nombre: str, correo: str, telefono: str):
        # Llamo al constructor de la clase padre (EntidadGeneral).
        super().__init__(id_cliente)
        # Uso los setters para que apliquen las validaciones desde el inicio.
        self.nombre = nombre
        self.correo = correo
        self.telefono = telefono

    @property
    def nombre(self) -> str:
        """Devuelve el nombre del cliente."""
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str):
        """Valida y guarda el nombre del cliente."""
        if valor is None or not str(valor).strip():
            raise ParametroFaltanteError("El nombre del cliente es obligatorio.")
        nombre_limpio = str(valor).strip()
        if len(nombre_limpio) < 2:
            raise DatoInvalidoError("El nombre del cliente debe tener al menos 2 caracteres.")
        self._nombre = nombre_limpio

    @property
    def correo(self) -> str:
        """Devuelve el correo electrónico del cliente."""
        return self._correo

    @correo.setter
    def correo(self, valor: str):
        """Valida que el correo exista y tenga un formato básico válido."""
        if valor is None or not str(valor).strip():
            raise ParametroFaltanteError("El correo del cliente es obligatorio.")
        correo_limpio = str(valor).strip()
        if "@" not in correo_limpio or "." not in correo_limpio.split("@")[-1]:
            raise DatoInvalidoError(f"Correo electrónico inválido: '{correo_limpio}'.")
        self._correo = correo_limpio

    @property
    def telefono(self) -> str:
        """Devuelve el teléfono del cliente."""
        return self._telefono

    @telefono.setter
    def telefono(self, valor: str):
        """Valida que el teléfono tenga dígitos suficientes."""
        if valor is None or not str(valor).strip():
            raise ParametroFaltanteError("El teléfono del cliente es obligatorio.")
        telefono_limpio = str(valor).strip()
        if not telefono_limpio.isdigit() or len(telefono_limpio) < 7:
            raise DatoInvalidoError(f"Teléfono inválido: '{telefono_limpio}'. Debe tener al menos 7 dígitos.")
        self._telefono = telefono_limpio

    def resumen(self) -> str:
        """Devuelve un texto claro con los datos del cliente."""
        return (
            f"Cliente [{self.id_entidad}] - Nombre: {self.nombre} | "
            f"Correo: {self.correo} | Teléfono: {self.telefono}"
        )