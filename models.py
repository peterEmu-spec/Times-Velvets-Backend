from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import (
    Column, Integer, Text, DateTime, String, Float, ForeignKey, Enum, Date
)
from sqlalchemy.orm import relationship
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime

# Database setup
engine = create_engine("sqlite:///times_velvets.db", echo=True)
Session = sessionmaker(bind=engine)

def get_db():
    session = Session()
    try:
        yield session
    finally:
        session.close()

Base = declarative_base()

# =======================
#       USER MODEL
# =======================
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(Text, nullable=False)
    email = Column(Text, unique=True, nullable=False)
    password = Column(Text, nullable=False)
    phone = Column(Text)
    role = Column(Text, default="customer")  # customer, employee, owner
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    orders = relationship("Order", back_populates="customer")
    imports = relationship("Import", back_populates="imported_by_user")


# =======================
#      TEXTILES MODEL
# =======================
class Textile(Base):
    __tablename__ = "textiles"

    id = Column(Integer, primary_key=True)
    name = Column(Text, nullable=False)
    description = Column(Text)
    category = Column(Text)
    price = Column(Float, nullable=False)
    image_url = Column(Text)
    stock = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    # relationships
    imports = relationship("Import", back_populates="textile")
    order_items = relationship("OrderItem", back_populates="textile")


# =======================
#      IMPORTS MODEL
# =======================
class Import(Base):
    __tablename__ = "imports"

    id = Column(Integer, primary_key=True)
    textile_id = Column(Integer, ForeignKey("textiles.id"))
    quantity_added = Column(Integer, nullable=False)
    import_cost = Column(Float)
    date_added = Column(DateTime, default=datetime.utcnow)
    imported_by_user_id = Column(Integer, ForeignKey("users.id"))

    textile = relationship("Textile", back_populates="imports")
    imported_by_user = relationship("User", back_populates="imports")


# =======================
#      CART ITEMS MODEL
# =======================
class CartItem(Base):
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    textile_id = Column(Integer, ForeignKey("textiles.id"))
    quantity = Column(Integer, nullable=False)
    added_at = Column(DateTime, default=datetime.utcnow)

    textile = relationship("Textile")


# =======================
#         ORDERS MODEL
# =======================
class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    total_price = Column(Float, nullable=False)
    delivery_date = Column(Date, nullable=False)
    delivery_address = Column(Text, nullable=False)
    status = Column(Text, default="pending")  # pending/in_progress/completed
    employee_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)

    customer = relationship("User", foreign_keys=[user_id], back_populates="orders")
    employee = relationship("User", foreign_keys=[employee_id])
    items = relationship("OrderItem", back_populates="order")


# =======================
#    ORDER ITEMS MODEL
# =======================
class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    textile_id = Column(Integer, ForeignKey("textiles.id"))
    quantity = Column(Integer, nullable=False)
    price_at_time = Column(Float, nullable=False)

    order = relationship("Order", back_populates="items")
    textile = relationship("Textile", back_populates="order_items")


# =======================
#  EMPLOYEE–CUSTOMER LOG
# =======================
class EmployeeCustomerLog(Base):
    __tablename__ = "employee_customers_log"

    id = Column(Integer, primary_key=True)
    employee_id = Column(Integer, ForeignKey("users.id"))
    customer_id = Column(Integer, ForeignKey("users.id"))
    order_id = Column(Integer, ForeignKey("orders.id"))
    action = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)


# =======================
# CREATE TABLES
# =======================
def create_tables():
    Base.metadata.create_all(engine)
    print("All Times Velvets tables created successfully!")
