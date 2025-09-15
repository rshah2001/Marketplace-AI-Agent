import streamlit as st
import requests
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import asyncio
import sys
import os

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.models import Location, ItemCategory, ItemCondition
from app.ai_agent import MarketplaceAIAgent

# Page configuration
st.set_page_config(
    page_title="Marketplace AI Agent",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .recommendation-card {
        border: 1px solid #ddd;
        border-radius: 10px;
        padding: 1rem;
        margin: 1rem 0;
        background-color: #f9f9f9;
    }
    .profit-positive {
        color: #28a745;
        font-weight: bold;
    }
    .profit-negative {
        color: #dc3545;
        font-weight: bold;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #1f77b4;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'ai_agent' not in st.session_state:
    st.session_state.ai_agent = MarketplaceAIAgent()

def main():
    # Header
    st.markdown('<h1 class="main-header">🛒 Marketplace AI Agent</h1>', unsafe_allow_html=True)
    st.markdown("### Find profitable flipping opportunities with AI-powered insights")
    
    # Sidebar for user inputs
    with st.sidebar:
        st.header("🔧 Search Parameters")
        
        # Location input
        st.subheader("📍 Location")
        city = st.text_input("City", value="San Francisco")
        state = st.text_input("State", value="CA")
        country = st.text_input("Country", value="USA")
        
        # For demo purposes, use approximate coordinates
        location_coords = {
            "San Francisco": (37.7749, -122.4194),
            "New York": (40.7128, -74.0060),
            "Los Angeles": (34.0522, -118.2437),
            "Chicago": (41.8781, -87.6298),
            "Houston": (29.7604, -95.3698)
        }
        
        lat, lon = location_coords.get(city, (37.7749, -122.4194))
        
        location = Location(
            latitude=lat,
            longitude=lon,
            city=city,
            state=state,
            country=country
        )
        
        # Budget range
        st.subheader("💰 Budget Range")
        budget_min = st.number_input("Minimum Budget ($)", min_value=1, max_value=10000, value=10)
        budget_max = st.number_input("Maximum Budget ($)", min_value=budget_min, max_value=10000, value=500)
        
        # Preferred conditions
        st.subheader("📦 Preferred Conditions")
        conditions = st.multiselect(
            "Select conditions",
            options=[c.value for c in ItemCondition],
            default=[ItemCondition.GOOD.value, ItemCondition.LIKE_NEW.value]
        )
        
        # Risk level
        st.subheader("⚠️ Risk Tolerance")
        risk_level = st.selectbox(
            "Maximum Risk Level",
            options=["low", "medium", "high"],
            index=1
        )
        
        # Time horizon
        st.subheader("⏰ Time Horizon")
        time_horizon = st.selectbox(
            "Flipping Time Horizon",
            options=["immediate", "1_week", "1_month", "3_months"],
            index=1
        )
        
        # Max recommendations
        max_recommendations = st.slider("Max Recommendations", 1, 20, 10)
        
        # Search button
        search_button = st.button("🔍 Find Opportunities", type="primary", use_container_width=True)
    
    # Main content area
    if search_button:
        with st.spinner("🤖 AI Agent is analyzing market data..."):
            try:
                # Create user query
                from app.models import UserQuery
                
                # Parse conditions
                parsed_conditions = []
                for condition_str in conditions:
                    try:
                        condition = ItemCondition(condition_str)
                        parsed_conditions.append(condition)
                    except ValueError:
                        continue
                
                user_query = UserQuery(
                    location=location,
                    budget_range=(budget_min, budget_max),
                    preferred_categories=parsed_conditions,
                    max_risk_level=risk_level,
                    time_horizon=time_horizon
                )
                
                # Get recommendations
                response = asyncio.run(st.session_state.ai_agent.get_recommendations(
                    user_query, max_recommendations
                ))
                
                # Display results
                display_recommendations(response)
                display_market_insights(response.market_insights)
                display_location_analysis(response.location_analysis)
                
            except Exception as e:
                st.error(f"Error getting recommendations: {str(e)}")
                st.info("This might be due to missing API keys or network issues. Check the configuration.")
    
    # Additional features
    st.markdown("---")
    
    # Item analysis section
    st.header("🔍 Analyze Specific Item")
    
    col1, col2 = st.columns(2)
    
    with col1:
        item_title = st.text_input("Item Title", placeholder="e.g., iPhone 12 Pro")
        item_price = st.number_input("Item Price ($)", min_value=0.01, value=300.0)
        item_condition = st.selectbox("Condition", options=[c.value for c in ItemCondition])
        item_category = st.selectbox("Category", options=[c.value for c in ItemCategory])
    
    with col2:
        item_description = st.text_area("Description (optional)", height=100)
        analyze_item_button = st.button("📊 Analyze Item", type="secondary")
    
    if analyze_item_button and item_title:
        with st.spinner("Analyzing item..."):
            try:
                # Create location from sidebar
                item_location = Location(
                    latitude=lat,
                    longitude=lon,
                    city=city,
                    state=state,
                    country=country
                )
                
                # Analyze item
                analysis = asyncio.run(analyze_single_item(
                    item_title, item_price, item_condition, item_category,
                    item_location, item_description
                ))
                
                display_item_analysis(analysis)
                
            except Exception as e:
                st.error(f"Error analyzing item: {str(e)}")

def display_recommendations(response):
    """Display flipping recommendations"""
    st.header("🎯 Top Flipping Opportunities")
    
    if not response.recommendations:
        st.warning("No recommendations found. Try adjusting your search criteria.")
        return
    
    for i, rec in enumerate(response.recommendations, 1):
        with st.expander(f"#{i} {rec.item.title} - ${rec.profit_analysis.net_profit:.2f} Profit"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("**Item Details**")
                st.write(f"**Price:** ${rec.item.price:.2f}")
                st.write(f"**Condition:** {rec.item.condition.value.replace('_', ' ').title()}")
                st.write(f"**Category:** {rec.item.category.value.replace('_', ' ').title()}")
                st.write(f"**Source:** {rec.item.source.title()}")
                if rec.item.location:
                    st.write(f"**Location:** {rec.item.location.city}, {rec.item.location.state}")
            
            with col2:
                st.markdown("**Profit Analysis**")
                st.write(f"**Est. Resale:** ${rec.profit_analysis.estimated_resale_price:.2f}")
                st.write(f"**Net Profit:** ${rec.profit_analysis.net_profit:.2f}")
                st.write(f"**ROI:** {rec.profit_analysis.roi_percentage:.1f}%")
                st.write(f"**Margin:** {rec.profit_analysis.profit_margin:.1f}%")
                
                # Color-code profit
                if rec.profit_analysis.net_profit > 0:
                    st.markdown(f'<p class="profit-positive">💰 Profitable Opportunity!</p>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<p class="profit-negative">❌ Not Profitable</p>', unsafe_allow_html=True)
            
            with col3:
                st.markdown("**Market Info**")
                st.write(f"**Confidence:** {rec.confidence_score:.1%}")
                st.write(f"**Trend:** {rec.market_trend.replace('_', ' ').title()}")
                st.write(f"**Competition:** {rec.competition_level.title()}")
                st.write(f"**Risk Level:** {len(rec.risk_factors)} factors")
            
            # Reasoning
            st.markdown("**🤖 AI Reasoning:**")
            st.write(rec.reasoning)
            
            # Risk factors
            if rec.risk_factors:
                st.markdown("**⚠️ Risk Factors:**")
                for risk in rec.risk_factors:
                    st.write(f"• {risk}")

def display_market_insights(insights):
    """Display market insights"""
    st.header("📈 Market Insights")
    
    if "error" in insights:
        st.warning(insights["error"])
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📊 Category Breakdown")
        if "category_breakdown" in insights:
            category_data = []
            for category, data in insights["category_breakdown"].items():
                category_data.append({
                    "Category": category.replace("_", " ").title(),
                    "Count": data["count"],
                    "Avg Price": f"${data['avg_price']:.2f}",
                    "Trend": data["trend"].replace("_", " ").title()
                })
            
            if category_data:
                df = pd.DataFrame(category_data)
                st.dataframe(df, use_container_width=True)
    
    with col2:
        st.markdown("### 💰 Budget Analysis")
        if "budget_range_analysis" in insights:
            budget_data = insights["budget_range_analysis"]
            st.metric("Items in Budget", budget_data["items_in_budget"])
            st.write(f"Budget Range: ${budget_data['budget_range'][0]} - ${budget_data['budget_range'][1]}")
        
        # Create a simple chart
        if "category_breakdown" in insights:
            categories = list(insights["category_breakdown"].keys())
            counts = [insights["category_breakdown"][cat]["count"] for cat in categories]
            
            fig = px.bar(
                x=[cat.replace("_", " ").title() for cat in categories],
                y=counts,
                title="Items by Category",
                labels={"x": "Category", "y": "Count"}
            )
            st.plotly_chart(fig, use_container_width=True)

def display_location_analysis(location_analysis):
    """Display location-specific analysis"""
    st.header("🗺️ Location Analysis")
    
    if location_analysis.get("local_items_count", 0) == 0:
        st.warning("Limited local market data available")
        return
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Local Items", location_analysis["local_items_count"])
    
    with col2:
        st.metric("Avg Local Price", f"${location_analysis['local_avg_price']:.2f}")
    
    with col3:
        price_range = location_analysis["local_price_range"]
        st.metric("Price Range", f"${price_range[0]:.2f} - ${price_range[1]:.2f}")
    
    # Local category breakdown
    if "local_category_breakdown" in location_analysis:
        st.markdown("### 🏠 Local Category Breakdown")
        local_data = []
        for category, data in location_analysis["local_category_breakdown"].items():
            local_data.append({
                "Category": category.replace("_", " ").title(),
                "Count": data["count"],
                "Avg Price": f"${data['avg_price']:.2f}"
            })
        
        if local_data:
            df = pd.DataFrame(local_data)
            st.dataframe(df, use_container_width=True)

def display_item_analysis(analysis):
    """Display single item analysis"""
    st.header("📊 Item Analysis Results")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 💰 Profit Analysis")
        profit = analysis["profit_analysis"]
        st.metric("Net Profit", f"${profit['net_profit']:.2f}")
        st.metric("ROI", f"{profit['roi_percentage']:.1f}%")
        st.metric("Profit Margin", f"{profit['profit_margin']:.1f}%")
        
        if profit["net_profit"] > 0:
            st.success("✅ This item shows profit potential!")
        else:
            st.error("❌ This item may not be profitable")
    
    with col2:
        st.markdown("### 📈 Market Assessment")
        st.metric("Confidence Score", f"{analysis['confidence_score']:.1%}")
        st.write(f"**Market Trend:** {analysis['market_trend'].replace('_', ' ').title()}")
        st.write(f"**Competition:** {analysis['competition_level'].title()}")
        
        if analysis["risk_factors"]:
            st.markdown("**⚠️ Risk Factors:**")
            for risk in analysis["risk_factors"]:
                st.write(f"• {risk}")
    
    st.markdown("### 🤖 AI Reasoning")
    st.write(analysis["reasoning"])

async def analyze_single_item(title, price, condition, category, location, description):
    """Analyze a single item"""
    from app.models import MarketData
    from datetime import datetime
    
    # Parse inputs
    item_condition = ItemCondition(condition)
    item_category = ItemCategory(category)
    
    # Create market data
    item = MarketData(
        source="manual",
        listing_id="manual_001",
        title=title,
        price=price,
        condition=item_condition,
        location=location,
        category=item_category,
        description=description or "",
        images=[],
        listing_date=datetime.now()
    )
    
    # Find similar items
    similar_items = await st.session_state.ai_agent.search_specific_item(title, location)
    
    # Calculate profit analysis
    from app.profit_calculator import ProfitCalculator
    calculator = ProfitCalculator()
    profit_analysis = calculator.calculate_profit_analysis(item, similar_items)
    
    # Generate basic analysis
    confidence_score = 0.7 if len(similar_items) > 5 else 0.4
    risk_factors = []
    
    if profit_analysis.profit_margin < 20:
        risk_factors.append("Low profit margin")
    if len(similar_items) < 3:
        risk_factors.append("Limited market data")
    
    return {
        "profit_analysis": profit_analysis,
        "confidence_score": confidence_score,
        "reasoning": f"Based on {len(similar_items)} similar items found, this item shows {'good' if profit_analysis.net_profit > 0 else 'limited'} profit potential.",
        "risk_factors": risk_factors,
        "market_trend": "stable",
        "competition_level": "medium" if len(similar_items) > 10 else "low"
    }

if __name__ == "__main__":
    main()
