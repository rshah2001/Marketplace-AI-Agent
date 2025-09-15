#!/usr/bin/env python3
"""
Simple test script for the Marketplace AI Agent
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the app directory to the path
sys.path.insert(0, str(Path(__file__).parent / "app"))

from app.models import Location, UserQuery, ItemCondition
from app.ai_agent import MarketplaceAIAgent

async def test_agent():
    """Test the AI agent with sample data"""
    
    print("🤖 Testing Marketplace AI Agent...")
    
    # Create a test location
    location = Location(
        latitude=37.7749,
        longitude=-122.4194,
        city="San Francisco",
        state="CA",
        country="USA"
    )
    
    # Create a test user query
    user_query = UserQuery(
        location=location,
        budget_range=(10, 500),
        preferred_categories=[ItemCondition.GOOD, ItemCondition.LIKE_NEW],
        max_risk_level="medium",
        time_horizon="1_week"
    )
    
    # Initialize the agent
    agent = MarketplaceAIAgent()
    
    try:
        print("📊 Getting recommendations...")
        response = await agent.get_recommendations(user_query, max_recommendations=5)
        
        print(f"✅ Found {len(response.recommendations)} recommendations")
        
        for i, rec in enumerate(response.recommendations, 1):
            print(f"\n🎯 Recommendation #{i}:")
            print(f"   Item: {rec.item.title}")
            print(f"   Price: ${rec.item.price:.2f}")
            print(f"   Estimated Profit: ${rec.profit_analysis.net_profit:.2f}")
            print(f"   ROI: {rec.profit_analysis.roi_percentage:.1f}%")
            print(f"   Confidence: {rec.confidence_score:.1%}")
            print(f"   Reasoning: {rec.reasoning[:100]}...")
        
        print(f"\n📈 Market Insights:")
        print(f"   Total items analyzed: {response.market_insights.get('total_items_analyzed', 0)}")
        
        print(f"\n🗺️ Location Analysis:")
        print(f"   Local items: {response.location_analysis.get('local_items_count', 0)}")
        
    except Exception as e:
        print(f"❌ Error testing agent: {str(e)}")
        print("This is expected if API keys are not configured.")
        print("Please set up your .env file with the required API keys.")

def test_imports():
    """Test that all imports work correctly"""
    
    print("🔍 Testing imports...")
    
    try:
        from app.models import Location, UserQuery, ItemCondition, ItemCategory
        print("✅ Models imported successfully")
        
        from app.ai_agent import MarketplaceAIAgent
        print("✅ AI Agent imported successfully")
        
        from app.profit_calculator import ProfitCalculator
        print("✅ Profit Calculator imported successfully")
        
        from app.rag_system import RAGSystem
        print("✅ RAG System imported successfully")
        
        from app.data_collectors.ebay_collector import EbayCollector
        print("✅ eBay Collector imported successfully")
        
        from app.data_collectors.facebook_collector import FacebookCollector
        print("✅ Facebook Collector imported successfully")
        
        print("✅ All imports successful!")
        
    except ImportError as e:
        print(f"❌ Import error: {str(e)}")
        print("Please install the required dependencies: pip install -r requirements.txt")

def main():
    """Main test function"""
    
    print("🧪 Marketplace AI Agent Test Suite")
    print("=" * 50)
    
    # Test imports first
    test_imports()
    
    print("\n" + "=" * 50)
    
    # Test the agent (this will fail without API keys, which is expected)
    asyncio.run(test_agent())
    
    print("\n" + "=" * 50)
    print("🎉 Test completed!")
    print("\nTo run the full system:")
    print("1. Set up your .env file with API keys")
    print("2. Run: python run.py api (for API server)")
    print("3. Run: python run.py web (for web interface)")
    print("4. Or run: python run.py both (for both)")

if __name__ == "__main__":
    main()
