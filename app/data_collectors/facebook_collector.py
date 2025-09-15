import asyncio
import aiohttp
from typing import List, Dict, Any
from datetime import datetime
import logging
import json

from app.data_collectors.base_collector import BaseDataCollector
from app.models import MarketData, Location, ItemCategory, ItemCondition
from app.config import settings

logger = logging.getLogger(__name__)

class FacebookCollector(BaseDataCollector):
    """Data collector for Facebook Marketplace"""
    
    def __init__(self):
        super().__init__()
        self.base_url = "https://graph.facebook.com/v18.0"
        self.api_key = settings.facebook_marketplace_api_key
    
    async def collect_trending_items(
        self, 
        location: Location, 
        categories: List[ItemCategory] = None,
        max_items: int = 100
    ) -> List[MarketData]:
        """Collect trending items from Facebook Marketplace"""
        items = []
        
        # Facebook Marketplace doesn't have a direct API for trending items
        # We'll search for recently posted items in popular categories
        if not categories:
            categories = [ItemCategory.ELECTRONICS, ItemCategory.CLOTHING, ItemCategory.FURNITURE]
        
        for category in categories:
            try:
                category_items = await self._search_category_items(category, location, max_items // len(categories))
                items.extend(category_items)
            except Exception as e:
                logger.error(f"Error collecting Facebook items for category {category}: {str(e)}")
        
        return items[:max_items]
    
    async def _search_category_items(
        self, 
        category: ItemCategory, 
        location: Location, 
        max_items: int
    ) -> List[MarketData]:
        """Search for items in a specific category on Facebook Marketplace"""
        # Map our categories to Facebook Marketplace categories
        category_mapping = {
            ItemCategory.ELECTRONICS: "electronics",
            ItemCategory.CLOTHING: "clothing",
            ItemCategory.FURNITURE: "furniture",
            ItemCategory.BOOKS: "books",
            ItemCategory.TOYS: "toys",
            ItemCategory.SPORTS: "sports",
            ItemCategory.COLLECTIBLES: "collectibles",
            ItemCategory.AUTOMOTIVE: "vehicles",
            ItemCategory.HOME_GARDEN: "home_garden"
        }
        
        category_name = category_mapping.get(category, "other")
        
        # Search parameters
        params = {
            "access_token": self.api_key,
            "q": category_name,
            "type": "marketplace",
            "limit": max_items,
            "fields": "id,name,price,description,location,created_time,images,condition"
        }
        
        # Add location if provided
        if location:
            params["center"] = f"{location.latitude},{location.longitude}"
            params["distance"] = "25"  # 25 miles radius
        
        url = f"{self.base_url}/search"
        data = await self._make_request(url, params)
        
        items = []
        if data and "data" in data:
            for item_data in data["data"]:
                try:
                    market_data = self._parse_facebook_item(item_data, location)
                    if market_data:
                        items.append(market_data)
                except Exception as e:
                    logger.error(f"Error parsing Facebook item: {str(e)}")
        
        return items
    
    async def get_item_details(self, item_id: str) -> MarketData:
        """Get detailed information about a specific Facebook Marketplace item"""
        params = {
            "access_token": self.api_key,
            "fields": "id,name,price,description,location,created_time,images,condition"
        }
        
        url = f"{self.base_url}/{item_id}"
        data = await self._make_request(url, params)
        
        if data:
            return self._parse_facebook_item(data, None)
        return None
    
    async def search_items(
        self, 
        query: str, 
        location: Location,
        price_range: tuple[float, float] = None,
        condition: ItemCondition = None
    ) -> List[MarketData]:
        """Search for items on Facebook Marketplace"""
        params = {
            "access_token": self.api_key,
            "q": query,
            "type": "marketplace",
            "limit": 50,
            "fields": "id,name,price,description,location,created_time,images,condition"
        }
        
        if location:
            params["center"] = f"{location.latitude},{location.longitude}"
            params["distance"] = "25"
        
        if price_range:
            params["price_min"] = str(price_range[0])
            params["price_max"] = str(price_range[1])
        
        url = f"{self.base_url}/search"
        data = await self._make_request(url, params)
        
        items = []
        if data and "data" in data:
            for item_data in data["data"]:
                try:
                    market_data = self._parse_facebook_item(item_data, location)
                    if market_data:
                        items.append(market_data)
                except Exception as e:
                    logger.error(f"Error parsing Facebook search result: {str(e)}")
        
        return items
    
    def _parse_facebook_item(self, item_data: Dict[str, Any], location: Location = None) -> MarketData:
        """Parse Facebook Marketplace item data to MarketData model"""
        try:
            # Extract basic information
            title = item_data.get("name", "")
            price_str = item_data.get("price", "0")
            
            # Parse price (remove currency symbols)
            price = 0
            if price_str and price_str != "0":
                try:
                    price = float(price_str.replace("$", "").replace(",", ""))
                except ValueError:
                    price = 0
            
            # Parse condition
            condition_info = item_data.get("condition", "")
            condition = self._parse_condition(condition_info)
            
            # Parse category from title/description
            description = item_data.get("description", "")
            category = self._parse_category_from_text(title + " " + description)
            
            # Extract images
            images = []
            if "images" in item_data and item_data["images"]:
                for img in item_data["images"]:
                    if "source" in img:
                        images.append(img["source"])
            
            # Extract listing date
            listing_date = datetime.now()
            if "created_time" in item_data:
                listing_date = datetime.fromisoformat(
                    item_data["created_time"].replace("Z", "+00:00")
                )
            
            # Extract location
            item_location = location
            if "location" in item_data and item_data["location"]:
                loc_data = item_data["location"]
                item_location = Location(
                    latitude=loc_data.get("latitude", 0),
                    longitude=loc_data.get("longitude", 0),
                    city=loc_data.get("city", ""),
                    state=loc_data.get("state", ""),
                    country=loc_data.get("country", "")
                )
            
            return MarketData(
                source="facebook",
                listing_id=item_data.get("id", ""),
                title=title,
                price=price,
                condition=condition,
                location=item_location,
                category=category,
                description=description,
                images=images,
                listing_date=listing_date
            )
        except Exception as e:
            logger.error(f"Error parsing Facebook item data: {str(e)}")
            return None
    
    def _parse_category_from_text(self, text: str) -> ItemCategory:
        """Parse category from item title and description"""
        text_lower = text.lower()
        
        if any(word in text_lower for word in ["phone", "laptop", "computer", "tablet", "electronics", "gaming"]):
            return ItemCategory.ELECTRONICS
        elif any(word in text_lower for word in ["shirt", "dress", "shoes", "clothing", "fashion", "jacket"]):
            return ItemCategory.CLOTHING
        elif any(word in text_lower for word in ["chair", "table", "sofa", "furniture", "bed", "desk"]):
            return ItemCategory.FURNITURE
        elif any(word in text_lower for word in ["book", "novel", "textbook", "magazine"]):
            return ItemCategory.BOOKS
        elif any(word in text_lower for word in ["toy", "game", "puzzle", "doll", "action figure"]):
            return ItemCategory.TOYS
        elif any(word in text_lower for word in ["bike", "gym", "sports", "fitness", "equipment"]):
            return ItemCategory.SPORTS
        elif any(word in text_lower for word in ["collectible", "vintage", "antique", "rare"]):
            return ItemCategory.COLLECTIBLES
        elif any(word in text_lower for word in ["car", "truck", "motorcycle", "auto", "vehicle"]):
            return ItemCategory.AUTOMOTIVE
        elif any(word in text_lower for word in ["garden", "plant", "tool", "home", "kitchen"]):
            return ItemCategory.HOME_GARDEN
        else:
            return ItemCategory.OTHER
