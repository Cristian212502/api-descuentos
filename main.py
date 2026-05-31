"""
main.py
=======
API REST que expone las 3 funcionalidades de descuento para pruebas de rendimiento.
Proyecto: Saleor — Descuentos Personalizados
PUJ Cali — Pruebas de Software

Levanta un servidor web con FastAPI que recibe peticiones HTTP y devuelve
el cálculo de descuento. Esto permite que Locust bombardee la API con
muchas peticiones concurrentes para medir tiempo de respuesta y throughput.
"""

from datetime import datetime, timezone, timedelta
from decimal import Decimal
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from custom_discounts import (
    MetodoPago,
    DescuentoNoAplicable,
    calcular_descuento_por_cantidad,
    calcular_descuento_por_metodo_pago,
    calcular_descuento_primera_compra,
)

app = FastAPI(
    title="API de Descuentos — Saleor",
    description="Expone F1, F2 y F3 para pruebas de rendimiento",
    version="1.0.0",
)


# ---------------------------------------------------------------------------
# Modelos de entrada (lo que el cliente envía en el cuerpo de la petición)
# ---------------------------------------------------------------------------

class EntradaF1(BaseModel):
    cantidad_items: int
    total_carrito: float
    misma_categoria: bool = True
    tiene_cupon: bool = False


class EntradaF2(BaseModel):
    metodo_pago: str
    total_carrito: float
    descuento_cantidad_aplicado: bool = False


class EntradaF3(BaseModel):
    total_carrito: float
    pedidos_anteriores: int
    dias_desde_registro: int = 0


# ---------------------------------------------------------------------------
# Función auxiliar para serializar el resultado
# ---------------------------------------------------------------------------

def serializar(resultado):
    return {
        "aplica": resultado.aplica,
        "porcentaje": float(resultado.porcentaje),
        "monto_descuento": float(resultado.monto_descuento),
        "total_final": float(resultado.total_final),
        "mensaje": resultado.mensaje,
    }


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.get("/")
def inicio():
    """Endpoint de salud — confirma que la API está viva."""
    return {
        "estado": "activo",
        "api": "Descuentos Saleor",
        "funcionalidades": ["F1: cantidad", "F2: método de pago", "F3: primera compra"],
    }


@app.post("/descuento/cantidad")
def descuento_cantidad(entrada: EntradaF1):
    """F1 — Descuento por cantidad de ítems."""
    try:
        resultado = calcular_descuento_por_cantidad(
            cantidad_items=entrada.cantidad_items,
            total_carrito=Decimal(str(entrada.total_carrito)),
            misma_categoria=entrada.misma_categoria,
            tiene_cupon=entrada.tiene_cupon,
        )
        return serializar(resultado)
    except DescuentoNoAplicable as e:
        raise HTTPException(status_code=422, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/descuento/metodo-pago")
def descuento_metodo_pago(entrada: EntradaF2):
    """F2 — Descuento por método de pago."""
    try:
        metodo = MetodoPago(entrada.metodo_pago)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Método inválido: {entrada.metodo_pago}")
    try:
        resultado = calcular_descuento_por_metodo_pago(
            metodo_pago=metodo,
            total_carrito=Decimal(str(entrada.total_carrito)),
            descuento_cantidad_aplicado=entrada.descuento_cantidad_aplicado,
        )
        return serializar(resultado)
    except DescuentoNoAplicable as e:
        raise HTTPException(status_code=422, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/descuento/primera-compra")
def descuento_primera_compra(entrada: EntradaF3):
    """F3 — Descuento por primera compra."""
    fecha_registro = datetime.now(tz=timezone.utc) - timedelta(days=entrada.dias_desde_registro)
    try:
        resultado = calcular_descuento_primera_compra(
            total_carrito=Decimal(str(entrada.total_carrito)),
            pedidos_anteriores=entrada.pedidos_anteriores,
            fecha_registro=fecha_registro,
        )
        return serializar(resultado)
    except DescuentoNoAplicable as e:
        raise HTTPException(status_code=422, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
