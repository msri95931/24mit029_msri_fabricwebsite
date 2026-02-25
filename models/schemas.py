from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime

# ─── USER MODELS ────────────────────────────────────
class UserRegister(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    first_name: str
    last_name: str
    email: str
    phone: str
    created_at: datetime

# ─── PRODUCT MODELS ─────────────────────────────────
class ProductCreate(BaseModel):
    name: str
    category: str          # cotton | polyester | denim | printed | silk | other
    fabric_type: str       # e.g. "Plain Weave", "Satin", "Terry"
    price: float
    price_unit: str        # "meter" | "kg"
    quantity: float
    quantity_unit: str     # "m" | "kg"
    description: Optional[str] = ""
    badge: Optional[str] = ""   # "New Arrival" | "Limited Stock" | "Hot Deal" | ""
    image_url: Optional[str] = ""
    in_stock: bool = True

class ProductUpdate(BaseModel):
    name: Optional[str]
    category: Optional[str]
    fabric_type: Optional[str]
    price: Optional[float]
    price_unit: Optional[str]
    quantity: Optional[float]
    quantity_unit: Optional[str]
    description: Optional[str]
    badge: Optional[str]
    image_url: Optional[str]
    in_stock: Optional[bool]

class ProductResponse(BaseModel):
    id: str
    name: str
    category: str
    fabric_type: str
    price: float
    price_unit: str
    quantity: float
    quantity_unit: str
    description: str
    badge: str
    image_url: str
    in_stock: bool
    created_at: datetime

# ─── INQUIRY MODELS ─────────────────────────────────
class InquiryCreate(BaseModel):
    name: str
    email: EmailStr
    phone: str
    fabric_type: str
    quantity_required: str
    message: Optional[str] = ""
    product_id: Optional[str] = None
    product_name: Optional[str] = None

class InquiryResponse(BaseModel):
    id: str
    name: str
    email: str
    phone: str
    fabric_type: str
    quantity_required: str
    message: str
    product_name: Optional[str]
    status: str   # "new" | "replied" | "closed"
    created_at: datetime
