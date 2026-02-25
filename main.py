from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from core.database import connect_db, close_db
from routes import auth, products, inquiries

@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    yield
    await close_db()

app = FastAPI(
    title="MahasriGugan Fabric API",
    description="Backend API for MahasriGugan Fabric Stock Lot Website",
    version="1.0.0",
    lifespan=lifespan
)

# CORS - Allow frontend to call backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://mahasrigugan-fabric.vercel.app",  # Replace with your Vercel URL
        "*"  # Remove in production and specify exact domains
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(auth.router)
app.include_router(products.router)
app.include_router(inquiries.router)

@app.get("/")
async def root():
    return {
        "message": "Welcome to MahasriGugan Fabric API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health():
    return {"status": "ok"}
