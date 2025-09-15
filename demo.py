#!/usr/bin/env python3
"""
Demo script for the Marketplace AI Agent
Shows the system working with mock data
"""

import sys
import os
from pathlib import Path
from datetime import datetime

# Add the app directory to the path
sys.path.insert(0, str(Path(__file__).parent / "app"))

from app.models import Location, UserQuery, ItemCondition, ItemCategory, MarketData, ProfitAnalysis
from app.profit_calculator import ProfitCalculator

def create_mock_market_data():
    """Create mock market data for demonstration"""
    
    location = Location(
        latitude=37.7749,
        longitude=-122.4194,
        city="San Francisco",
        state="CA",
        country="USA"
    )
    
    mock_items = [
        MarketData(
            source="ebay",
            listing_id="ebay_001",
            title="iPhone 12 Pro 128GB - Good Condition",
            price=450.0,
            condition=ItemCondition.GOOD,
            location=location,
            category=ItemCategory.ELECTRONICS,
            description="iPhone 12 Pro in good working condition, minor scratches",
            images=[],
            listing_date=datetime.now()
        ),
        MarketData(
            source="facebook",
            listing_id="fb_001",
            title="Nike Air Jordan 1 Retro High - Size 10",
            price=120.0,
            condition=ItemCondition.LIKE_NEW,
            location=location,
            category=ItemCategory.CLOTHING,
            description="Barely worn Jordan 1s, excellent condition",
            images=[],
            listing_date=datetime.now()
        ),
        MarketData(
            source="ebay",
            listing_id="ebay_002",
            title="MacBook Pro 13-inch 2020 - M1 Chip",
            price=800.0,
            condition=ItemCondition.LIKE_NEW,
            location=location,
            category=ItemCategory.ELECTRONICS,
            description="MacBook Pro with M1 chip, like new condition",
            images=[],
            listing_date=datetime.now()
        ),
        MarketData(
            source="facebook",
            listing_id="fb_002",
            title="Vintage Leather Jacket - Size M",
            price=85.0,
            condition=ItemCondition.GOOD,
            location=location,
            category=ItemCategory.CLOTHING,
            description="Vintage leather jacket, some wear but good condition",
            images=[],
            listing_date=datetime.now()
        ),
        MarketData(
            source="ebay",
            listing_id="ebay_003",
            title="Gaming Chair - Ergonomic Office Chair",
            price=150.0,
            condition=ItemCondition.GOOD,
            location=location,
            category=ItemCategory.FURNITURE,
            description="Gaming chair in good condition, minor wear",
            images=[],
            listing_date=datetime.now()
        )
    ]
    
    return mock_items

def analyze_items(market_items, user_query):
    """Analyze items and provide recommendations"""
    
    calculator = ProfitCalculator()
    recommendations = []
    
    print("🔍 Analyzing market items...")
    print("=" * 60)
    
    for item in market_items:
        # Filter by budget
        if not (user_query.budget_range[0] <= item.price <= user_query.budget_range[1]):
            continue
        
        # Filter by preferred conditions
        if user_query.preferred_categories and item.condition not in user_query.preferred_categories:
            continue
        
        # Find similar items (mock)
        similar_items = [i for i in market_items if i.category == item.category and i.listing_id != item.listing_id]
        
        # Calculate profit analysis
        profit_analysis = calculator.calculate_profit_analysis(item, similar_items)
        
        # Skip items with negative profit
        if profit_analysis.net_profit <= 0:
            continue
        
        # Calculate confidence score (simplified)
        confidence_score = 0.7 if len(similar_items) > 2 else 0.5
        
        # Generate reasoning
        reasoning = generate_reasoning(item, profit_analysis, similar_items)
        
        # Identify risk factors
        risk_factors = identify_risk_factors(item, profit_analysis, similar_items)
        
        recommendations.append({
            'item': item,
            'profit_analysis': profit_analysis,
            'confidence_score': confidence_score,
            'reasoning': reasoning,
            'risk_factors': risk_factors,
            'similar_items_count': len(similar_items)
        })
    
    return recommendations

def generate_reasoning(item, profit_analysis, similar_items):
    """Generate reasoning for the recommendation"""
    
    roi = profit_analysis.roi_percentage
    profit = profit_analysis.net_profit
    
    if roi > 50:
        return f"Excellent opportunity! High ROI of {roi:.1f}% with ${profit:.2f} potential profit. Strong market demand for {item.category.value} items."
    elif roi > 25:
        return f"Good opportunity with {roi:.1f}% ROI and ${profit:.2f} potential profit. Market shows steady demand."
    else:
        return f"Moderate opportunity with {roi:.1f}% ROI. Consider market competition and timing."

def identify_risk_factors(item, profit_analysis, similar_items):
    """Identify potential risk factors"""
    
    risks = []
    
    if profit_analysis.profit_margin < 20:
        risks.append("Low profit margin")
    
    if len(similar_items) > 10:
        risks.append("High competition")
    
    if item.condition in [ItemCondition.FAIR, ItemCondition.POOR]:
        risks.append("Item condition may require significant repair")
    
    if profit_analysis.shipping_cost > profit_analysis.net_profit * 0.3:
        risks.append("High shipping costs relative to profit")
    
    if len(similar_items) < 3:
        risks.append("Limited market data for price estimation")
    
    return risks

def display_recommendations(recommendations):
    """Display recommendations in a nice format"""
    
    if not recommendations:
        print("❌ No profitable opportunities found with current criteria.")
        return
    
    print(f"\n🎯 Found {len(recommendations)} profitable opportunities!")
    print("=" * 60)
    
    # Sort by ROI
    recommendations.sort(key=lambda x: x['profit_analysis'].roi_percentage, reverse=True)
    
    for i, rec in enumerate(recommendations, 1):
        item = rec['item']
        profit = rec['profit_analysis']
        
        print(f"\n🏆 Recommendation #{i}")
        print(f"   📱 Item: {item.title}")
        print(f"   💰 Purchase Price: ${item.price:.2f}")
        print(f"   📈 Est. Resale Price: ${profit.estimated_resale_price:.2f}")
        print(f"   💵 Net Profit: ${profit.net_profit:.2f}")
        print(f"   📊 ROI: {profit.roi_percentage:.1f}%")
        print(f"   🎯 Confidence: {rec['confidence_score']:.1%}")
        print(f"   📦 Condition: {item.condition.value.replace('_', ' ').title()}")
        print(f"   🏷️ Category: {item.category.value.replace('_', ' ').title()}")
        print(f"   🛒 Source: {item.source.title()}")
        
        if rec['risk_factors']:
            print(f"   ⚠️ Risks: {', '.join(rec['risk_factors'])}")
        
        print(f"   🤖 AI Reasoning: {rec['reasoning']}")
        print("-" * 60)

def display_market_insights(market_items, user_query):
    """Display market insights"""
    
    print("\n📈 Market Insights")
    print("=" * 60)
    
    # Category breakdown
    categories = {}
    for item in market_items:
        cat = item.category.value
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(item.price)
    
    print("📊 Category Analysis:")
    for category, prices in categories.items():
        avg_price = sum(prices) / len(prices)
        print(f"   {category.replace('_', ' ').title()}: {len(prices)} items, avg ${avg_price:.2f}")
    
    # Budget analysis
    in_budget = [item for item in market_items 
                if user_query.budget_range[0] <= item.price <= user_query.budget_range[1]]
    
    print(f"\n💰 Budget Analysis:")
    print(f"   Items in budget range (${user_query.budget_range[0]}-${user_query.budget_range[1]}): {len(in_budget)}")
    
    if in_budget:
        avg_budget_price = sum(item.price for item in in_budget) / len(in_budget)
        print(f"   Average price in budget: ${avg_budget_price:.2f}")

def main():
    """Main demo function"""
    
    print("🛒 Marketplace AI Agent - Demo")
    print("=" * 60)
    print("This demo shows how the AI agent analyzes market data")
    print("and provides flipping recommendations.\n")
    
    # Create user query
    location = Location(
        latitude=37.7749,
        longitude=-122.4194,
        city="San Francisco",
        state="CA",
        country="USA"
    )
    
    user_query = UserQuery(
        location=location,
        budget_range=(50, 1000),
        preferred_categories=[ItemCondition.GOOD, ItemCondition.LIKE_NEW],
        max_risk_level="medium",
        time_horizon="1_week"
    )
    
    print(f"👤 User Profile:")
    print(f"   Location: {user_query.location.city}, {user_query.location.state}")
    print(f"   Budget: ${user_query.budget_range[0]} - ${user_query.budget_range[1]}")
    print(f"   Preferred Conditions: {[c.value for c in user_query.preferred_categories]}")
    print(f"   Risk Tolerance: {user_query.max_risk_level}")
    
    # Create mock market data
    market_items = create_mock_market_data()
    
    print(f"\n📦 Market Data: {len(market_items)} items collected")
    
    # Display market insights
    display_market_insights(market_items, user_query)
    
    # Analyze items and get recommendations
    recommendations = analyze_items(market_items, user_query)
    
    # Display recommendations
    display_recommendations(recommendations)
    
    print("\n🎉 Demo completed!")
    print("\n💡 This is a simplified demo. The full system includes:")
    print("   • Real-time data collection from multiple platforms")
    print("   • Advanced AI-powered recommendations using RAG")
    print("   • Vector database for similarity search")
    print("   • Web interface for easy interaction")
    print("   • API endpoints for integration")
    
    print("\n🚀 To run the full system:")
    print("   1. Set up your .env file with API keys")
    print("   2. Install all dependencies: pip install -r requirements.txt")
    print("   3. Run: python run.py api (for API server)")
    print("   4. Run: python run.py web (for web interface)")

if __name__ == "__main__":
    main()
