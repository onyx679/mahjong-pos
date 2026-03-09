import os
import sys
from pathlib import Path

# 添加 backend 目录到 sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR / "backend"))

from app.config import DATA_DIR
from app.database import engine, Base, SessionLocal
from app.models.table import Table
from app.models.category import Category
from app.models.product import Product
from app.models.member import Member

DB_FILE = DATA_DIR / "pos.db"

def init_db():
    # 直接删除旧数据库文件重建，避免外键循环依赖导致 drop_all 失败
    if DB_FILE.exists():
        try:
            DB_FILE.unlink()
            print(f"已删除旧数据库: {DB_FILE}")
        except PermissionError:
            print(f"错误: 数据库文件 {DB_FILE} 正被其他进程占用，请先关闭后端服务再重试。")
            sys.exit(1)

    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully.")

    print("Inserting mock data...")
    db = SessionLocal()
    try:
        # 1. 创建桌台数据
        tables = [
            Table(name="一号麻将桌(大包)", type="billing", rental_price=60, sort_order=1),
            Table(name="二号麻将桌(中包)", type="billing", rental_price=40, sort_order=2),
            Table(name="三号麻将桌(小包)", type="billing", rental_price=30, sort_order=3),
            Table(name="公共茶座A", type="rental", rental_price=0, sort_order=4), # 记账桌，不收台费
        ]
        db.add_all(tables)

        # 2. 创建分类
        cat_drink = Category(name="饮品", sort_order=1)
        cat_snack = Category(name="零食", sort_order=2)
        cat_smoke = Category(name="香烟", sort_order=3)
        db.add_all([cat_drink, cat_snack, cat_smoke])
        db.commit() # 先提交获取分类ID

        # 3. 创建商品
        products = [
            Product(category_id=cat_drink.id, barcode="6928804011173", name="农夫山泉 550ml", pinyin="nfsq", sale_price=2.00, purchase_price=1.20, stock=100),
            Product(category_id=cat_drink.id, barcode="6901285991219", name="可口可乐 330ml", pinyin="kkkl", sale_price=3.00, purchase_price=1.80, stock=50),
            Product(category_id=cat_drink.id, barcode="6922266442655", name="脉动水蜜桃 600ml", pinyin="mdsmt", sale_price=5.00, purchase_price=3.00, stock=30),
            Product(category_id=cat_snack.id, barcode="6900873041913", name="乐事薯片 原味 75g", pinyin="lssp", sale_price=7.00, member_price=6.50, purchase_price=4.50, stock=20),
            Product(category_id=cat_snack.id, barcode="0001", name="康师傅红烧牛肉面", pinyin="ksf", sale_price=5.00, stock=100), # 测试无条码场景
            Product(category_id=cat_smoke.id, barcode="6901028116963", name="黄鹤楼(硬金砂)", pinyin="hhl", sale_price=16.00, stock=50),
        ]
        db.add_all(products)

        # 4. 创建测试会员
        members = [
            Member(phone="13800138000", name="张老板", balance=1000.00, discount=90), # 9折
            Member(phone="13911112222", name="李阿姨", balance=50.00, discount=100),
        ]
        db.add_all(members)

        db.commit()
        print("Mock data inserted successfully.")
    except Exception as e:
        print(f"Error inserting mock data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
