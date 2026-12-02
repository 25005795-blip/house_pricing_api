# CLAUDE.md

API FastAPI que sirve predicciones en línea del precio de viviendas con el modelo `champion`
entrenado en el proyecto hermano `../House_pricing` (repo aparte).

- Remoto: https://github.com/25005795-blip/house_pricing_api.git (rama `main`).
- Idioma: código, docstrings, commits y respuestas en español.
- El usuario es nuevo en git: Claude hace commit + push a `origin main` solo cuando se le pide.
  Mensajes de commit en español. Cada endpoint/función nueva se desarrolla en una rama
  `feature/<nombre>` creada desde `main` (pedido del usuario), no directo en `main`. No hay `gh` CLI; el push va por HTTPS con credenciales guardadas.

## Relación con House_pricing

- `House_pricing` entrena los modelos (notebook 3.0) y los registra en MLflow local:
  `House_pricing/mlflow.db` (SQLite) + `House_pricing/mlruns/` (artefactos con rutas `file://` absolutas).
- Registry: modelo `house_pricing_model` con aliases `champion`, `challenger_1`, `challenger_2`.
  Al 2026-11-24: champion = v4 GradientBoosting (RMSE val 26,425), challenger_1 = v5 RandomForest, challenger_2 = v6 MLP.
- La API lee ese registry directamente (no copia el modelo). Por eso ambas carpetas deben estar
  una junto a la otra en `Clase/`. Cambiar el champion → reiniciar la API.
- Decisión del usuario: por ahora cargar desde el registry; más adelante (Docker/despliegue)
  agregar la opción de exportar el champion a `models/` (carpeta ya creada, no versionada).

## Entorno y comandos

Usar el conda env del proyecto de entrenamiento, que tiene las versiones exactas del modelo
(Python 3.11, mlflow 3.18.0, scikit-learn 1.9.1, feature-engine 1.9.4, skops 0.16.0, pandas 3.1.0).
El Python base de Anaconda (3.13) **no** tiene mlflow.

```bash
P=/c/Users/MO/anaconda3/envs/env_house_pricing/python.exe
$P -m uvicorn app.main:app --reload     # docs en http://127.0.0.1:8000/docs
$P -m pytest -q                          # 14 pruebas, usan un modelo falso (sin MLflow)
```

`MLFLOW_DISABLE_AGENT_HINT=1` silencia un mensaje informativo de MLflow al importarlo.

## Arquitectura

- `app/main.py`: `lifespan` carga el modelo una vez en `app.state.model_service`; registra routers.
- `app/core/config.py`: `Settings` (dataclass) desde env/.env con `python-dotenv` (no pydantic-settings,
  para no agregar dependencias). Vars: `MLFLOW_TRACKING_URI` (default: ruta absoluta a
  `../House_pricing/mlflow.db`), `MODEL_NAME`, `MODEL_ALIAS`. Vacías = default.
- `app/schemas/house.py`: `HouseFeatures` con las 31 features crudas en el orden de la firma del
  modelo en MLflow. `1stFlrSF` se mapea con alias (`FirstFlrSF`). Campos opcionales = los que el
  pipeline imputa. `EXAMPLE_HOUSE` = primera fila del `input_example.json` del champion.
- `app/services/model.py`: `ModelService.from_registry()` y `predict()`. Arma el DataFrame con
  `FEATURE_COLUMNS`, convierte None → NaN, y aplica `expm1` porque el modelo predice `log1p(SalePrice)`.
- `app/api/dependencies.py`: `get_model_service` (503 si el modelo no cargó); las pruebas lo
  sobreescriben con `app.dependency_overrides`.
- Endpoints: `GET /health`, `GET /model`, `POST /predict`, `POST /predict/batch`,
  `POST /predict_one_row` (una fila cruda con las 80 columnas → `prediction` + `requested_at` UTC;
  esquema `HouseFullRecord` hereda de `HouseFeatures`, las 49 columnas extra son opcionales),
  `POST /predict_multiple_rows` (arreglo de filas crudas, mínimo 1 → `predictions: [{id (uuid4),
  prediction, requested_at}]`; todas comparten el timestamp de la solicitud),
  `POST /saludar` (ejemplo didáctico: body `{"name": ...}` → `{"mensaje": "Hola <name>, un saludo"}`).

## Gotchas

- `mlflow.sklearn.load_model()` **no** acepta `skops_trusted_types`: los tipos confiables quedaron
  guardados en el `MLmodel` al registrar. Solo se pasan en `log_model` (lado House_pricing).
- Si cambian las columnas del modelo en House_pricing, actualizar `HouseFeatures` y `EXAMPLE_HOUSE`.
  La firma está en `House_pricing/mlruns/house_pricing_entrenamiento/models/<model_id>/artifacts/MLmodel`.
- Verificado: la API da exactamente las mismas predicciones que el modelo cargado directo de MLflow
  sobre el `input_example`. Faltantes imputados pueden dar el mismo precio que el ejemplo (no es bug).
- El pipeline champion **no** descarta columnas extra: con las 80 crudas lanza `ValueError` (número
  de columnas distinto). `ModelService.to_frame` filtra con `model.feature_names_in_` (31 columnas).
- En Bash, heredocs grandes con muchas comillas fallan; preferir la herramienta Write para archivos.

## Estado y siguientes pasos

- Hecho: estructura inicial (commit inicial en GitHub) + endpoints de predicción con el champion.
- Posibles siguientes: Dockerfile y exportación del modelo a `models/`, logging de requests,
  endpoint para comparar con challengers, Makefile con reglas `run`/`test`.
