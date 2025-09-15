import asyncio
import aiohttp
from typing import List, Dict, Any
from datetime import datetime
import logging

from app.data_collectors.base_collector import BaseDataCollector
from app.models import MarketData, Location, ItemCategory, ItemCondition
from app.config import settings

logger = logging.getLogger(__name__)

class EbayCollector(BaseDataCollector):
    """Data collector for eBay marketplace"""
    
    def __init__(self):
        super().__init__()
        self.base_url = "https://api.ebay.com/buy/browse/v1"
        self.api_key = settings.ebay_api_key
    
    async def collect_trending_items(
        self, 
        location: Location, 
        categories: List[ItemCategory] = None,
        max_items: int = 100
    ) -> List[MarketData]:
        """Collect trending items from eBay"""
        items = []
        
        # Get trending categories if none specified
        if not categories:
            categories = [ItemCategory.ELECTRONICS, ItemCategory.CLOTHING, ItemCategory.FURNITURE]
        
        for category in categories:
            try:
                category_items = await self._get_category_trending_items(category, location, max_items // len(categories))
                items.extend(category_items)
            except Exception as e:
                logger.error(f"Error collecting eBay items for category {category}: {str(e)}")
        
        return items[:max_items]
    
    async def _get_category_trending_items(
        self, 
        category: ItemCategory, 
        location: Location, 
        max_items: int
    ) -> List[MarketData]:
        """Get trending items for a specific category"""
        # Map our categories to eBay category IDs
        category_mapping = {
            ItemCategory.ELECTRONICS: "58058",  # Cell Phones & Accessories
            ItemCategory.CLOTHING: "11450",     # Clothing, Shoes & Accessories
            ItemCategory.FURNITURE: "11700",    # Home & Garden
            ItemCategory.BOOKS: "267",          # Books
            ItemCategory.TOYS: "220",           # Toys & Hobbies
            ItemCategory.SPORTS: "888",         # Sporting Goods
            ItemCategory.COLLECTIBLES: "1",     # Collectibles
            ItemCategory.AUTOMOTIVE: "6000",    # Parts & Accessories
            ItemCategory.HOME_GARDEN: "11700"   # Home & Garden
        }
        
        category_id = category_mapping.get(category, "1")
        
        # Search for items ending soon (trending)
        params = {
            "category_ids": category_id,
            "sort": "endTimeSoonest",
            "limit": max_items,
            "filter": "conditionIds:{1000|1500|2000|2500|3000|4000|5000}"  # All conditions
        }
        
        url = f"{self.base_url}/item_summary/search"
        data = await self._make_request(url, params)
        
        items = []
        if data and "itemSummaries" in data:
            for item_data in data["itemSummaries"]:
                try:
                    market_data = self._parse_ebay_item(item_data, location)
                    if market_data:
                        items.append(market_data)
                except Exception as e:
                    logger.error(f"Error parsing eBay item: {str(e)}")
        
        return items
    
    async def get_item_details(self, item_id: str) -> MarketData:
        """Get detailed information about a specific eBay item"""
        url = f"{self.base_url}/item/{item_id}"
        data = await self._make_request(url)
        
        if data:
            return self._parse_ebay_item(data, None)
        return None
    
    async def search_items(
        self, 
        query: str, 
        location: Location,
        price_range: tuple[float, float] = None,
        condition: ItemCondition = None
    ) -> List[MarketData]:
        """Search for items on eBay"""
        params = {
            "q": query,
            "limit": 50,
            "sort": "pricePlusShippingLowest"
        }
        
        if price_range:
            params["filter"] = f"price:[{price_range[0]}..{price_range[1]}]"
        
        if condition:
            condition_mapping = {
                ItemCondition.NEW: "1000",
                ItemCondition.LIKE_NEW: "1500",
                ItemCondition.GOOD: "3000",
                ItemCondition.FAIR: "4000",
                ItemCondition.POOR: "5000"
            }
            condition_id = condition_mapping.get(condition, "3000")
            if "filter" in params:
                params["filter"] += f",conditionIds:{condition_id}"
            else:
                params["filter"] = f"conditionIds:{condition_id}"
        
        url = f"{self.base_url}/item_summary/search"
        data = await self._make_request(url, params)
        
        items = []
        if data and "itemSummaries" in data:
            for item_data in data["itemSummaries"]:
                try:
                    market_data = self._parse_ebay_item(item_data, location)
                    if market_data:
                        items.append(market_data)
                except Exception as e:
                    logger.error(f"Error parsing eBay search result: {str(e)}")
        
        return items
    
    def _parse_ebay_item(self, item_data: Dict[str, Any], location: Location = None) -> MarketData:
        """Parse eBay item data to MarketData model"""
        try:
            # Extract basic information
            title = item_data.get("title", "")
            price_info = item_data.get("price", {})
            price = float(price_info.get("value", 0)) if price_info else 0
            
            # Parse condition
            condition_info = item_data.get("condition", "")
            condition = self._parse_condition(condition_info)
            
            # Parse category
            category_path = item_data.get("categories", [{}])[0].get("categoryName", "")
            category = self._parse_category(category_path)
            
            # Extract images
            images = []
            if "image" in item_data:
                images.append(item_data["image"].get("imageUrl", ""))
            
            # Extract listing date
            listing_date = datetime.now()
            if "listingMarketplace" in item_data:
                listing_date = datetime.fromisoformat(
                    item_data["listingMarketplace"].get("listingStartDate", "").replace("Z", "+00:00")
                )
            
            # Extract views and watchers
            views = item_data.get("viewCount", 0)
            watchers = item_data.get("watchCount", 0)
            
            return MarketData(
                source="ebay",
                listing_id=item_data.get("itemId", ""),
                title=title,
                price=price,
                condition=condition,
                location=location,
                category=category,
                description=item_data.get("shortDescription", ""),
                images=images,
                listing_date=listing_date,
                views=views,
                watchers=watchers
            )
        except Exception as e:
            logger.error(f"Error parsing eBay item data: {str(e)}")
            return None
