from typing import Optional

from pydantic import BaseModel


class CreatePackagingCatalogForm(BaseModel):
    name: str


class UpdatePackagingCatalogForm(BaseModel):
    name: Optional[str] = None
