import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import SQLAlchemyError

from app.api.routes import router
from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.models import models
from app.core.security import hash_password
from app.schemas.schemas import TokenResponse, UserResponse

TokenResponse.model_rebuild()

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Inventory and supply chain management API",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")


@app.on_event("startup")
def startup():
    for attempt in range(30):
        try:
            Base.metadata.create_all(bind=engine)
            break
        except SQLAlchemyError:
            if attempt == 29:
                raise
            time.sleep(1)
    db = SessionLocal()
    try:
        if settings.admin_seed_password and not db.query(models.User).filter(models.User.email == "admin@example.com").first():
            db.add(models.User(
                name="System Administrator",
                email="admin@example.com",
                password_hash=hash_password(settings.admin_seed_password),
                role=models.Role.ADMIN,
            ))
        if not db.query(models.Warehouse).first():
            db.add(models.Warehouse(name="Main Warehouse", location="Head office"))
        if not db.query(models.Category).first():
            categories = [
                models.Category(name="Electronics"),
                models.Category(name="Office Supplies"),
                models.Category(name="Packaging"),
            ]
            db.add_all(categories)
            db.flush()
        if not db.query(models.Supplier).first():
            db.add_all([
                models.Supplier(name="Northstar Components", email="sales@northstar.example", phone="+1 555 0101"),
                models.Supplier(name="BrightBox Packaging", email="orders@brightbox.example", phone="+1 555 0102"),
            ])
        if not db.query(models.Product).first():
            warehouse = db.query(models.Warehouse).first()
            electronics = db.query(models.Category).filter(models.Category.name == "Electronics").first()
            office = db.query(models.Category).filter(models.Category.name == "Office Supplies").first()
            db.add_all([
                models.Product(sku="EL-1001", name="Wireless Mouse", price=29.99, reorder_point=10, reorder_quantity=30, category_id=electronics.id),
                models.Product(sku="EL-1002", name="USB-C Hub", price=79.50, reorder_point=8, reorder_quantity=20, category_id=electronics.id),
                models.Product(sku="OF-2001", name="A4 Copy Paper", price=8.25, reorder_point=25, reorder_quantity=100, category_id=office.id),
            ])
            db.flush()
            if warehouse:
                seeded_products = db.query(models.Product).order_by(models.Product.id).all()
                db.add_all([
                    models.StockLevel(product_id=seeded_products[0].id, warehouse_id=warehouse.id, quantity=6),
                    models.StockLevel(product_id=seeded_products[1].id, warehouse_id=warehouse.id, quantity=12),
                    models.StockLevel(product_id=seeded_products[2].id, warehouse_id=warehouse.id, quantity=40),
                ])
        db.commit()
    finally:
        db.close()


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.app_name}
