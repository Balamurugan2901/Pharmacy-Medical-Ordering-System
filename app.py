from flask import Flask, render_template, request, redirect, url_for, flash, session, make_response
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail, Message

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///pharmacy.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'kaleeswaran22v@gmail.com'
app.config['MAIL_PASSWORD'] = 'svax lluq viri bczh'
db = SQLAlchemy(app)
mail = Mail(app)

# Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    pharmacy_name = db.Column(db.String(100), nullable=True)
    district = db.Column(db.String(100))
    city = db.Column(db.String(100))
    password = db.Column(db.String(100))
    role = db.Column(db.String(20))  # 'owner' or 'customer'
    medicines = db.relationship('Medicine', back_populates='user')

class Medicine(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    amount = db.Column(db.Float)
    stock_available = db.Column(db.String(20))  # 'Yes' or 'No'
    pharmacy_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    user = db.relationship('User', back_populates='medicines')

# Routes
@app.route('/')
def home():
    return render_template('index.html')  # Ensure the login page is named index.html

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone'] if 'phone' in request.form else None
        pharmacy_name = request.form['pharmacy_name'] if 'pharmacy_name' in request.form else None
        district = request.form['district']
        city = request.form['city']
        password = request.form['password']
        role = request.form['role']

        new_user = User(name=name, email=email, phone=phone, pharmacy_name=pharmacy_name, district=district, city=city,
                        password=password, role=role)
        db.session.add(new_user)
        db.session.commit()
        flash('Signup Successful, Please Login!', 'success')

        return redirect(url_for('login'))  # Redirect after successful signup

    response = make_response(render_template('signup.html'))
    response.headers['Cache-Control'] = 'no-store'  # Prevent caching of this page
    return response

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()

        if user and user.password == password:
            session['user_id'] = user.id
            if user.role == 'owner':
                return redirect(url_for('dashboard'))  # Redirect to owner dashboard
            else:
                return redirect(url_for('customer_dashboard'))  # Redirect to customer dashboard
        else:
            flash('Invalid username or password! Please try again.', 'danger')
            return redirect(url_for('login'))  # Redirect properly after invalid login

    response = make_response(render_template('login.html'))
    response.headers['Cache-Control'] = 'no-store'  # Prevent caching of this page
    return response

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    user = User.query.get(session['user_id'])
    if user.role == 'owner':
        if request.method == 'POST':
            # Add new medicine
            medicine_name = request.form['medicine_name']
            amount = request.form['amount']
            stock_available = request.form['stock_available']

            new_medicine = Medicine(name=medicine_name, amount=amount, stock_available=stock_available,
                                    pharmacy_id=user.id)
            db.session.add(new_medicine)
            db.session.commit()
            flash('Medicine added successfully!', 'success')

        # Fetch all medicines for the owner
        medicines = Medicine.query.filter_by(pharmacy_id=user.id).all()
        return render_template('dashboard.html', user=user, medicines=medicines)
    else:
        flash('Access Denied! Only Pharmacy Owners can access this page.', 'danger')
        return redirect(url_for('home'))  # Redirect to home if not owner

@app.route('/delete_medicine/<int:medicine_id>', methods=['POST'])
def delete_medicine(medicine_id):
    medicine = Medicine.query.get_or_404(medicine_id)
    try:
        db.session.delete(medicine)
        db.session.commit()
        flash('Medicine deleted successfully!', 'success')
    except:
        flash('There was an issue deleting the medicine. Please try again.', 'danger')
    return redirect(url_for('dashboard'))  # Redirect to dashboard to see updated list

@app.route('/customer_dashboard', methods=['GET', 'POST'])
def customer_dashboard():
    if request.method == 'POST':
        district = request.form['district']
        city = request.form['city']
        pharmacies = User.query.filter_by(district=district, city=city, role='owner').all()

        if not pharmacies:  # If no pharmacies are found
            flash('No pharmacies in your area!', 'danger')
            return redirect(url_for('customer_dashboard'))  # Redirect to stay on the same page

        return render_template('customer_dashboard.html', pharmacies=pharmacies)
    return render_template('customer_dashboard.html')

@app.route('/order_form/<int:pharmacy_id>', methods=['GET', 'POST'])
def order_form(pharmacy_id):
    pharmacy = User.query.get(pharmacy_id)
    if request.method == 'POST':
        medicine_name = request.form['medicine_name']
        quantity = request.form['quantity']
        msg = Message('New Order', sender='your_email@gmail.com', recipients=[pharmacy.email])
        msg.body = f'Order details: Medicine - {medicine_name}, Quantity - {quantity}'

        try:
            mail.send(msg)
            flash('Order successfully completed!', 'success')
        except:
            flash('There was an error sending the email. Please check your email settings!', 'danger')
        return redirect(url_for('order_form', pharmacy_id=pharmacy.id))
    return render_template('order_form.html', pharmacy=pharmacy)

@app.route('/medicine_table/<int:pharmacy_id>')
def medicine_table(pharmacy_id):
    pharmacy = User.query.get_or_404(pharmacy_id)
    return render_template('medicine_table.html', pharmacy=pharmacy)

@app.route('/logout')
def logout():
    session.pop('user_id', None)  # Clear the session
    flash('You have been logged out.', 'success')
    return redirect(url_for('home'))  # Redirect to home after logout

if __name__ == "__main__":
    app.run(debug=True)