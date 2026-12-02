from fastapi import APIRouter, status, HTTPException
from sqlmodel import select
from models import Customer, CustomerCreate, CustomerUpdate
from database import SessionDep

router =APIRouter()


@router.post("/customers", response_model=Customer, status_code=status.HTTP_201_CREATED)
async def create_customer(customer_data:CustomerCreate, session:SessionDep):
    customer = Customer.model_validate(customer_data.model_dump())
    session.add(customer)
    session.commit()
    session.refresh(customer)
    #asumiendo que se hace en la base de datos
    #customer.id = len(db_customers)
    #db_customers.append(customer)
    return customer


@router.delete("/customers/{customer_id}", response_model = Customer, status_code=status.HTTP_200_OK)
async def delete_customer(customer_id: int, session:SessionDep):
    customer_db = session.get(Customer, customer_id)
    if not customer_db:
        raise HTTPException(
            status_code= status.HTTP_404_NOT_FOUND, 
            detail = "Customer doesn't exist"
        )
    
    session.delete(customer_db)
    session.commit()
    return {"detail":"ok"}

#uando requieres actualizar toda la informacion
#@router.put("/customers/{customer_id}", response_model = Customer)
#async def update_customer(customer_id: int, customer_data:CustomerCreate, session:SessionDep):
#    customer_db = session.get(Customer, customer_id)
#    if not customer_db:
#        raise HTTPException(
#            status_code= status.HTTP_404_NOT_FOUND, 
#            detail = "Customer doesn't exist"
#        )
#    
#    customer_db.name = customer_data.name
#    customer_db.description = customer_data.description
#    customer_db.email = customer_data.email
#    customer_db.age = customer_data.age
#    
#    session.add(customer_db)
#    session.commit()
#    
#    return customer_db


@router.patch("/customers/{customer_id}", response_model = Customer, status_code = status.HTTP_200_OK )
async def update_customer(customer_id: int, customer_data:CustomerUpdate, session:SessionDep):
    customer_db = session.get(Customer, customer_id)
    
    if not customer_db:
        raise HTTPException(
            status_code= status.HTTP_404_NOT_FOUND, 
            detail = "Customer doesn't exist"
        )
    
    customer_data_dict = customer_data.model_dump(exclude_unset=True)

    customer_db.sqlmodel_update(customer_data_dict)

    session.add(customer_db)
    session.commit()
    session.refresh(customer_db)

    return customer_db



@router.get("/customers", response_model=list[Customer])
async def list_customer(session:SessionDep):
    return session.exec(select(Customer)).all()
    #return db_customers