# 🛒 Marketplace AI Agent

An intelligent AI-powered agent that helps users find profitable flipping opportunities by analyzing market data from multiple platforms including eBay, Facebook Marketplace, and more.

## 🚀 Features

- **AI-Powered Recommendations**: Uses RAG (Retrieval-Augmented Generation) to provide intelligent flipping suggestions
- **Multi-Platform Data Collection**: Aggregates data from eBay, Facebook Marketplace, and other marketplaces
- **Profit Analysis**: Calculates potential profits including cleaning/repair costs, shipping, and platform fees
- **Location-Based Filtering**: Finds opportunities based on your geographic location
- **Market Trend Analysis**: Identifies trending items and market patterns
- **Risk Assessment**: Evaluates potential risks and competition levels
- **Real-Time Insights**: Provides up-to-date market data and recommendations

## 🏗️ Architecture

The system consists of several key components:

- **Data Collectors**: Scrape and collect data from various marketplaces
- **RAG System**: Uses ChromaDB and OpenAI embeddings for intelligent recommendations
- **Profit Calculator**: Analyzes costs and potential profits
- **AI Agent**: Orchestrates the entire recommendation process
- **API Layer**: FastAPI-based REST API
- **Web Interface**: Streamlit-based user interface

## 📋 Prerequisites

- Python 3.8+
- OpenAI API key
- eBay API key (optional)
- Facebook Marketplace API key (optional)
- Google Maps API key (optional)

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Marketplace-AI-Agent
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your API keys
   ```

5. **Initialize the database**
   ```bash
   mkdir -p data/vector_db
   ```

## 🔧 Configuration

Edit the `.env` file with your API keys:

```env
# Required
OPENAI_API_KEY=your_openai_api_key_here

# Optional (for enhanced functionality)
EBAY_API_KEY=your_ebay_api_key
FACEBOOK_MARKETPLACE_API_KEY=your_facebook_api_key
GOOGLE_MAPS_API_KEY=your_google_maps_api_key

# Database
DATABASE_URL=sqlite:///./marketplace_ai.db
REDIS_URL=redis://localhost:6379
```

## 🚀 Usage

### API Server

Start the FastAPI server:

```bash
python -m app.main
```

The API will be available at `http://localhost:8000`

### Web Interface

Start the Streamlit interface:

```bash
streamlit run streamlit_app.py
```

The web interface will be available at `http://localhost:8501`

### API Endpoints

- `POST /recommendations` - Get flipping recommendations
- `POST /search` - Search for specific items
- `GET /categories` - Get available categories
- `GET /conditions` - Get available conditions
- `GET /trends/{category}` - Get market trends
- `POST /analyze-item` - Analyze a single item

## 📊 Example Usage

### Get Recommendations

```python
import requests

response = requests.post("http://localhost:8000/recommendations", json={
    "location": {
        "latitude": 37.7749,
        "longitude": -122.4194,
        "city": "San Francisco",
        "state": "CA",
        "country": "USA"
    },
    "budget_min": 10,
    "budget_max": 500,
    "preferred_conditions": ["good", "like_new"],
    "max_risk_level": "medium",
    "time_horizon": "1_week",
    "max_recommendations": 10
})

recommendations = response.json()
```

### Search Items

```python
response = requests.post("http://localhost:8000/search", json={
    "query": "iPhone 12",
    "location": {
        "latitude": 37.7749,
        "longitude": -122.4194,
        "city": "San Francisco",
        "state": "CA",
        "country": "USA"
    },
    "max_results": 20
})

results = response.json()
```

## 🧠 How It Works

1. **Data Collection**: The system collects market data from various platforms
2. **Vector Storage**: Item data is embedded and stored in ChromaDB for similarity search
3. **User Query Processing**: User preferences are processed and filtered
4. **RAG-Based Recommendations**: The system uses RAG to find relevant items and generate recommendations
5. **Profit Analysis**: Each recommendation includes detailed profit calculations
6. **Risk Assessment**: The system evaluates potential risks and competition

## 📈 Profit Calculation

The system calculates profits by considering:

- **Purchase Price**: The cost to buy the item
- **Estimated Resale Price**: Based on similar items and market trends
- **Cleaning/Repair Costs**: Estimated based on item condition and category
- **Shipping Costs**: Calculated based on item weight and category
- **Platform Fees**: eBay, Facebook, etc. selling fees
- **Net Profit**: Final profit after all costs

## 🔍 Market Analysis

The system provides insights on:

- **Category Trends**: Which categories are trending up/down
- **Price Analysis**: Average prices and price ranges
- **Competition Levels**: How many similar items are available
- **Location Analysis**: Local market conditions
- **Seasonal Factors**: Time-based market patterns

## 🛡️ Risk Factors

The system identifies various risk factors:

- Low profit margins
- High competition
- Poor item condition
- High shipping costs
- Limited market data
- High platform fees

## 🚧 Limitations

- API rate limits from marketplace platforms
- Limited historical data for new items
- Geographic restrictions for some platforms
- Market volatility not fully captured
- Manual condition assessment required

## 🔮 Future Enhancements

- [ ] Machine learning models for price prediction
- [ ] Integration with more marketplaces
- [ ] Real-time price tracking
- [ ] Automated condition assessment
- [ ] Mobile app development
- [ ] Social features and community insights
- [ ] Advanced analytics dashboard

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## ⚠️ Disclaimer

This tool is for educational and informational purposes only. Always do your own research before making any investment decisions. Market conditions can change rapidly, and past performance does not guarantee future results.

## 🆘 Support

If you encounter any issues or have questions:

1. Check the documentation
2. Search existing issues
3. Create a new issue with detailed information
4. Contact the maintainers

## 🙏 Acknowledgments

- OpenAI for the GPT models
- ChromaDB for vector storage
- FastAPI for the web framework
- Streamlit for the user interface
- All the marketplace APIs that make this possible
