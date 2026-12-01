from pydantic import BaseModel
from typing import Union
from datetime import date


class CreateItemComplianceVerificationForm(BaseModel):
    sample_weight_agm: str
    average_weight: str


class CreateComplianceVerificationForm(BaseModel):
    sampled: str
    market_destination: str
    product_id: int | None = None
    brand_id: int | None = None
    grammage_id: int | None = None
    analyzed: str
    machine_id: int | None = None
    lot_expires: str
    manufacture_date: date
    packaging_supplier_id: int | None = None
    bag_design_id: int | None = None
    packaging_type_id: int | None = None
    # Acepta pesos como número o string (viene del frontend como number).
    package_weights: list[Union[str, float, int]] = []
    items: list[CreateItemComplianceVerificationForm]


class UpdateComplianceVerificationDataForm(BaseModel):
    """Datos de la muestra editables después de creada la verificación."""
    market_destination: str
    product_id: int
    brand_id: int
    grammage_id: int
    machine_id: int
    lot_expires: str
    manufacture_date: date
