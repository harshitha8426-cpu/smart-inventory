from decimal import Decimal
from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.models import POStatus, Role


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserResponse"


class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    role: Role = Role.INVENTORY


class UserResponse(ORMModel):
    id: int
    name: str
    email: str
    role: Role
    is_active: bool


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class CategoryResponse(ORMModel):
    id: int
    name: str


class SupplierCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    email: str | None = None
    phone: str | None = None
    address: str | None = None


class SupplierResponse(ORMModel):
    id: int
    name: str
    email: str | None
    phone: str | None
    address: str | None
    active: bool


class ProductCreate(BaseModel):
    sku: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=150)
    description: str | None = None
    unit: str = "unit"
    price: Decimal = Field(default=Decimal("0"), ge=0)
    reorder_point: int = Field(default=0, ge=0)
    reorder_quantity: int = Field(default=0, ge=0)
    category_id: int | None = None


class ProductResponse(ORMModel):
    id: int
    sku: str
    name: str
    description: str | None
    unit: str
    price: Decimal
    reorder_point: int
    reorder_quantity: int
    active: bool
    category_id: int | None


class WarehouseCreate(BaseModel):
    name: str
    location: str | None = None


class WarehouseResponse(ORMModel):
    id: int
    name: str
    location: str | None


class StockAdjustment(BaseModel):
    product_id: int
    warehouse_id: int
    quantity_delta: int
    reason: str = Field(min_length=3, max_length=500)


class StockResponse(ORMModel):
    id: int
    product_id: int
    warehouse_id: int
    quantity: int


class POItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)
    unit_cost: Decimal = Field(ge=0)


class POCreate(BaseModel):
    supplier_id: int
    warehouse_id: int = 1
    notes: str | None = None
    items: list[POItemCreate] = Field(min_length=1)


class POItemResponse(ORMModel):
    id: int
    product_id: int
    quantity: int
    received_quantity: int
    unit_cost: Decimal


class POResponse(ORMModel):
    id: int
    reference: str
    supplier_id: int
    status: POStatus
    notes: str | None
    items: list[POItemResponse]
