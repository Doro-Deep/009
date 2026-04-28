from app import db
from datetime import datetime

class Category(db.Model):
    __tablename__ = 'category'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    create_time = db.Column(db.TIMESTAMP, default=datetime.now)
    update_time = db.Column(db.TIMESTAMP, default=datetime.now, onupdate=datetime.now)
    
    medicines = db.relationship('Medicine', backref='category', lazy=True)
    
    def __repr__(self):
        return f'<Category {self.name}>'

class Supplier(db.Model):
    __tablename__ = 'supplier'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    contact_person = db.Column(db.String(50))
    phone = db.Column(db.String(20))
    address = db.Column(db.String(255))
    email = db.Column(db.String(100))
    create_time = db.Column(db.TIMESTAMP, default=datetime.now)
    update_time = db.Column(db.TIMESTAMP, default=datetime.now, onupdate=datetime.now)
    
    medicines = db.relationship('Medicine', backref='supplier', lazy=True)
    
    def __repr__(self):
        return f'<Supplier {self.name}>'

class Medicine(db.Model):
    __tablename__ = 'medicine'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'))
    supplier_id = db.Column(db.Integer, db.ForeignKey('supplier.id'))
    specification = db.Column(db.String(100))
    unit = db.Column(db.String(20))
    purchase_price = db.Column(db.Float)
    sale_price = db.Column(db.Float)
    stock_quantity = db.Column(db.Integer, default=0)
    min_stock = db.Column(db.Integer, default=10)
    production_date = db.Column(db.Date)
    expiry_date = db.Column(db.Date)
    batch_number = db.Column(db.String(50))
    description = db.Column(db.Text)
    create_time = db.Column(db.TIMESTAMP, default=datetime.now)
    update_time = db.Column(db.TIMESTAMP, default=datetime.now, onupdate=datetime.now)
    
    stock_ins = db.relationship('StockIn', backref='medicine', lazy=True)
    stock_outs = db.relationship('StockOut', backref='medicine', lazy=True)
    alerts = db.relationship('StockAlert', backref='medicine', lazy=True)
    
    def __repr__(self):
        return f'<Medicine {self.name}>'

class StockIn(db.Model):
    __tablename__ = 'stock_in'
    
    id = db.Column(db.Integer, primary_key=True)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicine.id'), nullable=False)
    supplier_id = db.Column(db.Integer, db.ForeignKey('supplier.id'))
    quantity = db.Column(db.Integer, nullable=False)
    purchase_price = db.Column(db.Float)
    total_price = db.Column(db.Float)
    operator = db.Column(db.String(50))
    create_time = db.Column(db.TIMESTAMP, default=datetime.now)
    remark = db.Column(db.Text)
    
    def __repr__(self):
        return f'<StockIn {self.id}>'

class StockOut(db.Model):
    __tablename__ = 'stock_out'
    
    id = db.Column(db.Integer, primary_key=True)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicine.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    sale_price = db.Column(db.Float)
    total_price = db.Column(db.Float)
    customer_name = db.Column(db.String(100))
    operator = db.Column(db.String(50))
    create_time = db.Column(db.TIMESTAMP, default=datetime.now)
    remark = db.Column(db.Text)
    
    def __repr__(self):
        return f'<StockOut {self.id}>'

class StockAlert(db.Model):
    __tablename__ = 'stock_alert'
    
    id = db.Column(db.Integer, primary_key=True)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicine.id'), nullable=False)
    alert_type = db.Column(db.Enum('low_stock', 'expiring'), nullable=False)
    alert_message = db.Column(db.String(255), nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    create_time = db.Column(db.TIMESTAMP, default=datetime.now)
    
    def __repr__(self):
        return f'<StockAlert {self.id}>'
