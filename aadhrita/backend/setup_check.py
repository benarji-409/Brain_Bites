#!/usr/bin/env python3
"""
Quick setup script for Remaindz backend.
Run this script to verify all connections are working.
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()

def check_environment():
    """Check if all required environment variables are set."""
    print("🔍 Checking environment variables...")
    
    required = ['MONGODB_URI', 'FIREBASE_CREDENTIALS_JSON', 'MODEL_API_KEY']
    missing = []
    
    for var in required:
        if not os.getenv(var):
            missing.append(var)
            print(f"  ❌ {var} not set")
        else:
            print(f"  ✅ {var} found")
    
    return len(missing) == 0

def check_mongodb():
    """Test MongoDB connection."""
    print("\n🗄️  Testing MongoDB connection...")
    try:
        from pymongo import MongoClient
        uri = os.getenv('MONGODB_URI')
        client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        print("  ✅ MongoDB connected successfully")
        return True
    except Exception as e:
        print(f"  ❌ MongoDB error: {str(e)}")
        return False

def check_firebase():
    """Test Firebase initialization."""
    print("\n🔥 Testing Firebase...")
    try:
        import firebase_admin
        from firebase_admin import credentials
        import json
        
        cred_json = os.getenv('FIREBASE_CREDENTIALS_JSON')
        if cred_json:
            cred = credentials.Certificate(json.loads(cred_json))
            print("  ✅ Firebase credentials valid")
            return True
        else:
            print("  ❌ Firebase credentials not found")
            return False
    except Exception as e:
        print(f"  ❌ Firebase error: {str(e)}")
        return False

def check_flask():
    """Check Flask installation."""
    print("\n🌐 Checking Flask...")
    try:
        import flask
        import flask_cors
        print(f"  ✅ Flask {flask.__version__} installed")
        print(f"  ✅ Flask-CORS installed")
        return True
    except ImportError as e:
        print(f"  ❌ Flask dependency missing: {str(e)}")
        return False

def main():
    """Run all checks."""
    print("=" * 50)
    print("  Remaindz Backend Setup Verification")
    print("=" * 50)
    
    all_good = True
    all_good &= check_environment()
    all_good &= check_flask()
    all_good &= check_mongodb()
    all_good &= check_firebase()
    
    print("\n" + "=" * 50)
    if all_good:
        print("✅ All checks passed! Ready to run the app.")
        print("\nStart the server with:")
        print("  python app.py")
    else:
        print("❌ Some checks failed. See above for details.")
        sys.exit(1)
    print("=" * 50)

if __name__ == '__main__':
    main()
