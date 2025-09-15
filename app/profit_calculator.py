import logging
from typing import Dict, List, Tuple
from datetime import datetime, timedelta
import statistics

from app.models import MarketData, ProfitAnalysis, ItemCategory, ItemCondition, Location

logger = logging.getLogger(__name__)

class ProfitCalculator:
    """Calculate profit potential for flipping items"""
    
    def __init__(self):
        # Platform fee percentages
        self.platform_fees = {
            "ebay": 0.13,  # 13% final value fee
            "facebook": 0.0,  # Free
            "amazon": 0.15,  # 15% referral fee
            "mercari": 0.10,  # 10% selling fee
            "poshmark": 0.20,  # 20% commission
            "depop": 0.10,  # 10% fee
        }
        
        # Shipping cost estimates by category and weight
        self.shipping_costs = {
            ItemCategory.ELECTRONICS: {"light": 8.0, "medium": 15.0, "heavy": 25.0},
            ItemCategory.CLOTHING: {"light": 5.0, "medium": 8.0, "heavy": 12.0},
            ItemCategory.FURNITURE: {"light": 20.0, "medium": 50.0, "heavy": 100.0},
            ItemCategory.BOOKS: {"light": 4.0, "medium": 6.0, "heavy": 10.0},
            ItemCategory.TOYS: {"light": 6.0, "medium": 10.0, "heavy": 15.0},
            ItemCategory.SPORTS: {"light": 10.0, "medium": 20.0, "heavy": 35.0},
            ItemCategory.COLLECTIBLES: {"light": 5.0, "medium": 8.0, "heavy": 12.0},
            ItemCategory.AUTOMOTIVE: {"light": 15.0, "medium": 25.0, "heavy": 50.0},
            ItemCategory.HOME_GARDEN: {"light": 8.0, "medium": 15.0, "heavy": 30.0},
            ItemCategory.OTHER: {"light": 6.0, "medium": 10.0, "heavy": 18.0}
        }
        
        # Cleaning/repair cost estimates by condition
        self.repair_costs = {
            ItemCondition.NEW: 0.0,
            ItemCondition.LIKE_NEW: 5.0,
            ItemCondition.GOOD: 15.0,
            ItemCondition.FAIR: 30.0,
            ItemCondition.POOR: 50.0
        }
        
        # Market trend multipliers (based on historical data)
        self.trend_multipliers = {
            "trending_up": 1.2,
            "stable": 1.0,
            "trending_down": 0.8
        }
    
    def calculate_profit_analysis(
        self, 
        item: MarketData, 
        similar_items: List[MarketData],
        market_trend: str = "stable"
    ) -> ProfitAnalysis:
        """Calculate comprehensive profit analysis for an item"""
        
        # Estimate resale price based on similar items
        estimated_resale_price = self._estimate_resale_price(item, similar_items, market_trend)
        
        # Calculate costs
        cleaning_repair_cost = self._estimate_cleaning_repair_cost(item)
        shipping_cost = self._estimate_shipping_cost(item)
        platform_fees = self._calculate_platform_fees(estimated_resale_price, item.source)
        
        # Calculate profit metrics
        total_costs = cleaning_repair_cost + shipping_cost + platform_fees
        net_profit = estimated_resale_price - item.price - total_costs
        profit_margin = (net_profit / estimated_resale_price) * 100 if estimated_resale_price > 0 else 0
        roi_percentage = (net_profit / item.price) * 100 if item.price > 0 else 0
        
        return ProfitAnalysis(
            purchase_price=item.price,
            estimated_resale_price=estimated_resale_price,
            cleaning_repair_cost=cleaning_repair_cost,
            shipping_cost=shipping_cost,
            platform_fees=platform_fees,
            net_profit=net_profit,
            profit_margin=profit_margin,
            roi_percentage=roi_percentage
        )
    
    def _estimate_resale_price(
        self, 
        item: MarketData, 
        similar_items: List[MarketData],
        market_trend: str
    ) -> float:
        """Estimate resale price based on similar items and market trends"""
        
        if not similar_items:
            # Fallback: estimate based on category and condition
            return self._estimate_price_by_category_condition(item)
        
        # Filter similar items by condition and category
        relevant_items = [
            s for s in similar_items 
            if s.condition == item.condition and s.category == item.category
        ]
        
        if not relevant_items:
            relevant_items = similar_items
        
        # Calculate average price
        prices = [s.price for s in relevant_items if s.price > 0]
        if not prices:
            return self._estimate_price_by_category_condition(item)
        
        # Use median price for more stability
        base_price = statistics.median(prices)
        
        # Apply market trend multiplier
        trend_multiplier = self.trend_multipliers.get(market_trend, 1.0)
        estimated_price = base_price * trend_multiplier
        
        # Apply condition-based adjustments
        condition_multipliers = {
            ItemCondition.NEW: 1.0,
            ItemCondition.LIKE_NEW: 0.9,
            ItemCondition.GOOD: 0.75,
            ItemCondition.FAIR: 0.6,
            ItemCondition.POOR: 0.4
        }
        
        condition_multiplier = condition_multipliers.get(item.condition, 0.75)
        estimated_price *= condition_multiplier
        
        return round(estimated_price, 2)
    
    def _estimate_price_by_category_condition(self, item: MarketData) -> float:
        """Fallback price estimation based on category and condition"""
        
        # Base prices by category (rough estimates)
        base_prices = {
            ItemCategory.ELECTRONICS: 150.0,
            ItemCategory.CLOTHING: 25.0,
            ItemCategory.FURNITURE: 200.0,
            ItemCategory.BOOKS: 15.0,
            ItemCategory.TOYS: 30.0,
            ItemCategory.SPORTS: 80.0,
            ItemCategory.COLLECTIBLES: 50.0,
            ItemCategory.AUTOMOTIVE: 500.0,
            ItemCategory.HOME_GARDEN: 75.0,
            ItemCategory.OTHER: 40.0
        }
        
        base_price = base_prices.get(item.category, 40.0)
        
        # Apply condition multipliers
        condition_multipliers = {
            ItemCondition.NEW: 1.0,
            ItemCondition.LIKE_NEW: 0.9,
            ItemCondition.GOOD: 0.75,
            ItemCondition.FAIR: 0.6,
            ItemCondition.POOR: 0.4
        }
        
        condition_multiplier = condition_multipliers.get(item.condition, 0.75)
        return round(base_price * condition_multiplier, 2)
    
    def _estimate_cleaning_repair_cost(self, item: MarketData) -> float:
        """Estimate cleaning and repair costs based on condition and category"""
        
        base_cost = self.repair_costs.get(item.condition, 15.0)
        
        # Category-specific adjustments
        category_multipliers = {
            ItemCategory.ELECTRONICS: 1.5,  # Electronics need more careful handling
            ItemCategory.CLOTHING: 0.8,     # Clothing is easier to clean
            ItemCategory.FURNITURE: 2.0,    # Furniture often needs significant work
            ItemCategory.BOOKS: 0.5,        # Books are usually just cleaning
            ItemCategory.TOYS: 1.0,         # Standard cleaning
            ItemCategory.SPORTS: 1.2,       # Sports equipment may need maintenance
            ItemCategory.COLLECTIBLES: 1.3, # Collectibles need careful handling
            ItemCategory.AUTOMOTIVE: 3.0,   # Automotive parts often need significant work
            ItemCategory.HOME_GARDEN: 1.1,  # Slightly more than standard
            ItemCategory.OTHER: 1.0         # Standard
        }
        
        multiplier = category_multipliers.get(item.category, 1.0)
        return round(base_cost * multiplier, 2)
    
    def _estimate_shipping_cost(self, item: MarketData) -> float:
        """Estimate shipping costs based on category and estimated weight"""
        
        # Determine weight category based on item category and title
        weight_category = self._estimate_weight_category(item)
        
        category_costs = self.shipping_costs.get(item.category, self.shipping_costs[ItemCategory.OTHER])
        base_cost = category_costs.get(weight_category, category_costs["medium"])
        
        # Add insurance for high-value items
        if item.price > 100:
            base_cost += 5.0
        
        return round(base_cost, 2)
    
    def _estimate_weight_category(self, item: MarketData) -> str:
        """Estimate weight category based on item details"""
        
        title_lower = item.title.lower()
        
        # Heavy items
        heavy_keywords = ["furniture", "sofa", "chair", "table", "desk", "bed", "mattress", "refrigerator", "washer", "dryer"]
        if any(keyword in title_lower for keyword in heavy_keywords):
            return "heavy"
        
        # Light items
        light_keywords = ["book", "clothing", "shirt", "dress", "jewelry", "watch", "phone case", "small"]
        if any(keyword in title_lower for keyword in light_keywords):
            return "light"
        
        # Default to medium
        return "medium"
    
    def _calculate_platform_fees(self, resale_price: float, platform: str) -> float:
        """Calculate platform fees for selling"""
        
        fee_percentage = self.platform_fees.get(platform, 0.10)  # Default 10%
        return round(resale_price * fee_percentage, 2)
    
    def analyze_market_trend(self, items: List[MarketData], days_back: int = 30) -> str:
        """Analyze market trend based on recent price movements"""
        
        if len(items) < 10:
            return "stable"
        
        # Filter items from the last N days
        cutoff_date = datetime.now() - timedelta(days=days_back)
        recent_items = [item for item in items if item.listing_date >= cutoff_date]
        
        if len(recent_items) < 5:
            return "stable"
        
        # Calculate average price for recent vs older items
        recent_avg = statistics.mean([item.price for item in recent_items])
        older_items = [item for item in items if item.listing_date < cutoff_date]
        
        if not older_items:
            return "stable"
        
        older_avg = statistics.mean([item.price for item in older_items])
        
        # Determine trend
        price_change = (recent_avg - older_avg) / older_avg
        
        if price_change > 0.1:  # 10% increase
            return "trending_up"
        elif price_change < -0.1:  # 10% decrease
            return "trending_down"
        else:
            return "stable"
    
    def calculate_competition_level(self, similar_items: List[MarketData]) -> str:
        """Calculate competition level based on number of similar items"""
        
        if len(similar_items) < 5:
            return "low"
        elif len(similar_items) < 20:
            return "medium"
        else:
            return "high"
