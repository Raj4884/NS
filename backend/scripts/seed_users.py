import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app import create_app
from app.models.user import User

def seed_users():
    app = create_app()
    with app.app_context():
        # Clear existing users
        User.objects.delete()
        
        print("[*] Creating default test users...")
        
        # Sample users with different roles
        users_data = [
            {
                'username': 'judge_admin',
                'email': 'judge@nyaysetu.com',
                'password': 'judge123',
                'role': 'judge',
                'full_name': 'Judge Rajesh Kumar'
            },
            {
                'username': 'lawyer_user',
                'email': 'lawyer@nyaysetu.com',
                'password': 'lawyer123',
                'role': 'lawyer',
                'full_name': 'Advocate Priya Sharma'
            },
            {
                'username': 'citizen_user',
                'email': 'citizen@nyaysetu.com',
                'password': 'citizen123',
                'role': 'citizen',
                'full_name': 'Arun Singh'
            },
            {
                'username': 'admin',
                'email': 'admin@nyaysetu.com',
                'password': 'admin123',
                'role': 'admin',
                'full_name': 'System Administrator'
            }
        ]
        
        for user_data in users_data:
            user = User(
                username=user_data['username'],
                email=user_data['email'],
                role=user_data['role'],
                full_name=user_data['full_name']
            )
            user.set_password(user_data['password'])
            user.save()
            print(f"[OK] Created user: {user_data['username']} (password: {user_data['password']})")
        
        print("\n[OK] User seeding complete!")
        print("\n[LOGIN CREDENTIALS]")
        for user_data in users_data:
            print(f"  Username: {user_data['username']}")
            print(f"  Password: {user_data['password']}")
            print(f"  Role: {user_data['role']}")
            print()

if __name__ == "__main__":
    seed_users()
