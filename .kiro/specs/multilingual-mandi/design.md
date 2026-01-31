# Design Document: Multilingual Mandi

## Overview

The Multilingual Mandi is a web-based AI platform that bridges language barriers in Indian local markets through real-time price discovery and AI-assisted negotiations. The system leverages modern web technologies, multilingual AI services, and market data integration to create an accessible platform for vendors and buyers across Tamil, Hindi, and English languages.

The platform follows a microservices architecture with a responsive web frontend, AI-powered backend services, and integration with Indian agricultural market data sources. Key design principles include multilingual accessibility, real-time performance, and cultural sensitivity in AI interactions.

## Architecture

### System Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        WEB[Web Application]
        UI[Responsive UI Components]
        LANG[Language Selector]
        VOICE[Voice Interface]
    end
    
    subgraph "API Gateway"
        GATEWAY[API Gateway/Load Balancer]
    end
    
    subgraph "Core Services"
        PRICE[Price Discovery Service]
        NEG[Negotiation Assistant Service]
        TRANS[Translation Service]
        VOICE_SVC[Voice Processing Service]
    end
    
    subgraph "AI Services"
        LLM[Large Language Model]
        STT[Speech-to-Text]
        TTS[Text-to-Speech]
        ML[ML Price Prediction]
    end
    
    subgraph "Data Layer"
        MARKET[Market Data API]
        CACHE[Redis Cache]
        DB[(Product Database)]
        LOGS[(Analytics DB)]
    end
    
    WEB --> GATEWAY
    GATEWAY --> PRICE
    GATEWAY --> NEG
    GATEWAY --> TRANS
    GATEWAY --> VOICE_SVC
    
    PRICE --> ML
    PRICE --> MARKET
    PRICE --> CACHE
    
    NEG --> LLM
    NEG --> TRANS
    
    TRANS --> LLM
    VOICE_SVC --> STT
    VOICE_SVC --> TTS
    
    PRICE --> DB
    NEG --> LOGS
```

### Technology Stack

**Frontend:**
- HTML5, CSS3, JavaScript (ES6+)
- Responsive design with CSS Grid/Flexbox
- Web Speech API for voice interaction
- Progressive Web App (PWA) capabilities

**Backend Services:**
- Node.js with Express.js framework
- RESTful API design
- JWT authentication for session management
- Rate limiting and request validation

**AI Integration:**
- Integration with Bhashini API for Indian language processing
- OpenAI GPT or similar LLM for negotiation assistance
- Google Speech-to-Text/Text-to-Speech APIs
- Custom ML models for price prediction

**Data Storage:**
- Redis for caching market data and session storage
- MongoDB for product catalog and user preferences
- PostgreSQL for analytics and transaction logs

## Components and Interfaces

### Frontend Components

#### Language Selector Component
```javascript
class LanguageSelector {
  constructor() {
    this.supportedLanguages = ['en', 'hi', 'ta'];
    this.currentLanguage = 'en';
  }
  
  switchLanguage(languageCode) {
    // Update UI language
    // Store preference in localStorage
    // Trigger translation of current content
  }
}
```

#### Voice Interface Component
```javascript
class VoiceInterface {
  constructor(languageCode) {
    this.recognition = new webkitSpeechRecognition();
    this.synthesis = window.speechSynthesis;
    this.language = languageCode;
  }
  
  startListening() {
    // Configure speech recognition for current language
    // Handle voice input and convert to text
  }
  
  speak(text) {
    // Convert text to speech in current language
  }
}
```

#### Price Discovery Component
```javascript
class PriceDiscovery {
  async searchPrices(product, location, language) {
    // Call price discovery API
    // Format results for display
    // Handle multilingual product names
  }
  
  displayPriceRange(priceData) {
    // Show price ranges with confidence levels
    // Display historical trends
    // Format currency according to Indian standards
  }
}
```

### Backend Service Interfaces

#### Price Discovery Service API
```javascript
// GET /api/v1/prices/search
{
  "product": "tomato",
  "location": "Chennai",
  "language": "ta",
  "unit": "kg"
}

// Response
{
  "success": true,
  "data": {
    "product": "தக்காளி",
    "location": "சென்னை",
    "priceRange": {
      "min": 25,
      "max": 35,
      "average": 30,
      "currency": "INR",
      "unit": "kg"
    },
    "confidence": 0.85,
    "lastUpdated": "2024-01-15T10:30:00Z",
    "sources": ["APMC Chennai", "Local Market Data"],
    "trends": {
      "weekly": "+5%",
      "monthly": "-2%"
    }
  }
}
```

#### Negotiation Assistant Service API
```javascript
// POST /api/v1/negotiation/suggest
{
  "buyerOffer": 25,
  "vendorPrice": 35,
  "product": "tomato",
  "language": "hi",
  "context": {
    "marketPrice": 30,
    "season": "winter",
    "quantity": "5kg"
  }
}

// Response
{
  "success": true,
  "data": {
    "suggestions": [
      {
        "type": "buyer",
        "message": "बाजार भाव ₹30 है, क्या आप ₹28 में दे सकते हैं?",
        "reasoning": "Market price justification with small increment"
      },
      {
        "type": "vendor",
        "message": "यह अच्छी गुणवत्ता का टमाटर है, ₹32 अंतिम दाम",
        "reasoning": "Quality emphasis with moderate counter-offer"
      }
    ],
    "fairPrice": 30,
    "negotiationTips": [
      "सर्दियों में टमाटर की कीमत स्थिर रहती है",
      "5 किलो खरीदने पर छूट मिल सकती है"
    ]
  }
}
```

#### Translation Service API
```javascript
// POST /api/v1/translate
{
  "text": "What is the price of tomatoes?",
  "from": "en",
  "to": "ta"
}

// Response
{
  "success": true,
  "data": {
    "translatedText": "தக்காளியின் விலை என்ன?",
    "confidence": 0.92,
    "alternatives": ["தக்காளி விலை எவ்வளவு?"]
  }
}
```

## Data Models

### Product Model
```javascript
{
  "_id": "ObjectId",
  "name": {
    "en": "Tomato",
    "hi": "टमाटर", 
    "ta": "தக்காளி"
  },
  "category": "vegetables",
  "subcategory": "fresh_produce",
  "aliases": {
    "en": ["tomatoes", "red tomato"],
    "hi": ["लाल टमाटर", "ताजा टमाटर"],
    "ta": ["சிவப்பு தக்காளி", "புதிய தக்காளி"]
  },
  "standardUnit": "kg",
  "seasonality": {
    "peak": ["winter", "spring"],
    "low": ["monsoon"]
  },
  "storageLife": 7,
  "qualityFactors": ["color", "firmness", "size"]
}
```

### Price Data Model
```javascript
{
  "_id": "ObjectId",
  "productId": "ObjectId",
  "location": {
    "city": "Chennai",
    "state": "Tamil Nadu",
    "market": "Koyambedu Wholesale Market",
    "coordinates": [13.0827, 80.2707]
  },
  "price": {
    "min": 25,
    "max": 35,
    "average": 30,
    "currency": "INR",
    "unit": "kg"
  },
  "timestamp": "2024-01-15T10:30:00Z",
  "source": "APMC_API",
  "quality": "Grade A",
  "confidence": 0.85,
  "volume": 1000,
  "trends": {
    "daily": "+2%",
    "weekly": "+5%",
    "monthly": "-2%"
  }
}
```

### User Session Model
```javascript
{
  "sessionId": "uuid",
  "language": "ta",
  "location": {
    "city": "Chennai",
    "detected": true
  },
  "preferences": {
    "voiceEnabled": true,
    "units": "metric",
    "currency": "INR"
  },
  "searchHistory": [
    {
      "product": "tomato",
      "timestamp": "2024-01-15T10:30:00Z"
    }
  ],
  "createdAt": "2024-01-15T10:00:00Z",
  "lastActive": "2024-01-15T10:30:00Z"
}
```

### Negotiation Context Model
```javascript
{
  "_id": "ObjectId",
  "sessionId": "uuid",
  "product": "tomato",
  "buyerOffer": 25,
  "vendorPrice": 35,
  "marketContext": {
    "averagePrice": 30,
    "season": "winter",
    "supply": "normal",
    "demand": "high"
  },
  "suggestions": [
    {
      "role": "buyer",
      "message": "बाजार भाव ₹30 है, क्या आप ₹28 में दे सकते हैं?",
      "strategy": "market_price_reference"
    }
  ],
  "language": "hi",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

Now I need to use the prework tool to analyze the acceptance criteria before writing the Correctness Properties section:

<function_calls>
<invoke name="prework">
<parameter name="featureName">multilingual-mandi

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

Based on the prework analysis, the following properties ensure the system meets its functional requirements:

### Property 1: Multilingual Interface Consistency
*For any* user interface state and any supported language (Tamil, Hindi, English), switching to that language should render all interface elements in the selected language with consistent terminology throughout the platform.
**Validates: Requirements 1.2, 1.4, 3.3**

### Property 2: Session State Preservation During Language Switch
*For any* user session with existing data, switching languages should preserve all session data while updating the interface language immediately.
**Validates: Requirements 1.3**

### Property 3: Indian Number Formatting
*For any* numerical or currency value displayed on the platform, the formatting should follow Indian standards (lakhs/crores notation, rupee symbol placement).
**Validates: Requirements 1.5**

### Property 4: Price Discovery Response Time
*For any* valid product search query, the Price Discovery Engine should return results within 3 seconds.
**Validates: Requirements 2.1**

### Property 5: Comprehensive Price Information Display
*For any* price information displayed, it should include price ranges, averages, location variations, data sources, timestamps, confidence levels, explanatory factors, and historical trends.
**Validates: Requirements 2.2, 6.1, 6.2, 6.3, 6.4**

### Property 6: Location-Specific Price Data
*For any* location specification, the Price Discovery Engine should provide pricing data that varies appropriately based on the specified location.
**Validates: Requirements 2.3**

### Property 7: Negotiation Suggestion Generation
*For any* valid buyer offer and vendor price input, the Negotiation Assistant should generate contextual suggestions that consider market prices, seasonal factors, and adapt based on the price difference.
**Validates: Requirements 3.1, 3.2, 3.5**

### Property 8: Comprehensive Voice Interface Processing
*For any* voice input in supported languages, the system should accurately transcribe speech, provide audio feedback confirmation, and support text-to-speech output for responses.
**Validates: Requirements 4.1, 4.2, 4.3**

### Property 9: Voice-Text Input Mode Switching
*For any* user session, switching between voice and text input modes should preserve context and maintain seamless interaction.
**Validates: Requirements 4.5**

### Property 10: Cross-Language Product Matching
*For any* product name entered in Tamil, Hindi, or English, the system should provide relevant auto-suggestions and match to the same product entity regardless of input language.
**Validates: Requirements 5.1, 5.2**

### Property 11: Location Data Validation and Normalization
*For any* location input, the system should validate and normalize the data for accurate market matching.
**Validates: Requirements 5.3**

### Property 12: Categorized Search Results
*For any* search results displayed, they should include product categories and subcategories for proper organization.
**Validates: Requirements 5.5**

### Property 13: Responsive Design Adaptation
*For any* device type (mobile, tablet, desktop), the platform should provide a responsive design that adapts appropriately to different screen sizes.
**Validates: Requirements 7.1**

### Property 14: Navigation Consistency
*For any* navigation between platform features, consistent navigation patterns should be maintained across all pages.
**Validates: Requirements 7.2**

### Property 15: Accessibility Compliance
*For any* platform interface, it should follow WCAG 2.1 accessibility guidelines for inclusive design.
**Validates: Requirements 7.5**

### Property 16: Comprehensive Data Security
*For any* user data transmission and storage, the system should use HTTPS encryption, implement secure authentication, and store only necessary personal information.
**Validates: Requirements 8.1, 8.3, 8.5**

### Property 17: Data Consent and Privacy
*For any* data collection activity, the system should obtain explicit user consent and explain data usage clearly.
**Validates: Requirements 8.2**

### Property 18: Data Deletion Compliance
*For any* user data deletion request, the system should remove all associated personal data within 30 days.
**Validates: Requirements 8.4**

## Error Handling

### Voice Recognition Failures
- **Graceful Degradation**: When voice recognition fails, provide clear error messages and automatically fallback to text input
- **Language Detection**: If language detection fails, default to user's previously selected language or English
- **Audio Quality Issues**: Provide feedback about audio quality and suggest optimal recording conditions

### Price Data Unavailability
- **Stale Data Handling**: When recent price data is unavailable, display historical trends with clear data freshness indicators
- **API Failures**: Implement circuit breaker patterns for external market data APIs with cached fallbacks
- **Partial Data**: When price data is limited, clearly communicate limitations and uncertainty levels

### Translation Service Failures
- **Fallback Languages**: If translation fails for a specific language pair, fallback to English as intermediate language
- **Offline Capability**: Cache common translations for basic functionality when translation services are unavailable
- **Quality Assurance**: Implement confidence thresholds for translations and flag low-confidence results

### Network and Performance Issues
- **Progressive Loading**: Load critical functionality first, then enhance with additional features
- **Offline Mode**: Provide cached price viewing and basic functionality when network is unavailable
- **Timeout Handling**: Implement appropriate timeouts for all external service calls with user feedback

### Input Validation and Sanitization
- **Product Name Validation**: Validate product names against known agricultural products database
- **Location Validation**: Verify location inputs against Indian geographical data
- **Price Range Validation**: Ensure price inputs are within reasonable ranges for agricultural products

## Testing Strategy

### Dual Testing Approach

The platform requires both unit testing and property-based testing for comprehensive coverage:

**Unit Tests** focus on:
- Specific examples of language switching behavior
- Edge cases like stale price data handling (Requirements 2.5)
- Error conditions like voice recognition failures (Requirements 4.4)
- Data limitation scenarios (Requirements 6.5)
- Integration points between components
- Specific UI behavior examples (Requirements 1.1)

**Property-Based Tests** verify universal properties across all inputs:
- Multilingual consistency across random UI states and languages
- Price information completeness for any price data
- Voice processing accuracy across random audio inputs
- Cross-language product matching for any product names
- Security measures for any data transmission
- Responsive design for any screen size variations

### Property-Based Testing Configuration

**Framework Selection**: Use fast-check (JavaScript) for property-based testing
**Test Configuration**: Minimum 100 iterations per property test to ensure comprehensive input coverage
**Test Tagging**: Each property test must include a comment referencing its design document property

Example test tag format:
```javascript
// Feature: multilingual-mandi, Property 1: Multilingual Interface Consistency
```

**Implementation Requirements**:
- Each correctness property must be implemented by exactly one property-based test
- Property tests should generate random inputs within valid domains
- Unit tests should complement property tests by covering specific examples and edge cases
- Both test types are required for complete validation

### Integration Testing

**End-to-End Scenarios**:
- Complete price discovery workflow across all languages
- Voice-to-negotiation suggestion pipeline
- Cross-language product search and price comparison
- Mobile-to-desktop responsive behavior validation

**Performance Testing**:
- Price discovery response time validation under load
- Voice processing latency across different audio qualities
- Translation service performance with concurrent requests
- Database query optimization for product searches

**Security Testing**:
- HTTPS enforcement across all endpoints
- Data encryption validation for stored information
- Authentication security measure verification
- Privacy compliance testing for data collection flows