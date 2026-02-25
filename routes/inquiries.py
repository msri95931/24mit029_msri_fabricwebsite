from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
from bson import ObjectId
from models.schemas import InquiryCreate
from core.database import get_database
from core.auth import get_current_user

router = APIRouter(prefix="/inquiries", tags=["Inquiries"])

def serialize_inquiry(i):
    return {
        "id": str(i["_id"]),
        "name": i["name"],
        "email": i["email"],
        "phone": i["phone"],
        "fabric_type": i["fabric_type"],
        "quantity_required": i["quantity_required"],
        "message": i.get("message", ""),
        "product_name": i.get("product_name"),
        "product_id": i.get("product_id"),
        "status": i.get("status", "new"),
        "created_at": i["created_at"]
    }

# POST inquiry (public)
@router.post("/", status_code=201)
async def create_inquiry(inquiry: InquiryCreate):
    db = get_database()
    doc = inquiry.dict()
    doc["status"] = "new"
    doc["created_at"] = datetime.utcnow()
    result = await db["inquiries"].insert_one(doc)
    doc["_id"] = result.inserted_id
    return {"message": "Inquiry submitted successfully! We will contact you within 24 hours.", "id": str(result.inserted_id)}

# GET all inquiries (admin only)
@router.get("/")
async def get_inquiries(current_user=Depends(get_current_user)):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    db = get_database()
    cursor = db["inquiries"].find().sort("created_at", -1)
    inquiries = await cursor.to_list(length=100)
    return {"inquiries": [serialize_inquiry(i) for i in inquiries]}

# UPDATE inquiry status (admin only)
@router.put("/{inquiry_id}/status")
async def update_inquiry_status(inquiry_id: str, status: str, current_user=Depends(get_current_user)):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    db = get_database()
    await db["inquiries"].update_one({"_id": ObjectId(inquiry_id)}, {"$set": {"status": status}})
    return {"message": "Status updated"}
