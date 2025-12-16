from fastapi import FastAPI,Depends
from models import product
from database import SessionLocal ,engine
import db_models
from sqlalchemy.orm import Session

app = FastAPI()

db_models.Base.metadata.create_all(bind=engine)

@app.get("/")
def greet():
    return "Welcome to Tanvi's environment"

products = [
    product(id=1, name="phone", description="android", price=99.0, qty=10),
    product(id=2, name="ipad", description="apple m4 chip", price=60000, qty=1),
    product(id=3, name="laptop", description="hp intel core i5", price=55000, qty=1),
    product(id=4, name="mouse", description="portronics toad ll", price=1000, qty=1),
]

def get_db():
    db=SessionLocal()  
    try:    
        yield db    #to close session after used by func
    finally:
        db.close()

def init_db():
    db=SessionLocal()
    count=db.query(db_models.product).count

    if count==0:
        for p in products:
            db.add(db_models.product(**p.model_dump()))
        db.commit()    
init_db() 

@app.get("/products")
def get_all_pdts(db:Session = Depends(get_db)):
    
    db_pdts=db.query(db_models.product).all()
    return db_pdts 

@app.get("/products/{i}")
def get_pdt_by_ID(i:int,db:Session=Depends(get_db)):
    db_pdt=db.query(db_models.product).filter(db_models.product.id==i).first()
    if db_pdt:
        return db_pdt
        
    return "product not found"

@app.post("/product")  
def add_pdt(pdt: product, db:Session=Depends(get_db)):
    #products.append(pdt) 
    
    db.add(db_models.product(**pdt.model_dump()))
    db.commit()
    return pdt

@app.put("/product")
def update_pdt(id:int, pdt:product, db:Session=Depends(get_db)):
    # for i in range(len(products)):
    #     if products[i].id==id:
    #         products[i]=pdt
    #         return "Product updated successfully"

    db_pdt=db.query(db_models.product).filter(db_models.product.id==id).first()
    if db_pdt:
        db_pdt.name=pdt.name 
        db_pdt.description=pdt.description
        db_pdt.price=pdt.price
        db_pdt.qty=pdt.qty
        db.commit()
        return "Product updated successfully"   
    return "No such product found"  


@app.delete("/product")
def delete_pdt(id:int, db:Session=Depends(get_db)):
    # for i in range(len(products)):
    #     if products[i].id==id:
    #         del products[i]
    #         return "Product deleted"

    db_pdt=db.query(db_models.product).filter(db_models.product.id==id).first()
    if db_pdt:
        db.delete(db_pdt)
        db.commit()
        return "Product deleted"

    return "Product not found"     
