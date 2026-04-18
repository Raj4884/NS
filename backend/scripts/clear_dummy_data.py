import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app import create_app
from app.models.case import Case
from app.models.law import Law

def clear_dummy_data():
    app = create_app()
    with app.app_context():
        print("[*] Clearing all dummy data from MongoDB Atlas...")
        
        # Clear cases
        case_count = Case.objects.count()
        Case.objects.delete()
        print(f"[OK] Deleted {case_count} cases")
        
        # Clear laws
        law_count = Law.objects.count()
        Law.objects.delete()
        print(f"[OK] Deleted {law_count} laws")
        
        print("\n[OK] All dummy data removed!")
        print("[*] Database is now ready for real data from MongoDB Atlas")

if __name__ == "__main__":
    clear_dummy_data()
