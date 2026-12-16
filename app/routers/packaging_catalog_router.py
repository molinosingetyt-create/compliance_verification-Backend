from fastapi import APIRouter, Depends

from app.controllers.packaging_catalog_controller import (
    CATALOGS,
    PackagingCatalogController,
)
from app.forms.packaging_catalog_form import (
    CreatePackagingCatalogForm,
    UpdatePackagingCatalogForm,
)
from app.lib.security.deps import get_current_user, require_permission

router = APIRouter()
_TAGS = ["packaging_catalogs"]


# ---- Listados activos (cualquier usuario autenticado; usados en el muestreo) ----


@router.get("/suppliers/list/all", tags=_TAGS)
async def get_all_packaging_suppliers(_user=Depends(get_current_user)):
    return PackagingCatalogController.list_suppliers()


@router.get("/bag_designs/list/all", tags=_TAGS)
async def get_all_bag_designs(_user=Depends(get_current_user)):
    return PackagingCatalogController.list_bag_designs()


@router.get("/packaging_types/list/all", tags=_TAGS)
async def get_all_packaging_types(_user=Depends(get_current_user)):
    return PackagingCatalogController.list_packaging_types()


# ---- Administración (cada catálogo exige su propio permiso) ----
#   suppliers        -> packaging:manage-suppliers
#   bag_designs      -> packaging:manage-bag-designs
#   packaging_types  -> packaging:manage-types
# Rutas: /{catalog}/manage, /{catalog}/create, /{catalog}/{item_id}
# donde catalog ∈ suppliers | bag_designs | packaging_types


def _register_manage_routes(catalog: str) -> None:
    async def manage_list():
        return PackagingCatalogController.list_all(catalog)

    async def get_item(item_id: int):
        return PackagingCatalogController.get_by_id(catalog, item_id)

    async def create_item(body: CreatePackagingCatalogForm):
        return PackagingCatalogController.create(catalog, body.name)

    async def update_item(item_id: int, body: UpdatePackagingCatalogForm):
        return PackagingCatalogController.update(catalog, item_id, body.name)

    async def delete_item(item_id: int):
        return PackagingCatalogController.delete(catalog, item_id)

    deps = [Depends(require_permission(CATALOGS[catalog]["permission"]))]
    router.add_api_route(
        f"/{catalog}/manage", manage_list, methods=["GET"], tags=_TAGS,
        dependencies=deps, name=f"{catalog}_manage_list",
    )
    router.add_api_route(
        f"/{catalog}/create", create_item, methods=["POST"], tags=_TAGS,
        dependencies=deps, name=f"{catalog}_create",
    )
    router.add_api_route(
        f"/{catalog}/{{item_id}}", get_item, methods=["GET"], tags=_TAGS,
        dependencies=deps, name=f"{catalog}_get",
    )
    router.add_api_route(
        f"/{catalog}/{{item_id}}", update_item, methods=["PUT"], tags=_TAGS,
        dependencies=deps, name=f"{catalog}_update",
    )
    router.add_api_route(
        f"/{catalog}/{{item_id}}", delete_item, methods=["DELETE"], tags=_TAGS,
        dependencies=deps, name=f"{catalog}_delete",
    )


for _catalog in CATALOGS:
    _register_manage_routes(_catalog)
