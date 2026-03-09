from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.category import Category
from app.models.product import Product
from app.schemas.product import CategoryCreate, CategoryOut, ProductCreate, ProductUpdate, ProductOut

router = APIRouter()

# --- 分类管理 ---

@router.get("/categories", response_model=List[CategoryOut])
def get_categories(db: Session = Depends(get_db)):
    """获取所有分类"""
    categories = db.query(Category).order_by(Category.sort_order.desc(), Category.created_at.desc()).all()
    return categories

@router.post("/categories", response_model=CategoryOut)
def create_category(category_in: CategoryCreate, db: Session = Depends(get_db)):
    """新增分类"""
    db_category = Category(**category_in.model_dump())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category

@router.delete("/categories/{category_id}")
def delete_category(category_id: int, db: Session = Depends(get_db)):
    """删除分类（需确保名下无商品）"""
    has_products = db.query(Product).filter(Product.category_id == category_id).first()
    if has_products:
        raise HTTPException(status_code=400, detail="该分类下还有商品，无法直接删除")
    
    db_category = db.query(Category).filter(Category.id == category_id).first()
    if not db_category:
        raise HTTPException(status_code=404, detail="分类不存在")
        
    db.delete(db_category)
    db.commit()
    return {"message": "删除成功"}

# --- 商品管理 ---

@router.get("/", response_model=List[ProductOut])
def get_products(category_id: int = None, keyword: str = None, db: Session = Depends(get_db)):
    """获取商品列表，支持按分类或拼音/名称搜索"""
    query = db.query(Product)
    
    if category_id:
        query = query.filter(Product.category_id == category_id)
    if keyword:
        # 支持条码、名称、拼音迷糊搜索
        search = f"%{keyword}%"
        query = query.filter(
            (Product.name.like(search)) | 
            (Product.pinyin.like(search)) |
            (Product.barcode.like(search))
        )
        
    products = query.order_by(Product.created_at.desc()).all()
    return products

@router.get("/barcode/{barcode}", response_model=ProductOut)
def get_product_by_barcode(barcode: str, db: Session = Depends(get_db)):
    """(扫码枪收银核心接口) 根据条形码精准获取商品"""
    product = db.query(Product).filter(Product.barcode == barcode).first()
    if not product:
        raise HTTPException(status_code=404, detail="未找到该条码对应的商品")
    return product

@router.post("/", response_model=ProductOut)
def create_product(product_in: ProductCreate, db: Session = Depends(get_db)):
    """新增商品"""
    # 检查条码冲突
    exist = db.query(Product).filter(Product.barcode == product_in.barcode).first()
    if exist:
        raise HTTPException(status_code=400, detail="该条形码已存在")
        
    db_product = Product(**product_in.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

@router.put("/{product_id}", response_model=ProductOut)
def update_product(product_id: int, product_in: ProductUpdate, db: Session = Depends(get_db)):
    """修改商品信息"""
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="商品不存在")
        
    update_data = product_in.model_dump(exclude_unset=True)
    
    # 如果修改了条码，需要查重
    if "barcode" in update_data and update_data["barcode"] != db_product.barcode:
        exist = db.query(Product).filter(Product.barcode == update_data["barcode"]).first()
        if exist:
             raise HTTPException(status_code=400, detail="该条形码已被其他商品使用")

    for key, value in update_data.items():
        setattr(db_product, key, value)
        
    db.commit()
    db.refresh(db_product)
    return db_product

@router.delete("/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    """删除商品 (这里采取物理删除，实际中更推荐软删除)"""
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if not db_product:
         raise HTTPException(status_code=404, detail="商品不存在")
         
    db.delete(db_product)
    db.commit()
    return {"message": "删除成功"}
