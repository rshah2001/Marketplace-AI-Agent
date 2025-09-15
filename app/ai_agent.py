import logging
from typing import List, Dict, Any, Optional
import asyncio
from datetime import datetime

from app.models import (
    UserQuery, AgentResponse, FlippingRecommendation, 
    MarketData, Location, ItemCategory
)
from app.data_collectors.ebay_collector import EbayCollector
from app.data_collectors.facebook_collector import FacebookCollector
from app.rag_system import RAGSystem
from app.profit_calculator import ProfitCalculator
from app.config import settings

logger = logging.getLogger(__name__)

class MarketplaceAIAgent:
    """Main AI agent for marketplace flipping recommendations"""
    
    def __init__(self):
        self.rag_system = RAGSystem()
        self.profit_calculator = ProfitCalculator()
        self.data_collectors = {
            "ebay": EbayCollector(),
            "facebook": FacebookCollector()
        }
    
    async def get_recommendations(
        self, 
        user_query: UserQuery,
        max_recommendations: int = 10
    ) -> AgentResponse:
        """Get flipping recommendations based on user query"""
        
        logger.info(f"Processing recommendation request for {user_query.location.city}")
        
        try:
            # Collect market data from multiple sources
            all_market_data = await self._collect_market_data(user_query)
            
            if not all_market_data:
                logger.warning("No market data collected")
                return self._create_empty_response(user_query)
            
            # Add market data to RAG system
            self.rag_system.add_market_data(all_market_data)
            
            # Generate recommendations using RAG
            recommendations = self.rag_system.generate_recommendations(
                user_query, all_market_data, max_recommendations
            )
            
            # Generate market insights
            market_insights = self._generate_market_insights(all_market_data, user_query)
            
            # Generate location analysis
            location_analysis = self._generate_location_analysis(all_market_data, user_query.location)
            
            return AgentResponse(
                recommendations=recommendations,
                market_insights=market_insights,
                location_analysis=location_analysis,
                timestamp=datetime.now()
            )
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {str(e)}")
            return self._create_empty_response(user_query)
    
    async def _collect_market_data(self, user_query: UserQuery) -> List[MarketData]:
        """Collect market data from all available sources"""
        
        all_data = []
        
        # Collect from each data source
        for source_name, collector in self.data_collectors.items():
            try:
                async with collector:
                    # Determine categories to search
                    categories = self._get_categories_for_budget(user_query.budget_range)
                    
                    # Collect trending items
                    items = await collector.collect_trending_items(
                        user_query.location, 
                        categories, 
                        max_items=50
                    )
                    
                    all_data.extend(items)
                    logger.info(f"Collected {len(items)} items from {source_name}")
                    
            except Exception as e:
                logger.error(f"Error collecting data from {source_name}: {str(e)}")
                continue
        
        return all_data
    
    def _get_categories_for_budget(self, budget_range: tuple[float, float]) -> List[ItemCategory]:
        """Determine relevant categories based on budget range"""
        
        avg_budget = (budget_range[0] + budget_range[1]) / 2
        
        if avg_budget < 25:
            return [ItemCategory.CLOTHING, ItemCategory.BOOKS, ItemCategory.TOYS]
        elif avg_budget < 100:
            return [ItemCategory.ELECTRONICS, ItemCategory.CLOTHING, ItemCategory.SPORTS, ItemCategory.HOME_GARDEN]
        elif avg_budget < 500:
            return [ItemCategory.ELECTRONICS, ItemCategory.FURNITURE, ItemCategory.SPORTS, ItemCategory.COLLECTIBLES]
        else:
            return [ItemCategory.ELECTRONICS, ItemCategory.FURNITURE, ItemCategory.AUTOMOTIVE, ItemCategory.COLLECTIBLES]
    
    def _generate_market_insights(self, market_data: List[MarketData], user_query: UserQuery) -> Dict[str, Any]:
        """Generate market insights based on collected data"""
        
        if not market_data:
            return {"error": "No market data available"}
        
        # Analyze by category
        category_analysis = {}
        for category in ItemCategory:
            category_items = [item for item in market_data if item.category == category]
            if category_items:
                prices = [item.price for item in category_items]
                category_analysis[category.value] = {
                    "count": len(category_items),
                    "avg_price": sum(prices) / len(prices),
                    "min_price": min(prices),
                    "max_price": max(prices),
                    "trend": self.profit_calculator.analyze_market_trend(category_items)
                }
        
        # Analyze by condition
        condition_analysis = {}
        for condition in ["new", "like_new", "good", "fair", "poor"]:
            condition_items = [item for item in market_data if item.condition.value == condition]
            if condition_items:
                prices = [item.price for item in condition_items]
                condition_analysis[condition] = {
                    "count": len(condition_items),
                    "avg_price": sum(prices) / len(prices)
                }
        
        # Analyze by source
        source_analysis = {}
        for source in set(item.source for item in market_data):
            source_items = [item for item in market_data if item.source == source]
            if source_items:
                prices = [item.price for item in source_items]
                source_analysis[source] = {
                    "count": len(source_items),
                    "avg_price": sum(prices) / len(prices)
                }
        
        return {
            "total_items_analyzed": len(market_data),
            "category_breakdown": category_analysis,
            "condition_breakdown": condition_analysis,
            "source_breakdown": source_analysis,
            "budget_range_analysis": {
                "items_in_budget": len([item for item in market_data 
                                      if user_query.budget_range[0] <= item.price <= user_query.budget_range[1]]),
                "budget_range": user_query.budget_range
            }
        }
    
    def _generate_location_analysis(self, market_data: List[MarketData], location: Location) -> Dict[str, Any]:
        """Generate location-specific analysis"""
        
        # Filter items by location proximity
        local_items = []
        for item in market_data:
            if item.location:
                # Simple proximity check (in real implementation, use proper distance calculation)
                if (abs(item.location.latitude - location.latitude) < 0.5 and
                    abs(item.location.longitude - location.longitude) < 0.5):
                    local_items.append(item)
        
        if not local_items:
            return {
                "local_items_count": 0,
                "message": "Limited local market data available"
            }
        
        # Analyze local market
        local_prices = [item.price for item in local_items]
        local_categories = {}
        for item in local_items:
            category = item.category.value
            if category not in local_categories:
                local_categories[category] = []
            local_categories[category].append(item.price)
        
        category_analysis = {}
        for category, prices in local_categories.items():
            category_analysis[category] = {
                "count": len(prices),
                "avg_price": sum(prices) / len(prices),
                "min_price": min(prices),
                "max_price": max(prices)
            }
        
        return {
            "local_items_count": len(local_items),
            "local_avg_price": sum(local_prices) / len(local_prices),
            "local_price_range": [min(local_prices), max(local_prices)],
            "local_category_breakdown": category_analysis,
            "location": {
                "city": location.city,
                "state": location.state
            }
        }
    
    def _create_empty_response(self, user_query: UserQuery) -> AgentResponse:
        """Create empty response when no data is available"""
        
        return AgentResponse(
            recommendations=[],
            market_insights={
                "error": "No market data available",
                "suggestion": "Try adjusting your search criteria or location"
            },
            location_analysis={
                "local_items_count": 0,
                "message": "No local market data found"
            },
            timestamp=datetime.now()
        )
    
    async def search_specific_item(self, query: str, location: Location) -> List[MarketData]:
        """Search for specific items across all platforms"""
        
        all_results = []
        
        for source_name, collector in self.data_collectors.items():
            try:
                async with collector:
                    results = await collector.search_items(query, location)
                    all_results.extend(results)
                    logger.info(f"Found {len(results)} items for '{query}' on {source_name}")
                    
            except Exception as e:
                logger.error(f"Error searching {source_name} for '{query}': {str(e)}")
                continue
        
        return all_results
    
    def get_market_trends(self, category: Optional[ItemCategory] = None) -> Dict[str, Any]:
        """Get market trends for a specific category or overall"""
        
        # This would typically query the vector database for trend analysis
        # For now, return a placeholder structure
        
        return {
            "category": category.value if category else "all",
            "trending_items": [],
            "price_trends": {},
            "demand_indicators": {},
            "seasonal_factors": {}
        }
