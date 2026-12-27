from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_roles
from app.core.database import get_db
from app.core.security import create_access_token, hash_password, verify_password
from app.models.models import (
    AuditLog,
    Category,
    POStatus,
    Product,
    PurchaseOrder,
    PurchaseOrderItem,
    Role,
    StockLevel,
    StockMovement,
    StockMovementType,
    Supplier,
    User,
    Warehouse,
)
from app.schemas.schemas import (
    CategoryCreate,
    CategoryResponse,
    LoginRequest,
    POCreate,
    POResponse,
    ProductCreate,
    ProductResponse,
    StockAdjustment,
    StockResponse,
    SupplierCreate,
    SupplierResponse,
    TokenResponse,
    UserCreate,
    UserResponse,
    WarehouseCreate,
    WarehouseResponse,
)

router = APIRouter()


def audit(db: Session, user: User | None, action: str, entity_type: str, entity_id: int | None, details: str):
    db.add(AuditLog(
        user_id=user.id if user else None,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        details=details,
    ))


@router.post("/auth/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email))
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is inactive")
    return TokenResponse(
        access_token=create_access_token(str(user.id)),
        user=UserResponse.model_validate(user),
    )


@router.get("/auth/me", response_model=UserResponse)
def me(user: User = Depends(get_current_user)):
    return user


@router.post("/users", response_model=UserResponse)
def create_user(payload: UserCreate, db: Session = Depends(get_db), admin: User = Depends(require_roles(Role.ADMIN))):
    if db.scalar(select(User).where(User.email == payload.email)):
        raise HTTPException(status_code=409, detail="Email is already registered")
    user = User(name=payload.name, email=payload.email, password_hash=hash_password(payload.password), role=payload.role)
    db.add(user)
    db.flush()
    audit(db, admin, "CREATE", "User", user.id, f"Created user {payload.email}")
    db.commit()
    db.refresh(user)
    return user


@router.get("/categories", response_model=list[CategoryResponse])
def list_categories(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.scalars(select(Category).order_by(Category.name)).all()


@router.post("/categories", response_model=CategoryResponse)
def create_category(payload: CategoryCreate, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN, Role.MANAGER, Role.INVENTORY))):
    if db.scalar(select(Category).where(Category.name == payload.name)):
        raise HTTPException(status_code=409, detail="Category already exists")
    category = Category(name=payload.name)
    db.add(category)
    db.flush()
    audit(db, user, "CREATE", "Category", category.id, f"Created category {category.name}")
    db.commit()
    db.refresh(category)
    return category


@router.get("/suppliers", response_model=list[SupplierResponse])
def list_suppliers(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.scalars(select(Supplier).order_by(Supplier.name)).all()


@router.post("/suppliers", response_model=SupplierResponse)
def create_supplier(payload: SupplierCreate, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN, Role.MANAGER, Role.PURCHASING))):
    supplier = Supplier(**payload.model_dump())
    db.add(supplier)
    db.flush()
    audit(db, user, "CREATE", "Supplier", supplier.id, f"Created supplier {supplier.name}")
    db.commit()
    db.refresh(supplier)
    return supplier


@router.get("/products", response_model=list[ProductResponse])
def list_products(q: str | None = None, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    statement = select(Product).where(Product.active.is_(True))
    if q:
        pattern = f"%{q}%"
        statement = statement.where((Product.name.ilike(pattern)) | (Product.sku.ilike(pattern)))
    return db.scalars(statement.order_by(Product.name).limit(200)).all()


@router.post("/products", response_model=ProductResponse)
def create_product(payload: ProductCreate, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN, Role.MANAGER, Role.INVENTORY))):
    if db.scalar(select(Product).where(Product.sku == payload.sku)):
        raise HTTPException(status_code=409, detail="SKU already exists")
    product = Product(**payload.model_dump())
    db.add(product)
    db.flush()
    audit(db, user, "CREATE", "Product", product.id, f"Created product {product.sku}")
    db.commit()
    db.refresh(product)
    return product


@router.get("/warehouses", response_model=list[WarehouseResponse])
def list_warehouses(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.scalars(select(Warehouse).order_by(Warehouse.name)).all()


@router.post("/warehouses", response_model=WarehouseResponse)
def create_warehouse(payload: WarehouseCreate, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN, Role.MANAGER))):
    warehouse = Warehouse(**payload.model_dump())
    db.add(warehouse)
    db.flush()
    audit(db, user, "CREATE", "Warehouse", warehouse.id, f"Created warehouse {warehouse.name}")
    db.commit()
    db.refresh(warehouse)
    return warehouse


@router.get("/stock", response_model=list[StockResponse])
def list_stock(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.scalars(select(StockLevel).order_by(StockLevel.product_id)).all()


@router.post("/stock/adjust", response_model=StockResponse)
def adjust_stock(payload: StockAdjustment, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN, Role.MANAGER, Role.INVENTORY))):
    if not db.get(Product, payload.product_id):
        raise HTTPException(status_code=404, detail="Product not found")
    if not db.get(Warehouse, payload.warehouse_id):
        raise HTTPException(status_code=404, detail="Warehouse not found")
    level = db.scalar(select(StockLevel).where(
        StockLevel.product_id == payload.product_id,
        StockLevel.warehouse_id == payload.warehouse_id,
    ))
    if level is None:
        level = StockLevel(product_id=payload.product_id, warehouse_id=payload.warehouse_id, quantity=0)
        db.add(level)
        db.flush()
    new_quantity = level.quantity + payload.quantity_delta
    if new_quantity < 0:
        raise HTTPException(status_code=400, detail="Adjustment would create negative stock")
    level.quantity = new_quantity
    db.add(StockMovement(
        product_id=payload.product_id,
        warehouse_id=payload.warehouse_id,
        quantity_delta=payload.quantity_delta,
        movement_type=StockMovementType.ADJUSTMENT,
        reason=payload.reason,
        created_by_id=user.id,
    ))
    audit(db, user, "ADJUST", "StockLevel", level.id, payload.reason)
    db.commit()
    db.refresh(level)
    return level


@router.get("/purchase-orders", response_model=list[POResponse])
def list_purchase_orders(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.scalars(select(PurchaseOrder).order_by(PurchaseOrder.created_at.desc())).all()


@router.post("/purchase-orders", response_model=POResponse)
def create_purchase_order(payload: POCreate, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN, Role.MANAGER, Role.PURCHASING))):
    supplier = db.get(Supplier, payload.supplier_id)
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    for item in payload.items:
        if not db.get(Product, item.product_id):
            raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")
    count = db.scalar(select(func.count(PurchaseOrder.id))) or 0
    reference = f"PO-{datetime.utcnow().strftime('%Y%m')}-{count + 1:05d}"
    order = PurchaseOrder(
        reference=reference,
        supplier_id=payload.supplier_id,
        notes=payload.notes,
        status=POStatus.DRAFT,
        created_by_id=user.id,
    )
    db.add(order)
    db.flush()
    for item in payload.items:
        db.add(PurchaseOrderItem(
            purchase_order_id=order.id,
            product_id=item.product_id,
            quantity=item.quantity,
            unit_cost=item.unit_cost,
        ))
    audit(db, user, "CREATE", "PurchaseOrder", order.id, f"Created purchase order {reference}")
    db.commit()
    db.refresh(order)
    return order


@router.post("/purchase-orders/{order_id}/submit", response_model=POResponse)
def submit_order(order_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN, Role.MANAGER, Role.PURCHASING))):
    order = db.get(PurchaseOrder, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Purchase order not found")
    if order.status != POStatus.DRAFT:
        raise HTTPException(status_code=400, detail="Only draft orders can be submitted")
    order.status = POStatus.SUBMITTED
    audit(db, user, "SUBMIT", "PurchaseOrder", order.id, f"Submitted {order.reference}")
    db.commit()
    db.refresh(order)
    return order


@router.post("/purchase-orders/{order_id}/approve", response_model=POResponse)
def approve_order(order_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN, Role.MANAGER))):
    order = db.get(PurchaseOrder, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Purchase order not found")
    if order.status != POStatus.SUBMITTED:
        raise HTTPException(status_code=400, detail="Only submitted orders can be approved")
    order.status = POStatus.APPROVED
    audit(db, user, "APPROVE", "PurchaseOrder", order.id, f"Approved {order.reference}")
    db.commit()
    db.refresh(order)
    return order


@router.post("/purchase-orders/{order_id}/receive", response_model=POResponse)
def receive_order(order_id: int, warehouse_id: int = Query(1), db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN, Role.MANAGER, Role.INVENTORY))):
    order = db.get(PurchaseOrder, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Purchase order not found")
    if order.status not in (POStatus.APPROVED, POStatus.PARTIALLY_RECEIVED):
        raise HTTPException(status_code=400, detail="Order must be approved before receiving")
    if not db.get(Warehouse, warehouse_id):
        raise HTTPException(status_code=404, detail="Warehouse not found")

    for item in order.items:
        remaining = item.quantity - item.received_quantity
        if remaining <= 0:
            continue
        item.received_quantity = item.quantity
        level = db.scalar(select(StockLevel).where(
            StockLevel.product_id == item.product_id,
            StockLevel.warehouse_id == warehouse_id,
        ))
        if level is None:
            level = StockLevel(product_id=item.product_id, warehouse_id=warehouse_id, quantity=0)
            db.add(level)
            db.flush()
        level.quantity += remaining
        db.add(StockMovement(
            product_id=item.product_id,
            warehouse_id=warehouse_id,
            quantity_delta=remaining,
            movement_type=StockMovementType.PURCHASE,
            reference=order.reference,
            created_by_id=user.id,
        ))

    order.status = POStatus.RECEIVED
    audit(db, user, "RECEIVE", "PurchaseOrder", order.id, f"Received {order.reference}")
    db.commit()
    db.refresh(order)
    return order


@router.get("/reports/dashboard")
def dashboard(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    product_count = db.scalar(select(func.count(Product.id)).where(Product.active.is_(True))) or 0
    supplier_count = db.scalar(select(func.count(Supplier.id)).where(Supplier.active.is_(True))) or 0
    open_orders = db.scalar(select(func.count(PurchaseOrder.id)).where(PurchaseOrder.status.in_([
        POStatus.DRAFT, POStatus.SUBMITTED, POStatus.APPROVED, POStatus.PARTIALLY_RECEIVED
    ]))) or 0
    stock_value = db.scalar(select(func.sum(StockLevel.quantity * Product.price)).join(Product, StockLevel.product_id == Product.id)) or Decimal("0")
    low_stock = []
    for product in db.scalars(select(Product).where(Product.active.is_(True))).all():
        quantity = db.scalar(select(func.sum(StockLevel.quantity)).where(StockLevel.product_id == product.id)) or 0
        if quantity <= product.reorder_point:
            low_stock.append({
                "id": product.id,
                "sku": product.sku,
                "name": product.name,
                "quantity": quantity,
                "reorder_point": product.reorder_point,
            })
    return {
        "products": product_count,
        "suppliers": supplier_count,
        "open_orders": open_orders,
        "stock_value": float(stock_value),
        "low_stock": low_stock,
    }


@router.get("/audit")
def audit_history(limit: int = Query(default=100, ge=1, le=500), db: Session = Depends(get_db), _: User = Depends(require_roles(Role.ADMIN, Role.MANAGER))):
    logs = db.scalars(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit)).all()
    return [
        {
            "id": log.id,
            "action": log.action,
            "entity_type": log.entity_type,
            "entity_id": log.entity_id,
            "details": log.details,
            "created_at": log.created_at.isoformat(),
        }
        for log in logs
    ]
