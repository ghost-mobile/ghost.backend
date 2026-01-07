from typing import Any, Dict, Generic, List, Optional, Type, TypeVar, Union
from uuid import UUID
from tortoise.models import Model
from tortoise.queryset import QuerySet
from pydantic import BaseModel

ModelType = TypeVar("ModelType", bound=Model)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    def __init__(self, model: Type[ModelType]):
        """
        CRUD object with default methods to Create, Read, Update, Delete (CRUD).
        
        **Parameters**
        * `model`: A Tortoise ORM model class
        * `schema`: A Pydantic model (schema) class
        """
        self.model = model

    async def get(self, id: UUID) -> Optional[ModelType]:
        """Get a single record by ID"""
        return await self.model.get_or_none(id=id)

    async def get_multi(
        self, *, skip: int = 0, limit: int = 100
    ) -> List[ModelType]:
        """Get multiple records with pagination"""
        return await self.model.all().offset(skip).limit(limit)

    async def create(self, *, obj_in: CreateSchemaType) -> ModelType:
        """Create a new record"""
        obj_in_data = obj_in.model_dump()
        db_obj = await self.model.create(**obj_in_data)
        return db_obj

    async def update(
        self,
        *,
        db_obj: ModelType,
        obj_in: Union[UpdateSchemaType, Dict[str, Any]]
    ) -> ModelType:
        """Update an existing record"""
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        
        await db_obj.save()
        return db_obj

    async def remove(self, *, id: UUID) -> ModelType:
        """Delete a record by ID"""
        obj = await self.model.get(id=id)
        await obj.delete()
        return obj

    async def count(self) -> int:
        """Count total records"""
        return await self.model.all().count()

    async def exists(self, **kwargs) -> bool:
        """Check if record exists with given conditions"""
        return await self.model.filter(**kwargs).exists()