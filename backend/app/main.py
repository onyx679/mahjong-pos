from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.routers import tables, products, orders, members, payments, stats

app = FastAPI(title="麻将馆收银系统", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tables.router, prefix="/api/tables", tags=["桌台管理"])
app.include_router(products.router, prefix="/api/products", tags=["商品管理"])
app.include_router(orders.router, prefix="/api/orders", tags=["订单管理"])
app.include_router(members.router, prefix="/api/members", tags=["会员管理"])
app.include_router(payments.router, prefix="/api/payments", tags=["支付"])
app.include_router(stats.router, prefix="/api/stats", tags=["统计报表"])


@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "麻将馆收银系统运行中"}


# 生产模式: serve前端构建产物
frontend_dist = Path(__file__).resolve().parent.parent.parent / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")
