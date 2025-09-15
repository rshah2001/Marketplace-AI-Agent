#!/usr/bin/env python3
"""
Simple test script for the Marketplace AI Agent - Basic functionality test
"""

import sys
import os
from pathlib import Path

# Add the app directory to the path
sys.path.insert(0, str(Path(__file__).parent / "app"))

def test_basic_imports():
    """Test basic imports without heavy dependencies"""
    
    print("🔍 Testing basic imports...")
    
    try:
        from app.config import settings
        print("✅ Config imported successfully")
        
        from app.models import Location, UserQuery, ItemCondition, ItemCategory
        print("✅ Models imported successfully")
        
        from app.profit_calculator import ProfitCalculator
        print("✅ Profit Calculator imported successfully")
        
        print("✅ All basic imports successful!")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {str(e)}")
        return False

def test_models():
    """Test model creation and validation"""
    
    print("\n🧪 Testing model creation...")
    
    try:
        from app.models import Location, UserQuery, ItemCondition, ItemCategory
        
        # Test Location model
        location = Location(
            latitude=37.7749,
            longitude=-122.4194,
            city="San Francisco",
            state="CA",
            country="USA"
        )
        print("✅ Location model created successfully")
        
        # Test UserQuery model
        user_query = UserQuery(
            location=location,
            budget_range=(10, 500),
            preferred_categories=[ItemCondition.GOOD, ItemCondition.LIKE_NEW],
            max_risk_level="medium",
            time_horizon="1_week"
        )
        print("✅ UserQuery model created successfully")
        
        # Test enums
        print(f"✅ Item conditions: {[c.value for c in ItemCondition]}")
        print(f"✅ Item categories: {[c.value for c in ItemCategory]}")
        
        return True
        
    except Exception as e:
        print(f"❌ Model test error: {str(e)}")
        return False

def test_profit_calculator():
    """Test profit calculator basic functionality"""
    
    print("\n💰 Testing profit calculator...")
    
    try:
        from app.profit_calculator import ProfitCalculator
        from app.models import MarketData, Location, ItemCategory, ItemCondition
        from datetime import datetime
        
        calculator = ProfitCalculator()
        
        # Create a test item
        location = Location(
            latitude=37.7749,
            longitude=-122.4194,
            city="San Francisco",
            state="CA",
            country="USA"
        )
        
        item = MarketData(
            source="test",
            listing_id="test_001",
            title="Test iPhone 12",
            price=300.0,
            condition=ItemCondition.GOOD,
            location=location,
            category=ItemCategory.ELECTRONICS,
            description="Test item",
            images=[],
            listing_date=datetime.now()
        )
        
        # Test profit calculation
        profit_analysis = calculator.calculate_profit_analysis(item, [])
        
        print(f"✅ Profit calculation successful:")
        print(f"   Purchase Price: ${profit_analysis.purchase_price:.2f}")
        print(f"   Est. Resale Price: ${profit_analysis.estimated_resale_price:.2f}")
        print(f"   Net Profit: ${profit_analysis.net_profit:.2f}")
        print(f"   ROI: {profit_analysis.roi_percentage:.1f}%")
        
        return True
        
    except Exception as e:
        print(f"❌ Profit calculator test error: {str(e)}")
        return False

def test_config():
    """Test configuration loading"""
    
    print("\n⚙️ Testing configuration...")
    
    try:
        from app.config import settings
        
        print(f"✅ Debug mode: {settings.debug}")
        print(f"✅ Log level: {settings.log_level}")
        print(f"✅ Vector DB path: {settings.vector_db_path}")
        
        # Test environment variable loading
        import os
        if os.getenv("OPENAI_API_KEY"):
            print("✅ OpenAI API key found in environment")
        else:
            print("⚠️ OpenAI API key not found (this is expected)")
        
        return True
        
    except Exception as e:
        print(f"❌ Config test error: {str(e)}")
        return False

def main():
    """Main test function"""
    
    print("🧪 Marketplace AI Agent - Basic Test Suite")
    print("=" * 50)
    
    tests = [
        ("Basic Imports", test_basic_imports),
        ("Model Creation", test_models),
        ("Profit Calculator", test_profit_calculator),
        ("Configuration", test_config)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔬 Running {test_name} test...")
        if test_func():
            passed += 1
            print(f"✅ {test_name} test passed!")
        else:
            print(f"❌ {test_name} test failed!")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All basic tests passed! The core system is working.")
        print("\n🚀 Next steps:")
        print("1. Set up your .env file with API keys")
        print("2. Install additional dependencies: pip install -r requirements.txt")
        print("3. Run the full system: python run.py api")
    else:
        print("⚠️ Some tests failed. Please check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
