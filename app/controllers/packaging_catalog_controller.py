from app.lib.config.database import SessionLocal
from app.models.parameters.bag_design import BagDesign
from app.models.parameters.packaging_supplier import PackagingSupplier
from app.models.parameters.packaging_type import PackagingType


class PackagingCatalogController:
    """Catálogos de empaque: proveedores, diseños de bolsa y tipos de empaque."""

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
