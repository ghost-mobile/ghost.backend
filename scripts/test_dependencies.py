#!/usr/bin/env python3
"""
GHOST Backend - Simple Dependency Test
Version: 1.0.0

Test simple des dépendances critiques.
"""

import sys
import importlib

def test_critical_imports():
    """Test des imports critiques."""
    critical_modules = [
        ('fastapi', 'FastAPI'),
        ('uvicorn', 'Uvicorn'),
        ('tortoise', 'Tortoise ORM'),
        ('pydantic', 'Pydantic'),
        ('passlib', 'Passlib'),
        ('jose', 'Python-JOSE'),
        ('dotenv', 'Python-dotenv'),
        ('aiofiles', 'Aiofiles'),
        ('httpx', 'HTTPX'),
        ('PIL', 'Pillow'),
        ('pytest', 'Pytest'),
        ('black', 'Black'),
        ('isort', 'Isort'),
        ('flake8', 'Flake8'),
        ('mypy', 'MyPy'),
        ('bandit', 'Bandit')
    ]
    
    print("🔍 Testing critical dependencies...")
    print("=" * 50)
    
    success_count = 0
    total_count = len(critical_modules)
    
    for module_name, display_name in critical_modules:
        try:
            importlib.import_module(module_name)
            print(f"✅ {display_name} - OK")
            success_count += 1
        except ImportError as e:
            print(f"❌ {display_name} - FAILED: {e}")
    
    print("=" * 50)
    print(f"Results: {success_count}/{total_count} dependencies OK")
    
    if success_count == total_count:
        print("🎉 All dependencies are working correctly!")
        return True
    else:
        print("⚠️ Some dependencies are missing or broken.")
        return False

def test_functionality():
    """Test basic functionality."""
    print("\n🧪 Testing basic functionality...")
    print("=" * 50)
    
    try:
        # Test FastAPI
        from fastapi import FastAPI
        app = FastAPI()
        print("✅ FastAPI - Basic functionality OK")
        
        # Test Pydantic
        from pydantic import BaseModel
        class TestModel(BaseModel):
            name: str
        model = TestModel(name="test")
        print("✅ Pydantic - Models OK")
        
        # Test JWT
        from jose import jwt
        token = jwt.encode({"test": "data"}, "secret", algorithm="HS256")
        decoded = jwt.decode(token, "secret", algorithms=["HS256"])
        print("✅ JWT - Token handling OK")
        
        # Test password hashing
        from passlib.context import CryptContext
        pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")
        hashed = pwd_context.hash("test")
        verified = pwd_context.verify("test", hashed)
        if verified:
            print("✅ Argon2 - Password hashing OK")
        
        print("=" * 50)
        print("🎉 All functionality tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Functionality test failed: {e}")
        print("=" * 50)
        return False

def main():
    """Main function."""
    print("🐍 GHOST Backend - Dependency Test")
    print("=" * 50)
    
    # Test imports
    imports_ok = test_critical_imports()
    
    # Test functionality
    functionality_ok = test_functionality()
    
    # Final result
    if imports_ok and functionality_ok:
        print("\n🎉 ALL TESTS PASSED!")
        print("Your environment is ready for development.")
        return True
    else:
        print("\n❌ SOME TESTS FAILED!")
        print("Please check the errors above and fix them.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)