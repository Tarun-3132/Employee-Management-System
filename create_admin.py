from app import app, db, User, bcrypt

def setup_admin():
    with app.app_context():
        # 1. Choose your new credentials
        new_username = 'Tarun'
        new_password = 'Tarun@123'
        
        # 2. Hash the new password
        hashed_password = bcrypt.generate_password_hash(new_password).decode('utf-8')
        
        # 3. Check if 'Tarun' already exists
        user = User.query.filter_by(username=new_username).first()
        
        if user:
            # Update existing user's password
            user.password = hashed_password
            print(f"User '{new_username}' already existed. Password updated successfully!")
        else:
            # Create new user
            new_user = User(username=new_username, password=hashed_password)
            db.session.add(new_user)
            print(f"User '{new_username}' created successfully!")

        # 4. Optional: Remove the old default 'admin' if it exists
        old_admin = User.query.filter_by(username='admin').first()
        if old_admin and new_username != 'admin':
            db.session.delete(old_admin)
            print("Old 'admin' user removed.")

        db.session.commit()
        print(f"\nFinal Credentials:\nUsername: {new_username}\nPassword: {new_password}")

if __name__ == "__main__":
    setup_admin()
