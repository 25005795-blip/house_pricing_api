# House Pricing API

API para generar predicciones en línea del precio de viviendas con el modelo
`champion` entrenado en el proyecto [House_pricing](https://github.com/25005795-blip/House_pricing).

## Origen del modelo

Al arrancar, la API carga `models:/house_pricing_model@champion` del Model Registry de MLflow.
Por defecto usa el tracking local del proyecto de entrenamiento (`../House_pricing/mlflow.db`),
por lo que ambas carpetas deben estar una junto a la otra. Si se re-entrena y cambia el
champion, basta con reiniciar la API para servir la nueva versión.

El modelo predice `log1p(SalePrice)`; la API devuelve el precio en dólares (`expm1`).

## Estructura

```
app/
├── main.py            # Crea la app FastAPI, carga el modelo al arrancar y registra los routers
├── api/
│   ├── dependencies.py
│   └── routes/        # health.py, predict.py
├── core/config.py     # Configuración (variables de entorno)
├── schemas/house.py   # Features de entrada y respuestas (Pydantic)
└── services/model.py  # Carga del modelo desde MLflow y predicción
models/                # Artefactos del modelo exportados (no versionados)
tests/                 # Pruebas con pytest (usan un modelo falso)
```

## Endpoints

| Método | Ruta             | Descripción                                    |
|--------|------------------|------------------------------------------------|
| GET    | `/health`        | Verifica que la API está levantada             |
| GET    | `/model`         | Nombre, alias, versión y run del modelo        |
| POST   | `/predict`       | Precio de una vivienda                         |
| POST   | `/predict/batch` | Precios de una lista de viviendas              |

Ejemplo:

```bash
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d '{
  "GrLivArea": 1314, "GarageArea": 294, "TotalBsmtSF": 1314, "1stFlrSF": 1314,
  "YearBuilt": 1957, "YearRemodAdd": 1957, "GarageYrBlt": 1957, "MasVnrArea": 0,
  "BsmtFinSF1": 922, "LotFrontage": 70, "OverallQual": 5, "GarageCars": 1,
  "FullBath": 1, "TotRmsAbvGrd": 5, "MSSubClass": 20, "Fireplaces": 0,
  "OverallCond": 6, "HalfBath": 0, "BedroomAbvGr": 3, "BsmtFullBath": 1,
  "Neighborhood": "NAmes", "ExterQual": "TA", "BsmtQual": "TA", "KitchenQual": "TA",
  "GarageFinish": "RFn", "FireplaceQu": null, "Foundation": "CBlock",
  "GarageType": "Attchd", "BsmtFinType1": "Rec", "HeatingQC": "TA", "YrSold": 2010
}'
```

Los campos `GarageYrBlt`, `MasVnrArea`, `LotFrontage`, `BsmtQual`, `GarageFinish`,
`FireplaceQu`, `GarageType` y `BsmtFinType1` son opcionales: el pipeline los imputa.

## Uso

Se usa el entorno conda del proyecto de entrenamiento (`env_house_pricing`), que ya tiene las
versiones exactas de scikit-learn, feature-engine y MLflow con las que se entrenó el modelo.

```bash
conda activate env_house_pricing
pip install -r requirements.txt
cp .env.example .env            # opcional
uvicorn app.main:app --reload
```

Documentación interactiva en http://127.0.0.1:8000/docs

Pruebas:

```bash
pytest
```
