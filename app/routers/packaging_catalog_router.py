from fastapi import APIRouter, Depends

from app.controllers.packaging_catalog_controller import PackagingCatalogController
from app.lib.security.deps import get_current_user

router = APIRouter()


@router.get("/suppliers/list/all", tags=["packaging_catalogs"])
async def get_all_packaging_suppliers(_user=Depends(get_current_user)):
    return PackagingCatalogController.list_suppliers()


@router.get("/bag_designs/list/all", tags=["packaging_catalogs"])
async def get_all_bag_designs(_user=Depends(get_current_user)):
    return PackagingCatalogController.list_bag_designs()


@router.get("/packaging_types/list/all", tags=["packaging_catalogs"])
async def get_all_packaging_types(_user=Depends(get_current_user)):
    return PackagingCatalogController.list_packaging_types()
