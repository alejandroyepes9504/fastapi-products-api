from fastapi import FastAPI
from app.database import engine, Base
from app.routers import products, auth

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Products API",
    description="REST API for managing products with authentication",
    version="1.0.0",
)

app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(products.router, prefix="/products", tags=["Products"])


@app.get("/", tags=["Root"])
def root():
    return {"message": "Welcome to the Products API. Visit /docs for documentation."}
