from typing import Optional

from fastapi import HTTPException
from sqlalchemy import func

from app.lib.config.database import SessionLocal
from app.models.compliance_verification import ComplianceVerification
from app.models.parameters.bag_design import BagDesign
from app.models.parameters.packaging_supplier import PackagingSupplier
from app.models.parameters.packaging_type import PackagingType


# Configuración de cada catálogo: modelo, permiso que lo administra,
# columna FK en verificaciones y textos.
CATALOGS = {
    "suppliers": {
        "model": PackagingSupplier,
        "permission": "packaging:manage-suppliers",
        "fk": ComplianceVerification.packaging_supplier_id,
        "label": "Proveedor de empaque",
    },
    "bag_designs": {
        "model": BagDesign,
        "permission": "packaging:manage-bag-designs",
        "fk": ComplianceVerification.bag_design_id,
        "label": "Diseño de bolsa",
    },
    "packaging_types": {
        "model": PackagingType,
        "permission": "packaging:manage-types",
        "fk": ComplianceVerification.packaging_type_id,
        "label": "Tipo de empaque",
    },
}


class PackagingCatalogController:
    """Catálogos de empaque: proveedores, diseños de bolsa y tipos de empaque."""

    @staticmethod
    def _cfg(catalog: str) -> dict:
        cfg = CATALOGS.get(catalog)
        if not cfg:
            raise HTTPException(status_code=404, detail="Catálogo no encontrado")
        return cfg

    @staticmethod
    def _list_active(model):
        with SessionLocal() as db:
            rows = (
                db.query(model).filter(model.status == 1).order_by(model.id.asc()).all()
            )
            return {"data": [r.toDict() for r in rows]}

    @staticmethod
    def list_suppliers():
        return PackagingCatalogController._list_active(PackagingSupplier)

    @staticmethod
    def list_bag_designs():
        return PackagingCatalogController._list_active(BagDesign)

    @staticmethod
    def list_packaging_types():
        return PackagingCatalogController._list_active(PackagingType)

    # ---- Administración (requiere catalog:manage) ----

    @staticmethod
    def list_all(catalog: str):
        model = PackagingCatalogController._cfg(catalog)["model"]
        with SessionLocal() as db:
            rows = db.query(model).order_by(model.id.asc()).all()
            return [r.toDict() for r in rows]

    @staticmethod
    def get_by_id(catalog: str, item_id: int):
        cfg = PackagingCatalogController._cfg(catalog)
        model = cfg["model"]
        with SessionLocal() as db:
            row = db.query(model).filter(model.id == item_id).first()
            if not row:
                raise HTTPException(status_code=404, detail=f"{cfg['label']} no encontrado")
            return row.toDict()

    @staticmethod
    def create(catalog: str, name: str):
        cfg = PackagingCatalogController._cfg(catalog)
        model = cfg["model"]
        name = (name or "").strip()
        if not name:
            raise HTTPException(status_code=400, detail="El nombre es obligatorio")
        with SessionLocal() as db:
            existing = db.query(model).filter(model.name == name).first()
            if existing:
                if existing.status == 1:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Ya existe un registro de {cfg['label'].lower()} con ese nombre",
                    )
                # El nombre es único en BD: si estaba eliminado (status=0), se reactiva.
                existing.status = 1
                db.commit()
                db.refresh(existing)
                return existing.toDict()
            row = model(name=name, status=1)
            db.add(row)
            db.commit()
            db.refresh(row)
            return row.toDict()

    @staticmethod
    def update(catalog: str, item_id: int, name: Optional[str] = None):
        cfg = PackagingCatalogController._cfg(catalog)
        model = cfg["model"]
        with SessionLocal() as db:
            row = db.query(model).filter(model.id == item_id).first()
            if not row:
                raise HTTPException(status_code=404, detail=f"{cfg['label']} no encontrado")
            if name is not None:
                name = name.strip()
                if not name:
                    raise HTTPException(status_code=400, detail="El nombre no puede estar vacío")
                other = (
                    db.query(model).filter(model.name == name, model.id != row.id).first()
                )
                if other:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Ya existe un registro de {cfg['label'].lower()} con ese nombre",
                    )
                row.name = name
            db.commit()
            db.refresh(row)
            return row.toDict()

    @staticmethod
    def delete(catalog: str, item_id: int):
        cfg = PackagingCatalogController._cfg(catalog)
        model = cfg["model"]
        with SessionLocal() as db:
            row = db.query(model).filter(model.id == item_id).first()
            if not row:
                raise HTTPException(status_code=404, detail=f"{cfg['label']} no encontrado")
            in_use = (
                db.query(func.count(ComplianceVerification.id))
                .filter(cfg["fk"] == item_id)
                .filter(ComplianceVerification.deleted_at.is_(None))
                .scalar()
            )
            if in_use > 0:
                raise HTTPException(
                    status_code=400,
                    detail=f"No se puede eliminar: usado en {in_use} verificación(es)",
                )
            row.status = 0
            db.commit()
            return {"detail": f"{cfg['label']} eliminado"}
