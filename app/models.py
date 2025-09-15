from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class ItemCategory(str, Enum):
    ELECTRONICS = "electronics"
    CLOTHING = "clothing"
    FURNITURE = "furniture"
    BOOKS = "books"
    TOYS = "toys"
    SPORTS = "sports"
    COLLECTIBLES = "collectibles"
    AUTOMOTIVE = "automotive"
    HOME_GARDEN = "home_garden"
    OTHER = "other"

class ItemCondition(str, Enum):
    NEW = "new"
    LIKE_NEW = "like_new"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"

class Location(BaseModel):
    latitude: float
    longitude: float
    city: str
    state: str
    country: str
    zip_code: Optional[str] = None

class MarketData(BaseModel):
    source: str  # ebay, amazon, facebook, etc.
    listing_id: str
    title: str
    price: float
    condition: ItemCondition
    location: Optional[Location] = None
    category: ItemCategory
    description: Optional[str] = None
    images: List[str] = []
    listing_date: datetime
    views: Optional[int] = None
    watchers: Optional[int] = None

class ProfitAnalysis(BaseModel):
    purchase_price: float
    estimated_resale_price: float
    cleaning_repair_cost: float
    shipping_cost: float
    platform_fees: float
    net_profit: float
    profit_margin: float
    roi_percentage: float

class FlippingRecommendation(BaseModel):
    item: MarketData
    profit_analysis: ProfitAnalysis
    confidence_score: float
    reasoning: str
    risk_factors: List[str]
    market_trend: str  # trending_up, trending_down, stable
    competition_level: str  # low, medium, high

class UserQuery(BaseModel):
    location: Location
    budget_range: tuple[float, float]
    preferred_categories: List[ItemCondition]
    max_risk_level: str  # low, medium, high
    time_horizon: str  # immediate, 1_week, 1_month, 3_months

class AgentResponse(BaseModel):
    recommendations: List[FlippingRecommendation]
    market_insights: Dict[str, Any]
    location_analysis: Dict[str, Any]
    timestamp: datetime
