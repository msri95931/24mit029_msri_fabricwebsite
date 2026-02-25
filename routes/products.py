from fastapi import APIRouter, HTTPException, Depends, Query
from datetime import datetime
from bson import ObjectId
from typing import List, Optional
from models.schemas import ProductCreate, ProductUpdate
from core.database import get_database
from core.auth import get_current_user

router = APIRouter(prefix="/products", tags=["Products"])

def serialize_product(p):
    return {
        "id": str(p["_id"]),
        "name": p["name"],
        "category": p["category"],
        "fabric_type": p["fabric_type"],
        "price": p["price"],
        "price_unit": p["price_unit"],
        "quantity": p["quantity"],
        "quantity_unit": p["quantity_unit"],
        "description": p.get("description", ""),
        "badge": p.get("badge", ""),
        "image_url": p.get("image_url", ""),
        "in_stock": p.get("in_stock", True),
        "created_at": p["created_at"]
    }

# GET all products (public)
@router.get("/")
async def get_products(
    category: Optional[str] = Query(None),
    in_stock: Optional[bool] = Query(None),
    skip: int = 0,
    limit: int = 20
):
    db = get_database()
    query = {}
    if category and category != "all":
        query["category"] = category
    if in_stock is not None:
        query["in_stock"] = in_stock

    cursor = db["products"].find(query).skip(skip).limit(limit).sort("created_at", -1)
    products = await cursor.to_list(length=limit)
    total = await db["products"].count_documents(query)
    return {"products": [serialize_product(p) for p in products], "total": total}

# GET single product (public)
@router.get("/{product_id}")
async def get_product(product_id: str):
    db = get_database()
    product = await db["products"].find_one({"_id": ObjectId(product_id)})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return serialize_product(product)

# CREATE product (admin only)
@router.post("/", status_code=201)
async def create_product(product: ProductCreate, current_user=Depends(get_current_user)):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    db = get_database()
    doc = product.dict()
    doc["created_at"] = datetime.utcnow()
    result = await db["products"].insert_one(doc)
    doc["_id"] = result.inserted_id
    return serialize_product(doc)

# UPDATE product (admin only)
@router.put("/{product_id}")
async def update_product(product_id: str, product: ProductUpdate, current_user=Depends(get_current_user)):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    db = get_database()
    update_data = {k: v for k, v in product.dict().items() if v is not None}
    await db["products"].update_one({"_id": ObjectId(product_id)}, {"$set": update_data})
    updated = await db["products"].find_one({"_id": ObjectId(product_id)})
    return serialize_product(updated)

# DELETE product (admin only)
@router.delete("/{product_id}")
async def delete_product(product_id: str, current_user=Depends(get_current_user)):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    db = get_database()
    await db["products"].delete_one({"_id": ObjectId(product_id)})
    return {"message": "Product deleted successfully"}
