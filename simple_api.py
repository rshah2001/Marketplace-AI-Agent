#!/usr/bin/env python3
"""
Simple API server for the Marketplace AI Agent
Runs without heavy dependencies like OpenAI, ChromaDB, etc.
"""

import sys
import os
from pathlib import Path
from datetime import datetime
import json

# Add the app directory to the path
sys.path.insert(0, str(Path(__file__).parent / "app"))

from app.models import Location, UserQuery, ItemCondition, ItemCategory, MarketData, ProfitAnalysis
from app.profit_calculator import ProfitCalculator

# Simple FastAPI-like server using basic HTTP
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse

class SimpleAPIHandler(BaseHTTPRequestHandler):
    """Simple HTTP request handler for the API"""
    
    def do_GET(self):
        """Handle GET requests"""
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            response = {
                "message": "Marketplace AI Agent API",
                "version": "1.0.0",
                "status": "running",
                "endpoints": {
                    "GET /": "API information",
                    "GET /health": "Health check",
                    "GET /categories": "Available categories",
                    "GET /conditions": "Available conditions",
                    "POST /recommendations": "Get flipping recommendations",
                    "POST /analyze-item": "Analyze a single item"
                }
            }
            
            self.wfile.write(json.dumps(response, indent=2).encode())
            
        elif self.path == '/health':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            response = {"status": "healthy", "timestamp": datetime.now().isoformat()}
            self.wfile.write(json.dumps(response).encode())
            
        elif self.path == '/categories':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            categories = [{"value": cat.value, "name": cat.value.replace("_", " ").title()} 
                         for cat in ItemCategory]
            response = {"categories": categories}
            self.wfile.write(json.dumps(response, indent=2).encode())
            
        elif self.path == '/conditions':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            conditions = [{"value": cond.value, "name": cond.value.replace("_", " ").title()} 
                         for cond in ItemCondition]
            response = {"conditions": conditions}
            self.wfile.write(json.dumps(response, indent=2).encode())
            
        else:
            self.send_response(404)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            response = {"error": "Endpoint not found"}
            self.wfile.write(json.dumps(response).encode())
    
    def do_POST(self):
        """Handle POST requests"""
        if self.path == '/recommendations':
            self.handle_recommendations()
        elif self.path == '/analyze-item':
            self.handle_analyze_item()
        else:
            self.send_response(404)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            response = {"error": "Endpoint not found"}
            self.wfile.write(json.dumps(response).encode())
    
    def handle_recommendations(self):
        """Handle recommendations request"""
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            # Parse request data
            location_data = data.get('location', {})
            location = Location(
                latitude=location_data.get('latitude', 37.7749),
                longitude=location_data.get('longitude', -122.4194),
                city=location_data.get('city', 'San Francisco'),
                state=location_data.get('state', 'CA'),
                country=location_data.get('country', 'USA')
            )
            
            budget_min = data.get('budget_min', 10)
            budget_max = data.get('budget_max', 500)
            
            preferred_conditions = []
            for cond_str in data.get('preferred_conditions', ['good', 'like_new']):
                try:
                    condition = ItemCondition(cond_str)
                    preferred_conditions.append(condition)
                except ValueError:
                    continue
            
            user_query = UserQuery(
                location=location,
                budget_range=(budget_min, budget_max),
                preferred_categories=preferred_conditions,
                max_risk_level=data.get('max_risk_level', 'medium'),
                time_horizon=data.get('time_horizon', '1_week')
            )
            
            # Generate recommendations using mock data
            recommendations = self.generate_recommendations(user_query)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            self.wfile.write(json.dumps(recommendations, indent=2, default=str).encode())
            
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            response = {"error": str(e)}
            self.wfile.write(json.dumps(response).encode())
    
    def handle_analyze_item(self):
        """Handle single item analysis request"""
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            # Parse item data
            location_data = data.get('location', {})
            location = Location(
                latitude=location_data.get('latitude', 37.7749),
                longitude=location_data.get('longitude', -122.4194),
                city=location_data.get('city', 'San Francisco'),
                state=location_data.get('state', 'CA'),
                country=location_data.get('country', 'USA')
            )
            
            item = MarketData(
                source="manual",
                listing_id="manual_001",
                title=data.get('title', 'Test Item'),
                price=float(data.get('price', 100)),
                condition=ItemCondition(data.get('condition', 'good')),
                location=location,
                category=ItemCategory(data.get('category', 'other')),
                description=data.get('description', ''),
                images=[],
                listing_date=datetime.now()
            )
            
            # Analyze item
            analysis = self.analyze_single_item(item)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            self.wfile.write(json.dumps(analysis, indent=2, default=str).encode())
            
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            response = {"error": str(e)}
            self.wfile.write(json.dumps(response).encode())
    
    def generate_recommendations(self, user_query):
        """Generate recommendations using mock data"""
        
        # Create mock market data
        mock_items = self.create_mock_market_data(user_query.location)
        
        calculator = ProfitCalculator()
        recommendations = []
        
        for item in mock_items:
            # Filter by budget
            if not (user_query.budget_range[0] <= item.price <= user_query.budget_range[1]):
                continue
            
            # Filter by preferred conditions
            if user_query.preferred_categories and item.condition not in user_query.preferred_categories:
                continue
            
            # Find similar items
            similar_items = [i for i in mock_items if i.category == item.category and i.listing_id != item.listing_id]
            
            # Calculate profit analysis
            profit_analysis = calculator.calculate_profit_analysis(item, similar_items)
            
            # Skip items with negative profit
            if profit_analysis.net_profit <= 0:
                continue
            
            # Calculate confidence score
            confidence_score = 0.7 if len(similar_items) > 2 else 0.5
            
            # Generate reasoning
            reasoning = self.generate_reasoning(item, profit_analysis, similar_items)
            
            # Identify risk factors
            risk_factors = self.identify_risk_factors(item, profit_analysis, similar_items)
            
            recommendation = {
                'item': {
                    'source': item.source,
                    'listing_id': item.listing_id,
                    'title': item.title,
                    'price': item.price,
                    'condition': item.condition.value,
                    'category': item.category.value,
                    'description': item.description,
                    'location': {
                        'city': item.location.city,
                        'state': item.location.state
                    } if item.location else None
                },
                'profit_analysis': {
                    'purchase_price': profit_analysis.purchase_price,
                    'estimated_resale_price': profit_analysis.estimated_resale_price,
                    'cleaning_repair_cost': profit_analysis.cleaning_repair_cost,
                    'shipping_cost': profit_analysis.shipping_cost,
                    'platform_fees': profit_analysis.platform_fees,
                    'net_profit': profit_analysis.net_profit,
                    'profit_margin': profit_analysis.profit_margin,
                    'roi_percentage': profit_analysis.roi_percentage
                },
                'confidence_score': confidence_score,
                'reasoning': reasoning,
                'risk_factors': risk_factors,
                'market_trend': 'stable',
                'competition_level': 'medium' if len(similar_items) > 5 else 'low'
            }
            
            recommendations.append(recommendation)
        
        # Sort by ROI
        recommendations.sort(key=lambda x: x['profit_analysis']['roi_percentage'], reverse=True)
        
        return {
            'recommendations': recommendations,
            'market_insights': {
                'total_items_analyzed': len(mock_items),
                'recommendations_found': len(recommendations)
            },
            'location_analysis': {
                'local_items_count': len(mock_items),
                'location': {
                    'city': user_query.location.city,
                    'state': user_query.location.state
                }
            },
            'timestamp': datetime.now().isoformat()
        }
    
    def analyze_single_item(self, item):
        """Analyze a single item"""
        
        calculator = ProfitCalculator()
        profit_analysis = calculator.calculate_profit_analysis(item, [])
        
        confidence_score = 0.6
        risk_factors = []
        
        if profit_analysis.profit_margin < 20:
            risk_factors.append("Low profit margin")
        if profit_analysis.shipping_cost > profit_analysis.net_profit * 0.3:
            risk_factors.append("High shipping costs relative to profit")
        
        return {
            'item': {
                'source': item.source,
                'listing_id': item.listing_id,
                'title': item.title,
                'price': item.price,
                'condition': item.condition.value,
                'category': item.category.value,
                'description': item.description
            },
            'profit_analysis': {
                'purchase_price': profit_analysis.purchase_price,
                'estimated_resale_price': profit_analysis.estimated_resale_price,
                'cleaning_repair_cost': profit_analysis.cleaning_repair_cost,
                'shipping_cost': profit_analysis.shipping_cost,
                'platform_fees': profit_analysis.platform_fees,
                'net_profit': profit_analysis.net_profit,
                'profit_margin': profit_analysis.profit_margin,
                'roi_percentage': profit_analysis.roi_percentage
            },
            'confidence_score': confidence_score,
            'reasoning': f"Based on analysis, this item shows {'good' if profit_analysis.net_profit > 0 else 'limited'} profit potential with {profit_analysis.roi_percentage:.1f}% ROI.",
            'risk_factors': risk_factors,
            'market_trend': 'stable',
            'competition_level': 'medium'
        }
    
    def create_mock_market_data(self, location):
        """Create mock market data"""
        
        mock_items = [
            MarketData(
                source="ebay",
                listing_id="ebay_001",
                title="iPhone 12 Pro 128GB - Good Condition",
                price=450.0,
                condition=ItemCondition.GOOD,
                location=location,
                category=ItemCategory.ELECTRONICS,
                description="iPhone 12 Pro in good working condition",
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
                description="Barely worn Jordan 1s",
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
                description="MacBook Pro with M1 chip",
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
                description="Vintage leather jacket",
                images=[],
                listing_date=datetime.now()
            )
        ]
        
        return mock_items
    
    def generate_reasoning(self, item, profit_analysis, similar_items):
        """Generate reasoning for the recommendation"""
        
        roi = profit_analysis.roi_percentage
        profit = profit_analysis.net_profit
        
        if roi > 50:
            return f"Excellent opportunity! High ROI of {roi:.1f}% with ${profit:.2f} potential profit."
        elif roi > 25:
            return f"Good opportunity with {roi:.1f}% ROI and ${profit:.2f} potential profit."
        else:
            return f"Moderate opportunity with {roi:.1f}% ROI. Consider market competition."
    
    def identify_risk_factors(self, item, profit_analysis, similar_items):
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
        
        return risks

def run_server(port=8000):
    """Run the simple API server"""
    
    print(f"🚀 Starting Marketplace AI Agent API server on port {port}")
    print(f"📡 API will be available at: http://localhost:{port}")
    print("🛑 Press Ctrl+C to stop the server")
    print("=" * 60)
    
    server = HTTPServer(('localhost', port), SimpleAPIHandler)
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
        server.shutdown()

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Simple Marketplace AI Agent API")
    parser.add_argument("--port", type=int, default=8000, help="Port to run the server on")
    
    args = parser.parse_args()
    
    run_server(args.port)
