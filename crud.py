from fastapi import FastAPI, HTTPException
import uvicorn
from pydantic import BaseModel

app = FastAPI(
    title="CRUD API",
    version="1.0.0",
)

class Product(BaseModel):
    name: str
    price: float

products = {
    1: Product(name="Product 1", price=10.0),
    2: Product(name="Product 2", price=20.0),
}

@app.get("/")
def home():
    return {"message": "Welcome to the CRUD API!"}

@app.post("/products")
def create_product(product_id: int,product: Product):
    if product_id in products:
        raise HTTPException(
            status_code=400,
            detail="Product ID already exists"
        )
    products[product_id] = product.model_dump()
    return {
        "message": "Product created Successfully",
        "product": products[product_id]}

@app.get("/products")
def get_products():
    return products

@app.get("/products/{product_id}")
def get_product(product_id: int):
    product = products.get(product_id)
    if product:
        return product
    return {"error": "Product not found"}

@app.put("/products/{product_id}")
def update_product(product_id: int, product: Product):
    if product_id in products:
        products[product_id] = product
        return {"product_id": product_id, "product": product}
    return {"error": "Product not found"}

@app.delete("/products/{product_id}")
def delete_product(product_id: int):
    if product_id in products:
        del products[product_id]
        return {"message": "Product deleted"}
    return {"error": "Product not found"}

if __name__ == "__main__":
    uvicorn.run(
        "crud:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )
