import os
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import create_engine, ForeignKey, String, UniqueConstraint, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session
from sqlalchemy.exc import IntegrityError

URL = os.getenv('DATABASE_URL', 'sqlite:///./fitclub.db')
engine = create_engine(URL, connect_args={'check_same_thread': False} if URL.startswith('sqlite') else {})

class Base(DeclarativeBase):
    pass

class Client(Base):
    __tablename__ = 'clients'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))

class Training(Base):
    __tablename__ = 'trainings'
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))

class Booking(Base):
    __tablename__ = 'bookings'
    __table_args__ = (UniqueConstraint('client_id', 'training_id'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    client_id: Mapped[int] = mapped_column(ForeignKey('clients.id'))
    training_id: Mapped[int] = mapped_column(ForeignKey('trainings.id'))

class ClientIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)

class ClientOut(ClientIn):
    model_config = ConfigDict(from_attributes=True)
    id: int

class TrainingIn(BaseModel):
    title: str = Field(min_length=1, max_length=100)

class TrainingOut(TrainingIn):
    model_config = ConfigDict(from_attributes=True)
    id: int

class BookingIn(BaseModel):
    client_id: int = Field(gt=0)
    training_id: int = Field(gt=0)

class BookingOut(BookingIn):
    model_config = ConfigDict(from_attributes=True)
    id: int

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    yield

app = FastAPI(title='FitClub API', lifespan=lifespan)

def get_db():
    with Session(engine) as db:
        yield db

def save(db, item):
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

@app.post('/clients', response_model=ClientOut, status_code=201)
def create_client(data: ClientIn, db: Session = Depends(get_db)):
    return save(db, Client(**data.model_dump()))

@app.get('/clients', response_model=list[ClientOut])
def clients(db: Session = Depends(get_db)):
    return db.scalars(select(Client)).all()

@app.post('/trainings', response_model=TrainingOut, status_code=201)
def create_training(data: TrainingIn, db: Session = Depends(get_db)):
    return save(db, Training(**data.model_dump()))

@app.get('/trainings', response_model=list[TrainingOut])
def trainings(db: Session = Depends(get_db)):
    return db.scalars(select(Training)).all()

@app.post('/bookings', response_model=BookingOut, status_code=201)
def create_booking(data: BookingIn, db: Session = Depends(get_db)):
    if not db.get(Client, data.client_id) or not db.get(Training, data.training_id):
        raise HTTPException(404, 'Client or training not found')
    try:
        return save(db, Booking(**data.model_dump()))
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, 'Booking already exists')

@app.get('/bookings', response_model=list[BookingOut])
def bookings(db: Session = Depends(get_db)):
    return db.scalars(select(Booking)).all()

@app.delete('/bookings/{booking_id}', status_code=204)
def delete_booking(booking_id: int, db: Session = Depends(get_db)):
    item = db.get(Booking, booking_id)
    if not item:
        raise HTTPException(404, 'Booking not found')
    db.delete(item)
    db.commit()
