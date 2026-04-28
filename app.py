from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from config import config
from datetime import datetime, date
import pymysql

pymysql.install_as_MySQLdb()

app = Flask(__name__)
app.config.from_object(config['development'])
db = SQLAlchemy(app)

from models import Category, Supplier, Medicine, StockIn, StockOut, StockAlert

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    medicine_count = Medicine.query.count()
    category_count = Category.query.count()
    supplier_count = Supplier.query.count()
    stock_out_count = StockOut.query.count()
    
    low_stock_medicines = Medicine.query.filter(Medicine.stock_quantity <= Medicine.min_stock).all()
    
    from sqlalchemy import func
    from datetime import timedelta
    
    today = date.today()
    today_sales = db.session.query(func.sum(StockOut.total_price)).filter(
        func.date(StockOut.create_time) == today
    ).scalar() or 0
    
    month_start = today.replace(day=1)
    month_sales = db.session.query(func.sum(StockOut.total_price)).filter(
        func.date(StockOut.create_time) >= month_start
    ).scalar() or 0
    
    return render_template('dashboard.html', 
                         medicine_count=medicine_count,
                         category_count=category_count,
                         supplier_count=supplier_count,
                         stock_out_count=stock_out_count,
                         low_stock_medicines=low_stock_medicines,
                         today_sales=today_sales,
                         month_sales=month_sales)

@app.route('/categories')
def categories():
    categories = Category.query.all()
    return render_template('categories.html', categories=categories)

@app.route('/category/add', methods=['GET', 'POST'])
def add_category():
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        
        category = Category(name=name, description=description)
        db.session.add(category)
        db.session.commit()
        
        flash('分类添加成功！', 'success')
        return redirect(url_for('categories'))
    
    return render_template('category_form.html')

@app.route('/category/edit/<int:id>', methods=['GET', 'POST'])
def edit_category(id):
    category = Category.query.get_or_404(id)
    
    if request.method == 'POST':
        category.name = request.form['name']
        category.description = request.form['description']
        db.session.commit()
        
        flash('分类更新成功！', 'success')
        return redirect(url_for('categories'))
    
    return render_template('category_form.html', category=category)

@app.route('/category/delete/<int:id>')
def delete_category(id):
    category = Category.query.get_or_404(id)
    
    medicines = Medicine.query.filter_by(category_id=id).first()
    if medicines:
        flash('该分类下还有药品，无法删除！', 'danger')
        return redirect(url_for('categories'))
    
    db.session.delete(category)
    db.session.commit()
    
    flash('分类删除成功！', 'success')
    return redirect(url_for('categories'))

@app.route('/suppliers')
def suppliers():
    suppliers = Supplier.query.all()
    return render_template('suppliers.html', suppliers=suppliers)

@app.route('/supplier/add', methods=['GET', 'POST'])
def add_supplier():
    if request.method == 'POST':
        name = request.form['name']
        contact_person = request.form['contact_person']
        phone = request.form['phone']
        address = request.form['address']
        email = request.form['email']
        
        supplier = Supplier(
            name=name,
            contact_person=contact_person,
            phone=phone,
            address=address,
            email=email
        )
        db.session.add(supplier)
        db.session.commit()
        
        flash('供应商添加成功！', 'success')
        return redirect(url_for('suppliers'))
    
    return render_template('supplier_form.html')

@app.route('/supplier/edit/<int:id>', methods=['GET', 'POST'])
def edit_supplier(id):
    supplier = Supplier.query.get_or_404(id)
    
    if request.method == 'POST':
        supplier.name = request.form['name']
        supplier.contact_person = request.form['contact_person']
        supplier.phone = request.form['phone']
        supplier.address = request.form['address']
        supplier.email = request.form['email']
        db.session.commit()
        
        flash('供应商更新成功！', 'success')
        return redirect(url_for('suppliers'))
    
    return render_template('supplier_form.html', supplier=supplier)

@app.route('/supplier/delete/<int:id>')
def delete_supplier(id):
    supplier = Supplier.query.get_or_404(id)
    
    medicines = Medicine.query.filter_by(supplier_id=id).first()
    if medicines:
        flash('该供应商下还有药品，无法删除！', 'danger')
        return redirect(url_for('suppliers'))
    
    db.session.delete(supplier)
    db.session.commit()
    
    flash('供应商删除成功！', 'success')
    return redirect(url_for('suppliers'))

@app.route('/medicines')
def medicines():
    medicines = Medicine.query.all()
    categories = Category.query.all()
    suppliers = Supplier.query.all()
    
    return render_template('medicines.html', medicines=medicines, categories=categories, suppliers=suppliers)

@app.route('/medicine/add', methods=['GET', 'POST'])
def add_medicine():
    if request.method == 'POST':
        name = request.form['name']
        category_id = request.form['category_id'] or None
        supplier_id = request.form['supplier_id'] or None
        specification = request.form['specification']
        unit = request.form['unit']
        purchase_price = request.form['purchase_price']
        sale_price = request.form['sale_price']
        stock_quantity = request.form['stock_quantity']
        min_stock = request.form['min_stock']
        production_date = request.form['production_date'] or None
        expiry_date = request.form['expiry_date'] or None
        batch_number = request.form['batch_number']
        description = request.form['description']
        
        medicine = Medicine(
            name=name,
            category_id=category_id,
            supplier_id=supplier_id,
            specification=specification,
            unit=unit,
            purchase_price=purchase_price,
            sale_price=sale_price,
            stock_quantity=stock_quantity,
            min_stock=min_stock,
            production_date=production_date,
            expiry_date=expiry_date,
            batch_number=batch_number,
            description=description
        )
        db.session.add(medicine)
        db.session.commit()
        
        flash('药品添加成功！', 'success')
        return redirect(url_for('medicines'))
    
    categories = Category.query.all()
    suppliers = Supplier.query.all()
    return render_template('medicine_form.html', categories=categories, suppliers=suppliers)

@app.route('/medicine/edit/<int:id>', methods=['GET', 'POST'])
def edit_medicine(id):
    medicine = Medicine.query.get_or_404(id)
    
    if request.method == 'POST':
        medicine.name = request.form['name']
        medicine.category_id = request.form['category_id'] or None
        medicine.supplier_id = request.form['supplier_id'] or None
        medicine.specification = request.form['specification']
        medicine.unit = request.form['unit']
        medicine.purchase_price = request.form['purchase_price']
        medicine.sale_price = request.form['sale_price']
        medicine.min_stock = request.form['min_stock']
        medicine.production_date = request.form['production_date'] or None
        medicine.expiry_date = request.form['expiry_date'] or None
        medicine.batch_number = request.form['batch_number']
        medicine.description = request.form['description']
        db.session.commit()
        
        flash('药品更新成功！', 'success')
        return redirect(url_for('medicines'))
    
    categories = Category.query.all()
    suppliers = Supplier.query.all()
    return render_template('medicine_form.html', medicine=medicine, categories=categories, suppliers=suppliers)

@app.route('/medicine/delete/<int:id>')
def delete_medicine(id):
    medicine = Medicine.query.get_or_404(id)
    
    stock_in = StockIn.query.filter_by(medicine_id=id).first()
    stock_out = StockOut.query.filter_by(medicine_id=id).first()
    
    if stock_in or stock_out:
        flash('该药品有入库或出库记录，无法删除！', 'danger')
        return redirect(url_for('medicines'))
    
    db.session.delete(medicine)
    db.session.commit()
    
    flash('药品删除成功！', 'success')
    return redirect(url_for('medicines'))

@app.route('/stock-in')
def stock_in():
    stock_ins = StockIn.query.all()
    medicines = Medicine.query.all()
    suppliers = Supplier.query.all()
    return render_template('stock_in.html', stock_ins=stock_ins, medicines=medicines, suppliers=suppliers)

@app.route('/stock-in/add', methods=['GET', 'POST'])
def add_stock_in():
    if request.method == 'POST':
        medicine_id = request.form['medicine_id']
        supplier_id = request.form['supplier_id'] or None
        quantity = int(request.form['quantity'])
        purchase_price = float(request.form['purchase_price'])
        operator = request.form['operator']
        remark = request.form['remark']
        
        total_price = quantity * purchase_price
        
        stock_in = StockIn(
            medicine_id=medicine_id,
            supplier_id=supplier_id,
            quantity=quantity,
            purchase_price=purchase_price,
            total_price=total_price,
            operator=operator,
            remark=remark
        )
        db.session.add(stock_in)
        
        medicine = Medicine.query.get(medicine_id)
        medicine.stock_quantity += quantity
        
        check_stock_alert(medicine)
        
        db.session.commit()
        
        flash('入库记录添加成功！', 'success')
        return redirect(url_for('stock_in'))
    
    medicines = Medicine.query.all()
    suppliers = Supplier.query.all()
    return render_template('stock_in_form.html', medicines=medicines, suppliers=suppliers)

@app.route('/stock-out')
def stock_out():
    stock_outs = StockOut.query.all()
    medicines = Medicine.query.all()
    return render_template('stock_out.html', stock_outs=stock_outs, medicines=medicines)

@app.route('/stock-out/add', methods=['GET', 'POST'])
def add_stock_out():
    if request.method == 'POST':
        medicine_id = request.form['medicine_id']
        quantity = int(request.form['quantity'])
        sale_price = float(request.form['sale_price'])
        customer_name = request.form['customer_name']
        operator = request.form['operator']
        remark = request.form['remark']
        
        medicine = Medicine.query.get(medicine_id)
        if medicine.stock_quantity < quantity:
            flash('库存不足！', 'danger')
            return redirect(url_for('add_stock_out'))
        
        total_price = quantity * sale_price
        
        stock_out = StockOut(
            medicine_id=medicine_id,
            quantity=quantity,
            sale_price=sale_price,
            total_price=total_price,
            customer_name=customer_name,
            operator=operator,
            remark=remark
        )
        db.session.add(stock_out)
        
        medicine.stock_quantity -= quantity
        
        check_stock_alert(medicine)
        
        db.session.commit()
        
        flash('出库记录添加成功！', 'success')
        return redirect(url_for('stock_out'))
    
    medicines = Medicine.query.all()
    return render_template('stock_out_form.html', medicines=medicines)

def check_stock_alert(medicine):
    if medicine.stock_quantity > medicine.min_stock:
        unread_alerts = StockAlert.query.filter_by(
            medicine_id=medicine.id,
            alert_type='low_stock',
            is_read=0
        ).all()
        
        for alert in unread_alerts:
            alert.is_read = 1
    else:
        existing_alert = StockAlert.query.filter_by(
            medicine_id=medicine.id,
            alert_type='low_stock',
            is_read=0
        ).first()
        
        if not existing_alert:
            alert = StockAlert(
                medicine_id=medicine.id,
                alert_type='low_stock',
                alert_message=f'药品 {medicine.name} 库存不足，当前库存：{medicine.stock_quantity}'
            )
            db.session.add(alert)

@app.route('/alerts')
def alerts():
    alerts = StockAlert.query.filter_by(is_read=0).all()
    return render_template('alerts.html', alerts=alerts)

@app.route('/alert/read/<int:id>')
def read_alert(id):
    alert = StockAlert.query.get_or_404(id)
    alert.is_read = 1
    db.session.commit()
    return redirect(url_for('alerts'))

@app.route('/statistics')
def statistics():
    from sqlalchemy import func
    
    total_sales = db.session.query(func.sum(StockOut.total_price)).scalar() or 0
    
    today = date.today()
    today_sales = db.session.query(func.sum(StockOut.total_price)).filter(
        func.date(StockOut.create_time) == today
    ).scalar() or 0
    
    from datetime import timedelta
    week_ago = today - timedelta(days=7)
    week_sales = db.session.query(func.sum(StockOut.total_price)).filter(
        func.date(StockOut.create_time) >= week_ago
    ).scalar() or 0
    
    month_ago = today - timedelta(days=30)
    month_sales = db.session.query(func.sum(StockOut.total_price)).filter(
        func.date(StockOut.create_time) >= month_ago
    ).scalar() or 0
    
    total_medicines = Medicine.query.count()
    low_stock_count = Medicine.query.filter(Medicine.stock_quantity <= Medicine.min_stock).count()
    
    category_stats = db.session.query(
        Category.name,
        func.count(Medicine.id).label('count')
    ).outerjoin(Medicine).group_by(Category.id).all()
    
    supplier_stats = db.session.query(
        Supplier.name,
        func.count(Medicine.id).label('count')
    ).outerjoin(Medicine).group_by(Supplier.id).all()
    
    return render_template('statistics.html',
                         total_sales=total_sales,
                         today_sales=today_sales,
                         week_sales=week_sales,
                         month_sales=month_sales,
                         total_medicines=total_medicines,
                         low_stock_count=low_stock_count,
                         category_stats=category_stats,
                         supplier_stats=supplier_stats)

@app.route('/search')
def search():
    keyword = request.args.get('keyword', '')
    search_type = request.args.get('type', 'medicine')
    
    results = []
    if keyword:
        if search_type == 'medicine':
            results = Medicine.query.filter(
                Medicine.name.like(f'%{keyword}%')
            ).all()
        elif search_type == 'stock_in':
            from sqlalchemy import or_
            results = StockIn.query.join(Medicine).filter(
                or_(
                    Medicine.name.like(f'%{keyword}%'),
                    StockIn.remark.like(f'%{keyword}%')
                )
            ).all()
        elif search_type == 'stock_out':
            from sqlalchemy import or_
            results = StockOut.query.join(Medicine).filter(
                or_(
                    Medicine.name.like(f'%{keyword}%'),
                    StockOut.customer_name.like(f'%{keyword}%'),
                    StockOut.remark.like(f'%{keyword}%')
                )
            ).all()
    
    return render_template('search.html', 
                         results=results, 
                         keyword=keyword, 
                         search_type=search_type)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
