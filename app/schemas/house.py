"""Esquemas de entrada y salida para las predicciones.

Las features coinciden con la firma del modelo registrado en MLflow. Los campos opcionales
son los que el pipeline imputa, por lo que pueden faltar en los datos crudos.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

EXAMPLE_HOUSE = {
    "GrLivArea": 1314, "GarageArea": 294, "TotalBsmtSF": 1314, "1stFlrSF": 1314,
    "YearBuilt": 1957, "YearRemodAdd": 1957, "GarageYrBlt": 1957, "MasVnrArea": 0,
    "BsmtFinSF1": 922, "LotFrontage": 70, "OverallQual": 5, "GarageCars": 1,
    "FullBath": 1, "TotRmsAbvGrd": 5, "MSSubClass": 20, "Fireplaces": 0,
    "OverallCond": 6, "HalfBath": 0, "BedroomAbvGr": 3, "BsmtFullBath": 1,
    "Neighborhood": "NAmes", "ExterQual": "TA", "BsmtQual": "TA", "KitchenQual": "TA",
    "GarageFinish": "RFn", "FireplaceQu": None, "Foundation": "CBlock",
    "GarageType": "Attchd", "BsmtFinType1": "Rec", "HeatingQC": "TA", "YrSold": 2010,
}  # fmt: skip


class HouseFeatures(BaseModel):
    """Features crudas de una vivienda, en el orden de la firma del modelo."""

    model_config = ConfigDict(populate_by_name=True, json_schema_extra={"example": EXAMPLE_HOUSE})

    GrLivArea: float = Field(gt=0, description="Área habitable sobre el nivel del suelo (pies²)")
    GarageArea: float = Field(ge=0, description="Área del garaje (pies²)")
    TotalBsmtSF: float = Field(ge=0, description="Área total del sótano (pies²)")
    FirstFlrSF: float = Field(alias="1stFlrSF", gt=0, description="Área del primer piso (pies²)")
    YearBuilt: float = Field(description="Año de construcción")
    YearRemodAdd: float = Field(description="Año de remodelación")
    GarageYrBlt: float | None = Field(default=None, description="Año de construcción del garaje")
    MasVnrArea: float | None = Field(default=None, ge=0, description="Área de revestimiento de mampostería (pies²)")
    BsmtFinSF1: float = Field(ge=0, description="Área terminada del sótano tipo 1 (pies²)")
    LotFrontage: float | None = Field(default=None, ge=0, description="Pies lineales de calle frente al lote")
    OverallQual: float = Field(ge=1, le=10, description="Calidad general (1-10)")
    GarageCars: float = Field(ge=0, description="Capacidad del garaje en autos")
    FullBath: float = Field(ge=0, description="Baños completos sobre el nivel del suelo")
    TotRmsAbvGrd: float = Field(ge=0, description="Habitaciones sobre el nivel del suelo (sin baños)")
    MSSubClass: float = Field(description="Tipo de vivienda (código)")
    Fireplaces: float = Field(ge=0, description="Número de chimeneas")
    OverallCond: float = Field(ge=1, le=10, description="Condición general (1-10)")
    HalfBath: float = Field(ge=0, description="Medios baños sobre el nivel del suelo")
    BedroomAbvGr: float = Field(ge=0, description="Dormitorios sobre el nivel del suelo")
    BsmtFullBath: float = Field(ge=0, description="Baños completos en el sótano")
    Neighborhood: str = Field(description="Vecindario")
    ExterQual: str = Field(description="Calidad del exterior (Ex, Gd, TA, Fa, Po)")
    BsmtQual: str | None = Field(default=None, description="Altura del sótano (Ex, Gd, TA, Fa, Po)")
    KitchenQual: str = Field(description="Calidad de la cocina (Ex, Gd, TA, Fa, Po)")
    GarageFinish: str | None = Field(default=None, description="Acabado interior del garaje (Fin, RFn, Unf)")
    FireplaceQu: str | None = Field(default=None, description="Calidad de las chimeneas (Ex, Gd, TA, Fa, Po)")
    Foundation: str = Field(description="Tipo de cimentación")
    GarageType: str | None = Field(default=None, description="Ubicación del garaje")
    BsmtFinType1: str | None = Field(default=None, description="Tipo de acabado del sótano")
    HeatingQC: str = Field(description="Calidad de la calefacción (Ex, Gd, TA, Fa, Po)")
    YrSold: float = Field(description="Año de venta")


# Primera fila cruda de House_pricing/data/raw/test.csv (todas las columnas, sin SalePrice)
EXAMPLE_FULL_ROW = {
    "Id": 1461, "MSSubClass": 20, "MSZoning": "RH", "LotFrontage": 80.0, "LotArea": 11622,
    "Street": "Pave", "Alley": None, "LotShape": "Reg", "LandContour": "Lvl", "Utilities": "AllPub",
    "LotConfig": "Inside", "LandSlope": "Gtl", "Neighborhood": "NAmes", "Condition1": "Feedr",
    "Condition2": "Norm", "BldgType": "1Fam", "HouseStyle": "1Story", "OverallQual": 5,
    "OverallCond": 6, "YearBuilt": 1961, "YearRemodAdd": 1961, "RoofStyle": "Gable",
    "RoofMatl": "CompShg", "Exterior1st": "VinylSd", "Exterior2nd": "VinylSd", "MasVnrType": None,
    "MasVnrArea": 0.0, "ExterQual": "TA", "ExterCond": "TA", "Foundation": "CBlock",
    "BsmtQual": "TA", "BsmtCond": "TA", "BsmtExposure": "No", "BsmtFinType1": "Rec",
    "BsmtFinSF1": 468.0, "BsmtFinType2": "LwQ", "BsmtFinSF2": 144.0, "BsmtUnfSF": 270.0,
    "TotalBsmtSF": 882.0, "Heating": "GasA", "HeatingQC": "TA", "CentralAir": "Y",
    "Electrical": "SBrkr", "1stFlrSF": 896, "2ndFlrSF": 0, "LowQualFinSF": 0, "GrLivArea": 896,
    "BsmtFullBath": 0.0, "BsmtHalfBath": 0.0, "FullBath": 1, "HalfBath": 0, "BedroomAbvGr": 2,
    "KitchenAbvGr": 1, "KitchenQual": "TA", "TotRmsAbvGrd": 5, "Functional": "Typ",
    "Fireplaces": 0, "FireplaceQu": None, "GarageType": "Attchd", "GarageYrBlt": 1961.0,
    "GarageFinish": "Unf", "GarageCars": 1.0, "GarageArea": 730.0, "GarageQual": "TA",
    "GarageCond": "TA", "PavedDrive": "Y", "WoodDeckSF": 140, "OpenPorchSF": 0,
    "EnclosedPorch": 0, "3SsnPorch": 0, "ScreenPorch": 120, "PoolArea": 0, "PoolQC": None,
    "Fence": "MnPrv", "MiscFeature": None, "MiscVal": 0, "MoSold": 6, "YrSold": 2010,
    "SaleType": "WD", "SaleCondition": "Normal",
}  # fmt: skip


class HouseFullRecord(HouseFeatures):
    """Una fila completa del dataset crudo (las 80 columnas de train/test, sin SalePrice).

    Hereda de `HouseFeatures` las 31 columnas que usa el modelo (con sus validaciones y
    obligatoriedad). Las demás columnas se aceptan pero son opcionales, porque el modelo no
    las usa: el servicio las descarta antes de llamar al pipeline.
    """

    model_config = ConfigDict(populate_by_name=True, json_schema_extra={"example": EXAMPLE_FULL_ROW})

    Id: int | None = None
    MSZoning: str | None = None
    LotArea: float | None = None
    Street: str | None = None
    Alley: str | None = None
    LotShape: str | None = None
    LandContour: str | None = None
    Utilities: str | None = None
    LotConfig: str | None = None
    LandSlope: str | None = None
    Condition1: str | None = None
    Condition2: str | None = None
    BldgType: str | None = None
    HouseStyle: str | None = None
    RoofStyle: str | None = None
    RoofMatl: str | None = None
    Exterior1st: str | None = None
    Exterior2nd: str | None = None
    MasVnrType: str | None = None
    ExterCond: str | None = None
    BsmtCond: str | None = None
    BsmtExposure: str | None = None
    BsmtFinType2: str | None = None
    BsmtFinSF2: float | None = None
    BsmtUnfSF: float | None = None
    Heating: str | None = None
    CentralAir: str | None = None
    Electrical: str | None = None
    SecondFlrSF: float | None = Field(default=None, alias="2ndFlrSF")
    LowQualFinSF: float | None = None
    BsmtHalfBath: float | None = None
    KitchenAbvGr: float | None = None
    Functional: str | None = None
    GarageQual: str | None = None
    GarageCond: str | None = None
    PavedDrive: str | None = None
    WoodDeckSF: float | None = None
    OpenPorchSF: float | None = None
    EnclosedPorch: float | None = None
    ThreeSsnPorch: float | None = Field(default=None, alias="3SsnPorch")
    ScreenPorch: float | None = None
    PoolArea: float | None = None
    PoolQC: str | None = None
    Fence: str | None = None
    MiscFeature: str | None = None
    MiscVal: float | None = None
    MoSold: float | None = None
    SaleType: str | None = None
    SaleCondition: str | None = None


class ModelInfo(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    model_name: str
    model_alias: str
    model_version: str


class PredictionResponse(ModelInfo):
    sale_price: float = Field(description="Precio de venta predicho (USD)")


class OneRowPredictionResponse(ModelInfo):
    prediction: float = Field(description="Precio de venta predicho (USD)")
    requested_at: datetime = Field(description="Momento (UTC) en que se recibió la solicitud")


class RowPrediction(BaseModel):
    id: UUID = Field(description="Identificador único generado para esta predicción")
    prediction: float = Field(description="Precio de venta predicho (USD)")
    requested_at: datetime = Field(description="Momento (UTC) en que se recibió la solicitud")


class MultipleRowsPredictionResponse(ModelInfo):
    predictions: list[RowPrediction] = Field(description="Una predicción por fila, en el mismo orden de entrada")


class BatchPredictionResponse(ModelInfo):
    sale_prices: list[float] = Field(description="Precios predichos en el mismo orden de entrada (USD)")


class ModelDetails(ModelInfo):
    run_id: str = Field(description="Run de MLflow que generó el modelo")
