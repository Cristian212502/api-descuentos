"""
custom_discounts.py
===================
Lógica de descuentos personalizados para el proyecto de pruebas de software.
PUJ Cali — Modelado y Verificación

Funcionalidades implementadas:
  F1 — Descuento por cantidad de ítems en el carrito
  F2 — Descuento por método de pago
  F3 — Descuento por primera compra
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from typing import Optional


# ---------------------------------------------------------------------------
# Enums y constantes
# ---------------------------------------------------------------------------

class MetodoPago(str, Enum):
    DEBITO = "debito"
    TRANSFERENCIA = "transferencia"
    CREDITO = "credito"
    EFECTIVO = "efectivo"


# Tabla F1: cantidad → porcentaje de descuento
DESCUENTO_POR_CANTIDAD = [
    (10, Decimal("20")),   # 10 o más ítems → 20%
    (6,  Decimal("15")),   # 6 a 9 ítems    → 15%
    (3,  Decimal("10")),   # 3 a 5 ítems    → 10%
    (1,  Decimal("0")),    # 1 a 2 ítems    → 0%
]

# Tabla F2: método de pago → porcentaje de descuento
DESCUENTO_POR_METODO_PAGO = {
    MetodoPago.DEBITO:        Decimal("5"),
    MetodoPago.TRANSFERENCIA: Decimal("7"),
    MetodoPago.CREDITO:       Decimal("0"),
    MetodoPago.EFECTIVO:      Decimal("3"),
}

MONTO_MINIMO_F2 = Decimal("50000")   # COP
DESCUENTO_PRIMERA_COMPRA = Decimal("15")
DIAS_VALIDEZ_PRIMERA_COMPRA = 7


# ---------------------------------------------------------------------------
# Excepciones de negocio
# ---------------------------------------------------------------------------

class DescuentoNoAplicable(Exception):
    """Se lanza cuando un descuento no puede aplicarse según las reglas de negocio."""
    pass


# ---------------------------------------------------------------------------
# Dataclass de resultado
# ---------------------------------------------------------------------------

@dataclass
class ResultadoDescuento:
    aplica: bool
    porcentaje: Decimal          # 0-100
    monto_descuento: Decimal     # en la misma moneda que total_carrito
    total_final: Decimal
    mensaje: str


# ---------------------------------------------------------------------------
# F1 — Descuento por cantidad de ítems
# ---------------------------------------------------------------------------

def calcular_descuento_por_cantidad(
    cantidad_items: int,
    total_carrito: Decimal,
    misma_categoria: bool,
    tiene_cupon: bool,
) -> ResultadoDescuento:
    """
    Aplica descuento escalonado según la cantidad de ítems en el carrito.

    Reglas de negocio:
      - Solo aplica si todos los ítems son de la misma categoría.
      - No acumulable con cupones activos.
      - Escala: 1-2 → 0%, 3-5 → 10%, 6-9 → 15%, 10+ → 20%

    Args:
        cantidad_items:  Número de ítems en el carrito (entero ≥ 1).
        total_carrito:   Valor total del carrito antes de descuento.
        misma_categoria: True si todos los ítems pertenecen a la misma categoría.
        tiene_cupon:     True si el usuario tiene un cupón aplicado.

    Returns:
        ResultadoDescuento con los cálculos aplicados.

    Raises:
        DescuentoNoAplicable: Si las reglas de negocio impiden la aplicación.
        ValueError: Si los argumentos tienen valores inválidos.
    """
    # Validaciones de entrada
    if not isinstance(cantidad_items, int) or cantidad_items < 1:
        raise ValueError("La cantidad de ítems debe ser un entero mayor o igual a 1.")
    if total_carrito < Decimal("0"):
        raise ValueError("El total del carrito no puede ser negativo.")

    # Regla: misma categoría
    if not misma_categoria:
        raise DescuentoNoAplicable(
            "El descuento por cantidad solo aplica a productos de una misma categoría."
        )

    # Regla: no acumulable con cupones
    if tiene_cupon:
        raise DescuentoNoAplicable(
            "El descuento por cantidad no es acumulable con cupones."
        )

    # Determinar porcentaje según escala
    porcentaje = Decimal("0")
    for minimo, pct in DESCUENTO_POR_CANTIDAD:
        if cantidad_items >= minimo:
            porcentaje = pct
            break

    monto_descuento = (total_carrito * porcentaje / Decimal("100")).quantize(
        Decimal("0.01")
    )
    total_final = total_carrito - monto_descuento

    return ResultadoDescuento(
        aplica=porcentaje > 0,
        porcentaje=porcentaje,
        monto_descuento=monto_descuento,
        total_final=total_final,
        mensaje=f"Descuento por cantidad ({cantidad_items} ítems): {porcentaje}%",
    )


# ---------------------------------------------------------------------------
# F2 — Descuento por método de pago
# ---------------------------------------------------------------------------

def calcular_descuento_por_metodo_pago(
    metodo_pago: MetodoPago,
    total_carrito: Decimal,
    descuento_cantidad_aplicado: bool,
) -> ResultadoDescuento:
    """
    Aplica descuento según el método de pago seleccionado.

    Reglas de negocio:
      - El carrito debe superar $50.000 COP.
      - No acumulable con el descuento por cantidad (F1).
      - Débito: 5%, Transferencia: 7%, Crédito: 0%, Efectivo: 3%.

    Args:
        metodo_pago:                 Método de pago elegido (MetodoPago enum).
        total_carrito:               Valor total del carrito antes de descuento.
        descuento_cantidad_aplicado: True si F1 ya fue aplicado.

    Returns:
        ResultadoDescuento con los cálculos aplicados.

    Raises:
        DescuentoNoAplicable: Si las reglas de negocio impiden la aplicación.
        ValueError: Si los argumentos tienen valores inválidos.
    """
    if not isinstance(metodo_pago, MetodoPago):
        raise ValueError(f"Método de pago inválido: {metodo_pago}.")
    if total_carrito < Decimal("0"):
        raise ValueError("El total del carrito no puede ser negativo.")

    # Regla: monto mínimo
    if total_carrito < MONTO_MINIMO_F2:
        raise DescuentoNoAplicable(
            f"El descuento por método de pago solo aplica para carritos "
            f"superiores a ${MONTO_MINIMO_F2:,.0f} COP. "
            f"Total actual: ${total_carrito:,.0f} COP."
        )

    # Regla: no acumulable con F1
    if descuento_cantidad_aplicado:
        raise DescuentoNoAplicable(
            "El descuento por método de pago no es acumulable "
            "con el descuento por cantidad."
        )

    porcentaje = DESCUENTO_POR_METODO_PAGO[metodo_pago]
    monto_descuento = (total_carrito * porcentaje / Decimal("100")).quantize(
        Decimal("0.01")
    )
    total_final = total_carrito - monto_descuento

    return ResultadoDescuento(
        aplica=porcentaje > 0,
        porcentaje=porcentaje,
        monto_descuento=monto_descuento,
        total_final=total_final,
        mensaje=f"Descuento por método de pago ({metodo_pago.value}): {porcentaje}%",
    )


# ---------------------------------------------------------------------------
# F3 — Descuento por primera compra
# ---------------------------------------------------------------------------

def calcular_descuento_primera_compra(
    total_carrito: Decimal,
    pedidos_anteriores: int,
    fecha_registro: datetime,
    fecha_actual: Optional[datetime] = None,
) -> ResultadoDescuento:
    """
    Aplica descuento del 15% para usuarios en su primera compra.

    Reglas de negocio:
      - El usuario no debe tener pedidos previos.
      - Solo válido durante los primeros 7 días desde el registro.
      - No acumulable con ningún otro descuento.

    Args:
        total_carrito:       Valor total del carrito antes de descuento.
        pedidos_anteriores:  Número de pedidos previos del usuario (≥ 0).
        fecha_registro:      Fecha y hora de registro del usuario (con timezone).
        fecha_actual:        Fecha y hora actual (con timezone). Si es None usa now().

    Returns:
        ResultadoDescuento con los cálculos aplicados.

    Raises:
        DescuentoNoAplicable: Si las reglas de negocio impiden la aplicación.
        ValueError: Si los argumentos tienen valores inválidos.
    """
    if total_carrito < Decimal("0"):
        raise ValueError("El total del carrito no puede ser negativo.")
    if not isinstance(pedidos_anteriores, int) or pedidos_anteriores < 0:
        raise ValueError("El número de pedidos anteriores debe ser un entero ≥ 0.")
    if fecha_registro.tzinfo is None:
        raise ValueError("fecha_registro debe tener timezone (use timezone.utc).")

    if fecha_actual is None:
        fecha_actual = datetime.now(tz=timezone.utc)
    if fecha_actual.tzinfo is None:
        raise ValueError("fecha_actual debe tener timezone (use timezone.utc).")

    # Regla: sin pedidos previos
    if pedidos_anteriores > 0:
        raise DescuentoNoAplicable(
            "El descuento de primera compra solo aplica a usuarios "
            "sin pedidos anteriores."
        )

    # Regla: dentro de los 7 días desde el registro
    dias_desde_registro = (fecha_actual - fecha_registro).days
    if dias_desde_registro > DIAS_VALIDEZ_PRIMERA_COMPRA:
        raise DescuentoNoAplicable(
            f"El descuento de primera compra venció. "
            f"Han pasado {dias_desde_registro} días desde el registro "
            f"(máximo {DIAS_VALIDEZ_PRIMERA_COMPRA} días)."
        )

    porcentaje = DESCUENTO_PRIMERA_COMPRA
    monto_descuento = (total_carrito * porcentaje / Decimal("100")).quantize(
        Decimal("0.01")
    )
    total_final = total_carrito - monto_descuento

    return ResultadoDescuento(
        aplica=True,
        porcentaje=porcentaje,
        monto_descuento=monto_descuento,
        total_final=total_final,
        mensaje=f"Descuento primera compra: {porcentaje}% "
                f"(día {dias_desde_registro + 1} de {DIAS_VALIDEZ_PRIMERA_COMPRA})",
    )
