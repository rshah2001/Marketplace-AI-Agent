from abc import ABC, abstractmethod
from typing import List, Dict, Any
import asyncio
import aiohttp
from datetime import datetime
import logging

from app.models import MarketData, Location, ItemCategory, ItemCondition
from app.config import settings

logger = logging.getLogger(__name__)

class BaseDataCollector(ABC):
    """Base class for all data collectors"""
    
    def __init__(self):
        self.session = None
        self.headers = {
            'User-Agent': settings.user_agent,
            'Accept': 'application/json',
            'Accept-Language': 'en-US,en;q=0.9'
        }
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(headers=self.headers)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    @abstractmethod
    async def collect_trending_items(
        self, 
        location: Location, 
        categories: List[ItemCategory] = None,
        max_items: int = 100
    ) -> List[MarketData]:
        """Collect trending items from the platform"""
        pass
    
    @abstractmethod
    async def get_item_details(self, item_id: str) -> MarketData:
        """Get detailed information about a specific item"""
        pass
    
    @abstractmethod
    async def search_items(
        self, 
        query: str, 
        location: Location,
        price_range: tuple[float, float] = None,
        condition: ItemCondition = None
    ) -> List[MarketData]:
        """Search for items matching specific criteria"""
        pass
    
    def _parse_condition(self, condition_str: str) -> ItemCondition:
        """Parse condition string to ItemCondition enum"""
        condition_mapping = {
            'new': ItemCondition.NEW,
            'like new': ItemCondition.LIKE_NEW,
            'like-new': ItemCondition.LIKE_NEW,
            'good': ItemCondition.GOOD,
            'fair': ItemCondition.FAIR,
            'poor': ItemCondition.POOR,
            'used': ItemCondition.GOOD,
            'excellent': ItemCondition.LIKE_NEW,
            'very good': ItemCondition.GOOD,
            'acceptable': ItemCondition.FAIR
        }
        return condition_mapping.get(condition_str.lower(), ItemCondition.GOOD)
    
    def _parse_category(self, category_str: str) -> ItemCategory:
        """Parse category string to ItemCategory enum"""
        category_mapping = {
            'electronics': ItemCategory.ELECTRONICS,
            'clothing': ItemCategory.CLOTHING,
            'furniture': ItemCategory.FURNITURE,
            'books': ItemCategory.BOOKS,
            'toys': ItemCategory.TOYS,
            'sports': ItemCategory.SPORTS,
            'collectibles': ItemCategory.COLLECTIBLES,
            'automotive': ItemCategory.AUTOMOTIVE,
            'home & garden': ItemCategory.HOME_GARDEN,
            'home and garden': ItemCategory.HOME_GARDEN
        }
        return category_mapping.get(category_str.lower(), ItemCategory.OTHER)
    
    async def _make_request(self, url: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Make HTTP request with error handling"""
        try:
            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    logger.error(f"HTTP {response.status} error for {url}")
                    return {}
        except Exception as e:
            logger.error(f"Request failed for {url}: {str(e)}")
            return {}
