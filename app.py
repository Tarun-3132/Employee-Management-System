import csv
import io
from flask import Flask, render_template, request, redirect, url_for, flash, Response
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_bcrypt import Bcrypt

app = Flask(__name__)
# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your-very-secret-key-change-me' # Needed for sessions and flash messages

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login' # Redirect to 'login' route if @login_required failed

# Database Models
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    role = db.Column(db.String(50), nullable=False)
    salary = db.Column(db.Float, nullable=False)

    def __repr__(self):
        return f'<Employee {self.name}>'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Initialize database
with app.app_context():
    db.create_all()

# Routes
@app.route('/')
def index():
    employees = Employee.query.all()
    return render_template('index.html', employees=employees)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            flash('Logged in successfully!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Login unsuccessful. Please check username and password.', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/add', methods=['GET', 'POST'])
@login_required
def add_employee():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        role = request.form['role']
        salary = request.form['salary']

        new_employee = Employee(name=name, email=email, phone=phone, role=role, salary=salary)
        try:
            db.session.add(new_employee)
            db.session.commit()
            flash('Employee added successfully!', 'success')
            return redirect(url_for('index'))
        except:
            flash('There was an issue adding the employee.', 'danger')
            return redirect(url_for('add_employee'))
            
    return render_template('add.html')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_employee(id):
    employee = Employee.query.get_or_404(id)
    if request.method == 'POST':
        employee.name = request.form['name']
        employee.email = request.form['email']
        employee.phone = request.form['phone']
        employee.role = request.form['role']
        employee.salary = request.form['salary']

        try:
            db.session.commit()
            flash('Employee updated successfully!', 'success')
            return redirect(url_for('index'))
        except:
            flash('There was an issue updating the employee record.', 'danger')
            
    return render_template('edit.html', employee=employee)

@app.route('/delete/<int:id>')
@login_required
def delete_employee(id):
    employee_to_delete = Employee.query.get_or_404(id)
    try:
        db.session.delete(employee_to_delete)
        db.session.commit()
        flash('Employee deleted successfully!', 'success')
        return redirect(url_for('index'))
    except:
        flash('There was a problem deleting that employee.', 'danger')
        return redirect(url_for('index'))

@app.route('/export/csv')
@login_required
def export_csv():
    employees = Employee.query.all()
    
    # Create an in-memory string buffer
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write Header
    writer.writerow(['ID', 'Name', 'Email', 'Phone', 'Role', 'Salary'])
    
    # Write Data
    for emp in employees:
        writer.writerow([emp.id, emp.name, emp.email, emp.phone, emp.role, emp.salary])
    
    output.seek(0)
    
    # Return response as CSV
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-disposition": "attachment; filename=employees.csv"}
    )

if __name__ == "__main__":
    app.run(debug=True)
