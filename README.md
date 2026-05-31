# API de Descuentos — Saleor

API REST ligera que expone tres funcionalidades de descuento para pruebas de rendimiento.

Proyecto de Pruebas de Software — Pontificia Universidad Javeriana Cali.

## Funcionalidades

| Endpoint | Funcionalidad | Método |
|---|---|---|
| `/descuento/cantidad` | F1 — Descuento por cantidad de ítems | POST |
| `/descuento/metodo-pago` | F2 — Descuento por método de pago | POST |
| `/descuento/primera-compra` | F3 — Descuento por primera compra | POST |
| `/` | Estado de la API | GET |

## Ejecutar localmente

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

Luego abrir http://localhost:8000/docs para la documentación interactiva.

## Ejemplos de petición

### F1 — Descuento por cantidad
```json
POST /descuento/cantidad
{
  "cantidad_items": 5,
  "total_carrito": 100000,
  "misma_categoria": true,
  "tiene_cupon": false
}
```

### F2 — Descuento por método de pago
```json
POST /descuento/metodo-pago
{
  "metodo_pago": "debito",
  "total_carrito": 100000,
  "descuento_cantidad_aplicado": false
}
```

### F3 — Descuento por primera compra
```json
POST /descuento/primera-compra
{
  "total_carrito": 100000,
  "pedidos_anteriores": 0,
  "dias_desde_registro": 3
}
```
