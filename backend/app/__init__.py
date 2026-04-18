from flask import Flask
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_socketio import SocketIO
from mongoengine import connect
from dotenv import load_dotenv
import os
import sys

# Initialize SocketIO globally
socketio = SocketIO(cors_allowed_origins="*", async_mode='eventlet')

def flush_print(msg):
    print(msg)
    sys.stdout.flush()

load_dotenv()

jwt = JWTManager()

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = 'nyaysetu-jwt-secret-2026'
    app.config['JWT_SECRET_KEY'] = 'nyaysetu-jwt-secret-2026'
    
    # MongoDB Connection
    mongo_uri = os.getenv('MONGO_URI')
    if not mongo_uri:
        flush_print("❌ ERROR: MONGO_URI not found in environment!")
        sys.exit(1)
        
    flush_print(f"Connecting to Atlas Cloud...")
    try:
        connect(host=mongo_uri, serverSelectionTimeoutMS=10000)
        flush_print(f"Connected to @{mongo_uri.split('/')[-1].split('?')[0]} successfully.")
    except Exception as e:
        flush_print(f"❌ Connection Failed: {e}")
    
    # Extensions
    jwt.init_app(app)
    CORS(app)
    socketio.init_app(app)
    flush_print("Flask app initialized with extensions.")
    
    # Blueprints
    from app.routes.auth import auth_bp
    from app.routes.cases import cases_bp
    from app.routes.laws import laws_bp
    from app.routes.notifications import notifications_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(cases_bp, url_prefix='/api/cases')
    app.register_blueprint(laws_bp, url_prefix='/api/laws')
    app.register_blueprint(notifications_bp, url_prefix='/api/notifications')
    
    return app
