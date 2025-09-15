import logging
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from langchain_openai import OpenAIEmbeddings, OpenAI
from langchain.chains import RetrievalQA
from langchain_community.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
import json
import os

from app.models import MarketData, FlippingRecommendation, UserQuery, Location
from app.profit_calculator import ProfitCalculator
from app.config import settings

logger = logging.getLogger(__name__)

class RAGSystem:
    """RAG-based system for generating flipping recommendations"""
    
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(openai_api_key=settings.openai_api_key)
        self.llm = OpenAI(openai_api_key=settings.openai_api_key, temperature=0.3)
        self.profit_calculator = ProfitCalculator()
        
        # Initialize ChromaDB
        self.chroma_client = chromadb.PersistentClient(
            path=settings.vector_db_path,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Text splitter for chunking documents
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap
        )
        
        # Initialize vector store
        self.vector_store = None
        self._initialize_vector_store()
    
    def _initialize_vector_store(self):
        """Initialize the ChromaDB vector store"""
        try:
            # Try to load existing collection
            self.vector_store = Chroma(
                client=self.chroma_client,
                collection_name="marketplace_data",
                embedding_function=self.embeddings
            )
            logger.info("Loaded existing vector store")
        except Exception as e:
            logger.info(f"Creating new vector store: {str(e)}")
            # Create new collection
            self.vector_store = Chroma(
                client=self.chroma_client,
                collection_name="marketplace_data",
                embedding_function=self.embeddings
            )
    
    def add_market_data(self, market_items: List[MarketData]):
        """Add market data to the vector store"""
        documents = []
        metadatas = []
        
        for item in market_items:
            # Create document text
            doc_text = self._create_document_text(item)
            documents.append(doc_text)
            
            # Create metadata
            metadata = {
                "source": item.source,
                "listing_id": item.listing_id,
                "title": item.title,
                "price": item.price,
                "condition": item.condition.value,
                "category": item.category.value,
                "location_city": item.location.city if item.location else "",
                "location_state": item.location.state if item.location else "",
                "listing_date": item.listing_date.isoformat(),
                "views": item.views or 0,
                "watchers": item.watchers or 0
            }
            metadatas.append(metadata)
        
        # Split documents into chunks
        split_docs = self.text_splitter.create_documents(documents)
        
        # Add to vector store
        self.vector_store.add_documents(split_docs, metadatas=metadatas)
        logger.info(f"Added {len(market_items)} items to vector store")
    
    def _create_document_text(self, item: MarketData) -> str:
        """Create text representation of market data for embedding"""
        text_parts = [
            f"Title: {item.title}",
            f"Category: {item.category.value}",
            f"Condition: {item.condition.value}",
            f"Price: ${item.price}",
            f"Source: {item.source}"
        ]
        
        if item.description:
            text_parts.append(f"Description: {item.description}")
        
        if item.location:
            text_parts.append(f"Location: {item.location.city}, {item.location.state}")
        
        if item.views:
            text_parts.append(f"Views: {item.views}")
        
        if item.watchers:
            text_parts.append(f"Watchers: {item.watchers}")
        
        return " | ".join(text_parts)
    
    def generate_recommendations(
        self, 
        user_query: UserQuery, 
        market_items: List[MarketData],
        max_recommendations: int = 10
    ) -> List[FlippingRecommendation]:
        """Generate flipping recommendations using RAG"""
        
        # Filter items by user criteria
        filtered_items = self._filter_items_by_criteria(market_items, user_query)
        
        if not filtered_items:
            logger.warning("No items match user criteria")
            return []
        
        recommendations = []
        
        for item in filtered_items[:max_recommendations * 2]:  # Get more items for analysis
            try:
                # Find similar items for profit calculation
                similar_items = self._find_similar_items(item, market_items)
                
                # Calculate profit analysis
                market_trend = self.profit_calculator.analyze_market_trend(similar_items)
                profit_analysis = self.profit_calculator.calculate_profit_analysis(
                    item, similar_items, market_trend
                )
                
                # Skip items with negative profit
                if profit_analysis.net_profit <= 0:
                    continue
                
                # Generate reasoning using LLM
                reasoning = self._generate_reasoning(item, profit_analysis, similar_items, user_query)
                
                # Calculate confidence score
                confidence_score = self._calculate_confidence_score(item, profit_analysis, similar_items)
                
                # Identify risk factors
                risk_factors = self._identify_risk_factors(item, profit_analysis, similar_items)
                
                # Calculate competition level
                competition_level = self.profit_calculator.calculate_competition_level(similar_items)
                
                recommendation = FlippingRecommendation(
                    item=item,
                    profit_analysis=profit_analysis,
                    confidence_score=confidence_score,
                    reasoning=reasoning,
                    risk_factors=risk_factors,
                    market_trend=market_trend,
                    competition_level=competition_level
                )
                
                recommendations.append(recommendation)
                
            except Exception as e:
                logger.error(f"Error generating recommendation for item {item.listing_id}: {str(e)}")
                continue
        
        # Sort by confidence score and profit potential
        recommendations.sort(
            key=lambda x: (x.confidence_score * 0.7 + (x.profit_analysis.roi_percentage / 100) * 0.3),
            reverse=True
        )
        
        return recommendations[:max_recommendations]
    
    def _filter_items_by_criteria(self, items: List[MarketData], user_query: UserQuery) -> List[MarketData]:
        """Filter items based on user criteria"""
        filtered = []
        
        for item in items:
            # Check budget range
            if not (user_query.budget_range[0] <= item.price <= user_query.budget_range[1]):
                continue
            
            # Check preferred categories (assuming this means conditions)
            if user_query.preferred_categories and item.condition not in user_query.preferred_categories:
                continue
            
            # Check location proximity (simplified - in real implementation, use geolocation)
            if item.location and user_query.location:
                # Simple distance check (in real implementation, use proper distance calculation)
                if (abs(item.location.latitude - user_query.location.latitude) > 0.5 or
                    abs(item.location.longitude - user_query.location.longitude) > 0.5):
                    continue
            
            filtered.append(item)
        
        return filtered
    
    def _find_similar_items(self, target_item: MarketData, all_items: List[MarketData]) -> List[MarketData]:
        """Find similar items for profit calculation"""
        similar_items = []
        
        for item in all_items:
            # Skip the target item itself
            if item.listing_id == target_item.listing_id:
                continue
            
            # Check category match
            if item.category != target_item.category:
                continue
            
            # Check price similarity (within 50% range)
            price_ratio = item.price / target_item.price if target_item.price > 0 else 0
            if 0.5 <= price_ratio <= 1.5:
                similar_items.append(item)
        
        return similar_items[:20]  # Limit to 20 similar items
    
    def _generate_reasoning(
        self, 
        item: MarketData, 
        profit_analysis: 'ProfitAnalysis', 
        similar_items: List[MarketData],
        user_query: UserQuery
    ) -> str:
        """Generate reasoning for the recommendation using LLM"""
        
        # Create context for the LLM
        context = f"""
        Item: {item.title}
        Category: {item.category.value}
        Condition: {item.condition.value}
        Purchase Price: ${item.price}
        Estimated Resale Price: ${profit_analysis.estimated_resale_price}
        Net Profit: ${profit_analysis.net_profit}
        ROI: {profit_analysis.roi_percentage:.1f}%
        Similar Items Found: {len(similar_items)}
        User Location: {user_query.location.city}, {user_query.location.state}
        User Budget: ${user_query.budget_range[0]} - ${user_query.budget_range[1]}
        """
        
        prompt = f"""
        Based on the following item and market data, provide a brief reasoning for why this item is a good flipping opportunity:
        
        {context}
        
        Consider:
        - Profit potential and ROI
        - Market demand and competition
        - Location advantages
        - Item condition and category trends
        
        Provide a concise 2-3 sentence explanation focusing on the key factors that make this a good opportunity.
        """
        
        try:
            response = self.llm(prompt)
            return response.strip()
        except Exception as e:
            logger.error(f"Error generating reasoning: {str(e)}")
            return f"Good flipping opportunity with {profit_analysis.roi_percentage:.1f}% ROI and ${profit_analysis.net_profit:.2f} potential profit."
    
    def _calculate_confidence_score(
        self, 
        item: MarketData, 
        profit_analysis: 'ProfitAnalysis', 
        similar_items: List[MarketData]
    ) -> float:
        """Calculate confidence score for the recommendation"""
        
        score = 0.0
        
        # Base score from profit margin
        if profit_analysis.profit_margin > 50:
            score += 0.4
        elif profit_analysis.profit_margin > 30:
            score += 0.3
        elif profit_analysis.profit_margin > 20:
            score += 0.2
        else:
            score += 0.1
        
        # Score from ROI
        if profit_analysis.roi_percentage > 100:
            score += 0.3
        elif profit_analysis.roi_percentage > 50:
            score += 0.2
        elif profit_analysis.roi_percentage > 25:
            score += 0.1
        
        # Score from market data availability
        if len(similar_items) >= 10:
            score += 0.2
        elif len(similar_items) >= 5:
            score += 0.1
        
        # Score from item condition
        if item.condition.value in ["new", "like_new"]:
            score += 0.1
        
        return min(score, 1.0)  # Cap at 1.0
    
    def _identify_risk_factors(
        self, 
        item: MarketData, 
        profit_analysis: 'ProfitAnalysis', 
        similar_items: List[MarketData]
    ) -> List[str]:
        """Identify potential risk factors"""
        
        risks = []
        
        # Low profit margin
        if profit_analysis.profit_margin < 20:
            risks.append("Low profit margin")
        
        # High competition
        if len(similar_items) > 15:
            risks.append("High competition")
        
        # Poor condition
        if item.condition.value in ["fair", "poor"]:
            risks.append("Item condition may require significant repair")
        
        # High shipping costs
        if profit_analysis.shipping_cost > profit_analysis.net_profit * 0.3:
            risks.append("High shipping costs relative to profit")
        
        # Low market data
        if len(similar_items) < 3:
            risks.append("Limited market data for price estimation")
        
        # High platform fees
        if profit_analysis.platform_fees > profit_analysis.net_profit * 0.4:
            risks.append("High platform fees")
        
        return risks
    
    def search_similar_items(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search for similar items using vector similarity"""
        
        try:
            # Perform similarity search
            docs = self.vector_store.similarity_search(query, k=limit)
            
            results = []
            for doc in docs:
                # Extract metadata from document
                metadata = doc.metadata
                results.append({
                    "content": doc.page_content,
                    "metadata": metadata
                })
            
            return results
        except Exception as e:
            logger.error(f"Error in similarity search: {str(e)}")
            return []
