from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
from typing import List, Optional
import uvicorn

from app.models import UserQuery, AgentResponse, Location, ItemCategory, ItemCondition
from app.ai_agent import MarketplaceAIAgent
from app.config import settings

# Configure logging
logging.basicConfig(level=getattr(logging, settings.log_level))
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Marketplace AI Agent",
    description="AI-powered agent for finding profitable flipping opportunities",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize AI agent
ai_agent = MarketplaceAIAgent()

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Marketplace AI Agent API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": "2024-01-01T00:00:00Z"}

@app.post("/recommendations", response_model=AgentResponse)
async def get_recommendations(
    location: Location,
    budget_min: float,
    budget_max: float,
    preferred_conditions: Optional[List[str]] = None,
    max_risk_level: str = "medium",
    time_horizon: str = "1_week",
    max_recommendations: int = 10
):
    """
    Get flipping recommendations based on user criteria
    
    Args:
        location: User's location
        budget_min: Minimum budget for purchases
        budget_max: Maximum budget for purchases
        preferred_conditions: Preferred item conditions
        max_risk_level: Maximum acceptable risk level
        time_horizon: Time horizon for flipping
        max_recommendations: Maximum number of recommendations to return
    """
    try:
        # Parse preferred conditions
        conditions = []
        if preferred_conditions:
            for condition_str in preferred_conditions:
                try:
                    condition = ItemCondition(condition_str)
                    conditions.append(condition)
                except ValueError:
                    logger.warning(f"Invalid condition: {condition_str}")
        
        # Create user query
        user_query = UserQuery(
            location=location,
            budget_range=(budget_min, budget_max),
            preferred_categories=conditions,  # Note: This should be conditions, not categories
            max_risk_level=max_risk_level,
            time_horizon=time_horizon
        )
        
        # Get recommendations
        response = await ai_agent.get_recommendations(user_query, max_recommendations)
        
        return response
        
    except Exception as e:
        logger.error(f"Error in recommendations endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/search")
async def search_items(
    query: str,
    location: Location,
    max_results: int = 20
):
    """
    Search for specific items across all platforms
    
    Args:
        query: Search query
        location: Search location
        max_results: Maximum number of results to return
    """
    try:
        results = await ai_agent.search_specific_item(query, location)
        
        # Limit results
        results = results[:max_results]
        
        return {
            "query": query,
            "location": location,
            "results": results,
            "count": len(results)
        }
        
    except Exception as e:
        logger.error(f"Error in search endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/categories")
async def get_categories():
    """Get available item categories"""
    return {
        "categories": [
            {"value": cat.value, "name": cat.value.replace("_", " ").title()}
            for cat in ItemCategory
        ]
    }

@app.get("/conditions")
async def get_conditions():
    """Get available item conditions"""
    return {
        "conditions": [
            {"value": cond.value, "name": cond.value.replace("_", " ").title()}
            for cond in ItemCondition
        ]
    }

@app.get("/trends/{category}")
async def get_market_trends(category: str):
    """
    Get market trends for a specific category
    
    Args:
        category: Item category to analyze
    """
    try:
        # Parse category
        try:
            item_category = ItemCategory(category)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid category: {category}")
        
        trends = ai_agent.get_market_trends(item_category)
        return trends
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in trends endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/trends")
async def get_all_trends():
    """Get market trends for all categories"""
    try:
        trends = ai_agent.get_market_trends()
        return trends
        
    except Exception as e:
        logger.error(f"Error in all trends endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze-item")
async def analyze_single_item(
    title: str,
    price: float,
    condition: str,
    category: str,
    location: Location,
    description: Optional[str] = None
):
    """
    Analyze a single item for flipping potential
    
    Args:
        title: Item title
        price: Item price
        condition: Item condition
        category: Item category
        location: Item location
        description: Optional item description
    """
    try:
        # Parse inputs
        try:
            item_condition = ItemCondition(condition)
            item_category = ItemCategory(category)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=f"Invalid input: {str(e)}")
        
        # Create mock market data
        from app.models import MarketData
        from datetime import datetime
        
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
        
        # Find similar items and calculate profit
        similar_items = await ai_agent.search_specific_item(title, location)
        
        if similar_items:
            # Use RAG system to generate recommendation
            from app.models import UserQuery
            user_query = UserQuery(
                location=location,
                budget_range=(price * 0.5, price * 2),
                preferred_categories=[item_condition],
                max_risk_level="medium",
                time_horizon="1_week"
            )
            
            recommendations = ai_agent.rag_system.generate_recommendations(
                user_query, similar_items, max_recommendations=1
            )
            
            if recommendations:
                return recommendations[0]
        
        # Fallback: basic profit calculation
        from app.profit_calculator import ProfitCalculator
        calculator = ProfitCalculator()
        profit_analysis = calculator.calculate_profit_analysis(item, similar_items)
        
        return {
            "item": item,
            "profit_analysis": profit_analysis,
            "confidence_score": 0.5,
            "reasoning": "Basic analysis based on limited market data",
            "risk_factors": ["Limited market data available"],
            "market_trend": "stable",
            "competition_level": "medium"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in analyze-item endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
