// Enhanced Multilingual Mandi Frontend Application
class MultilingualMandi {
    constructor() {
        this.currentLanguage = 'en';
        this.currentScreen = 'dashboard';
        this.voiceMode = false;
        this.apiBaseUrl = '/api';
        this.translationHistory = [];
        this.recognition = null;
        this.synthesis = window.speechSynthesis;
        
        // Initialize the application
        this.init();
    }

    async init() {
        // Show loading screen
        this.showLoadingScreen();
        
        // Initialize voice recognition if available
        this.initVoiceRecognition();
        
        // Load initial data
        await this.loadInitialData();
        
        // Set up event listeners
        this.setupEventListeners();
        
        // Hide loading screen and show app
        setTimeout(() => {
            this.hideLoadingScreen();
            this.updateDashboardStats();
        }, 2000);
    }

    showLoadingScreen() {
        document.getElementById('loadingScreen').style.display = 'flex';
        document.getElementById('app').style.display = 'none';
    }

    hideLoadingScreen() {
        document.getElementById('loadingScreen').style.display = 'none';
        document.getElementById('app').style.display = 'block';
    }

    initVoiceRecognition() {
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            this.recognition = new SpeechRecognition();
            this.recognition.continuous = false;
            this.recognition.interimResults = false;
            this.recognition.lang = 'en-IN';
        }
    }

    async loadInitialData() {
        try {
            // Load supported products and locations
            const [productsRes, locationsRes, languagesRes] = await Promise.all([
                fetch(`${this.apiBaseUrl}/products`),
                fetch(`${this.apiBaseUrl}/locations`),
                fetch(`${this.apiBaseUrl}/languages`)
            ]);

            this.supportedProducts = await productsRes.json();
            this.supportedLocations = await locationsRes.json();
            this.supportedLanguages = await languagesRes.json();

            // Populate dropdowns
            this.populateLocationDropdowns();
        } catch (error) {
            console.error('Failed to load initial data:', error);
            this.showToast('Failed to load application data', 'error');
        }
    }

    populateLocationDropdowns() {
        const locationSelects = ['locationSelect', 'negLocationSelect'];
        locationSelects.forEach(selectId => {
            const select = document.getElementById(selectId);
            if (select && this.supportedLocations.locations) {
                select.innerHTML = '';
                this.supportedLocations.locations.forEach(location => {
                    const option = document.createElement('option');
                    option.value = location;
                    option.textContent = location.charAt(0).toUpperCase() + location.slice(1);
                    select.appendChild(option);
                });
            }
        });
    }

    setupEventListeners() {
        // Navigation
        document.querySelectorAll('.nav-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const screen = e.currentTarget.dataset.screen;
                this.showScreen(screen);
            });
        });

        // Voice toggle
        document.getElementById('voiceToggle').addEventListener('click', () => {
            this.toggleVoiceMode();
        });

        // Global language change
        document.getElementById('globalLanguage').addEventListener('change', (e) => {
            this.changeGlobalLanguage(e.target.value);
        });

        // Product input with suggestions
        const productInput = document.getElementById('productInput');
        if (productInput) {
            productInput.addEventListener('input', (e) => {
                this.showProductSuggestions(e.target.value);
            });
            productInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    this.searchPrices();
                }
            });
        }

        // Negotiation inputs
        const buyerInput = document.getElementById('buyerOfferInput');
        const vendorInput = document.getElementById('vendorPriceInput');
        if (buyerInput && vendorInput) {
            [buyerInput, vendorInput].forEach(input => {
                input.addEventListener('keypress', (e) => {
                    if (e.key === 'Enter') {
                        this.generateNegotiationSuggestions();
                    }
                });
            });
        }

        // Translation textarea
        const sourceTextArea = document.getElementById('sourceTextArea');
        if (sourceTextArea) {
            sourceTextArea.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' && e.ctrlKey) {
                    this.translateText();
                }
            });
        }
    }

    showScreen(screenId) {
        // Hide all screens
        document.querySelectorAll('.screen').forEach(screen => {
            screen.classList.remove('active');
        });

        // Show selected screen
        document.getElementById(screenId).classList.add('active');

        // Update navigation
        document.querySelectorAll('.nav-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        document.querySelector(`[data-screen="${screenId}"]`).classList.add('active');

        this.currentScreen = screenId;

        // Screen-specific initialization
        if (screenId === 'dashboard') {
            this.updateDashboardStats();
        }
    }

    toggleVoiceMode() {
        this.voiceMode = !this.voiceMode;
        const voiceToggle = document.getElementById('voiceToggle');
        
        if (this.voiceMode) {
            voiceToggle.classList.add('active');
            this.showToast('Voice mode activated', 'success');
        } else {
            voiceToggle.classList.remove('active');
            this.showToast('Voice mode deactivated', 'success');
        }
    }

    changeGlobalLanguage(languageCode) {
        this.currentLanguage = languageCode;
        
        // Update other language selectors
        const languageSelects = ['priceLanguageSelect', 'negotiationLanguageSelect'];
        languageSelects.forEach(selectId => {
            const select = document.getElementById(selectId);
            if (select) {
                select.value = this.getLanguageName(languageCode);
            }
        });

        // Update voice recognition language
        if (this.recognition) {
            this.recognition.lang = this.getVoiceLanguageCode(languageCode);
        }

        this.showToast(`Language changed to ${this.getLanguageName(languageCode)}`, 'success');
    }

    getLanguageName(code) {
        const languageMap = {
            'en': 'english',
            'hi': 'hindi',
            'ta': 'tamil',
            'bn': 'bengali'
        };
        return languageMap[code] || 'english';
    }

    getVoiceLanguageCode(code) {
        const voiceMap = {
            'en': 'en-IN',
            'hi': 'hi-IN',
            'ta': 'ta-IN',
            'bn': 'bn-IN'
        };
        return voiceMap[code] || 'en-IN';
    }

    updateDashboardStats() {
        // Animate stats with random updates
        const stats = [
            { id: 'activeUsers', min: 1000, max: 2000 },
            { id: 'priceQueries', min: 10000, max: 20000 },
            { id: 'negotiations', min: 500, max: 1500 },
            { id: 'languages', value: 6 }
        ];

        stats.forEach(stat => {
            const element = document.getElementById(stat.id);
            if (element) {
                if (stat.value) {
                    element.textContent = stat.value;
                } else {
                    const value = Math.floor(Math.random() * (stat.max - stat.min) + stat.min);
                    this.animateNumber(element, parseInt(element.textContent) || 0, value);
                }
            }
        });
    }

    animateNumber(element, start, end) {
        const duration = 2000;
        const startTime = performance.now();
        
        const animate = (currentTime) => {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            
            const current = Math.floor(start + (end - start) * progress);
            element.textContent = current.toLocaleString();
            
            if (progress < 1) {
                requestAnimationFrame(animate);
            }
        };
        
        requestAnimationFrame(animate);
    }

    showProductSuggestions(query) {
        const suggestionsDiv = document.getElementById('productSuggestions');
        if (!suggestionsDiv || !query || query.length < 2) {
            if (suggestionsDiv) suggestionsDiv.style.display = 'none';
            return;
        }

        const suggestions = this.supportedProducts.products.filter(product =>
            product.toLowerCase().includes(query.toLowerCase())
        ).slice(0, 5);

        if (suggestions.length > 0) {
            suggestionsDiv.innerHTML = suggestions.map(product => 
                `<div class="suggestion-item" onclick="app.selectProduct('${product}')">${product}</div>`
            ).join('');
            suggestionsDiv.style.display = 'block';
        } else {
            suggestionsDiv.style.display = 'none';
        }
    }

    selectProduct(product) {
        document.getElementById('productInput').value = product;
        document.getElementById('productSuggestions').style.display = 'none';
    }

    async searchPrices() {
        const productInput = document.getElementById('productInput');
        const locationSelect = document.getElementById('locationSelect');
        const languageSelect = document.getElementById('priceLanguageSelect');
        const searchBtn = document.getElementById('searchPricesBtn');
        const resultsDiv = document.getElementById('priceResults');

        const product = productInput.value.trim();
        const location = locationSelect.value;
        const language = languageSelect.value;

        if (!product) {
            this.showToast('Please enter a product name', 'warning');
            return;
        }

        // Show loading state
        searchBtn.classList.add('loading');
        searchBtn.disabled = true;
        searchBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Searching...';

        try {
            const response = await fetch(`${this.apiBaseUrl}/price`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    product: product,
                    location: location,
                    language: language
                })
            });

            const data = await response.json();

            if (data.success) {
                this.displayPriceResults(data);
                resultsDiv.style.display = 'block';
                resultsDiv.scrollIntoView({ behavior: 'smooth' });
            } else {
                throw new Error(data.error || 'Price discovery failed');
            }

        } catch (error) {
            console.error('Price search error:', error);
            this.showToast('Failed to get price information', 'error');
        } finally {
            // Reset button state
            searchBtn.classList.remove('loading');
            searchBtn.disabled = false;
            searchBtn.innerHTML = '<i class="fas fa-search"></i> <span data-key="searchPrices">Search Prices</span>';
        }
    }

    displayPriceResults(data) {
        // Update product name
        document.getElementById('resultProduct').textContent = data.product_translated || data.product;

        // Update confidence badge
        const confidence = Math.round(data.price_range.confidence * 100);
        document.getElementById('confidenceText').textContent = `${confidence}% Confidence`;
        
        const confidenceBadge = document.getElementById('confidenceBadge');
        if (confidence >= 80) {
            confidenceBadge.className = 'confidence-badge';
            confidenceBadge.style.background = 'var(--success-color)';
        } else if (confidence >= 60) {
            confidenceBadge.style.background = 'var(--warning-color)';
        } else {
            confidenceBadge.style.background = 'var(--error-color)';
        }

        // Update price display
        const priceRange = data.price_range;
        document.getElementById('priceRange').textContent = 
            `₹${priceRange.minimum} - ₹${priceRange.maximum} / ${priceRange.unit}`;
        document.getElementById('averagePrice').textContent = 
            `₹${priceRange.average} / ${priceRange.unit}`;

        // Update details
        document.getElementById('priceSources').textContent = data.sources.join(', ');
        document.getElementById('lastUpdated').textContent = this.formatTimeAgo(data.last_updated);
        
        // Update trend
        const trendElement = document.getElementById('marketTrend');
        const weeklyTrend = data.trends.weekly;
        trendElement.textContent = `${weeklyTrend} this week`;
        trendElement.className = weeklyTrend.startsWith('+') ? 'trend-positive' : 'trend-negative';

        // Update insights
        this.displayMarketInsights(data);
    }

    displayMarketInsights(data) {
        const insightsList = document.getElementById('insightsList');
        const insights = [
            `Current season: ${data.season}`,
            `Quality grades available: ${data.quality_grades.join(', ')}`,
            `Markets: ${data.markets.join(', ')}`,
            ...data.factors_affecting_price
        ];

        insightsList.innerHTML = insights.map(insight => 
            `<div class="insight-item">
                <i class="fas fa-info-circle"></i>
                <span>${insight}</span>
            </div>`
        ).join('');
    }

    async generateNegotiationSuggestions() {
        const productInput = document.getElementById('negProductInput');
        const locationSelect = document.getElementById('negLocationSelect');
        const buyerOfferInput = document.getElementById('buyerOfferInput');
        const vendorPriceInput = document.getElementById('vendorPriceInput');
        const languageSelect = document.getElementById('negotiationLanguageSelect');
        const generateBtn = document.getElementById('generateSuggestionsBtn');
        const resultsDiv = document.getElementById('negotiationResults');

        const product = productInput.value.trim() || document.getElementById('productInput').value.trim();
        const location = locationSelect.value;
        const buyerOffer = parseFloat(buyerOfferInput.value);
        const vendorPrice = parseFloat(vendorPriceInput.value);
        const language = languageSelect.value;

        if (!product || !buyerOffer || !vendorPrice) {
            this.showToast('Please fill in all required fields', 'warning');
            return;
        }

        if (buyerOffer >= vendorPrice) {
            this.showToast('Buyer offer should be less than vendor price', 'warning');
            return;
        }

        // Show loading state
        generateBtn.classList.add('loading');
        generateBtn.disabled = true;
        generateBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Generating...';

        try {
            const response = await fetch(`${this.apiBaseUrl}/negotiate`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    product: product,
                    location: location,
                    buyer_offer: buyerOffer,
                    vendor_expected_price: vendorPrice,
                    language: language
                })
            });

            const data = await response.json();

            if (data.success) {
                this.displayNegotiationResults(data.data);
                resultsDiv.style.display = 'block';
                resultsDiv.scrollIntoView({ behavior: 'smooth' });
            } else {
                throw new Error(data.error || 'Negotiation assistance failed');
            }

        } catch (error) {
            console.error('Negotiation error:', error);
            this.showToast('Failed to generate negotiation suggestions', 'error');
        } finally {
            // Reset button state
            generateBtn.classList.remove('loading');
            generateBtn.disabled = false;
            generateBtn.innerHTML = '<i class="fas fa-brain"></i> <span data-key="generateSuggestions">Generate AI Suggestions</span>';
        }
    }

    displayNegotiationResults(data) {
        // Update fair price
        document.getElementById('fairPriceDisplay').textContent = `₹${data.counter_offer} / kg`;
        document.getElementById('fairnessScore').textContent = `${data.fairness_score}/100`;

        // Update suggestions
        document.getElementById('buyerSuggestion').textContent = data.buyer_suggestion;
        document.getElementById('vendorSuggestion').textContent = data.vendor_suggestion;

        // Update tips
        const tipsList = document.getElementById('tipsList');
        if (data.tips && data.tips.length > 0) {
            tipsList.innerHTML = data.tips.map(tip => 
                `<div class="tip-item">
                    <i class="fas fa-lightbulb"></i>
                    <span>${tip}</span>
                </div>`
            ).join('');
        }
    }

    async translateText() {
        const sourceTextArea = document.getElementById('sourceTextArea');
        const targetTextArea = document.getElementById('targetTextArea');
        const sourceLanguageSelect = document.getElementById('sourceLanguage');
        const targetLanguageSelect = document.getElementById('targetLanguage');
        const translateBtn = document.querySelector('.translate-btn');

        const sourceText = sourceTextArea.value.trim();
        const sourceLanguage = sourceLanguageSelect.value;
        const targetLanguage = targetLanguageSelect.value;

        if (!sourceText) {
            this.showToast('Please enter text to translate', 'warning');
            return;
        }

        // Show loading state
        translateBtn.classList.add('loading');
        translateBtn.disabled = true;
        translateBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Translating...';
        targetTextArea.value = 'Translating...';

        try {
            const response = await fetch(`${this.apiBaseUrl}/translate`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    text: sourceText,
                    source_language: sourceLanguage,
                    target_language: targetLanguage
                })
            });

            const data = await response.json();

            if (data.success) {
                targetTextArea.value = data.translated_text;
                
                // Add to history
                this.addToTranslationHistory(sourceText, data.translated_text, sourceLanguage, targetLanguage);
                
                this.showToast('Translation completed', 'success');
            } else {
                throw new Error(data.error || 'Translation failed');
            }

        } catch (error) {
            console.error('Translation error:', error);
            targetTextArea.value = 'Translation failed. Please try again.';
            this.showToast('Translation failed', 'error');
        } finally {
            // Reset button state
            translateBtn.classList.remove('loading');
            translateBtn.disabled = false;
            translateBtn.innerHTML = '<i class="fas fa-arrow-right"></i> <span data-key="translate">Translate</span>';
        }
    }

    addToTranslationHistory(source, target, sourceLang, targetLang) {
        const historyItem = {
            source: source,
            target: target,
            sourceLang: sourceLang,
            targetLang: targetLang,
            timestamp: new Date()
        };

        this.translationHistory.unshift(historyItem);
        this.translationHistory = this.translationHistory.slice(0, 5); // Keep only last 5

        this.updateTranslationHistory();
    }

    updateTranslationHistory() {
        const historyDiv = document.getElementById('translationHistory');
        if (!historyDiv) return;

        if (this.translationHistory.length === 0) {
            historyDiv.innerHTML = '<p style="color: var(--text-secondary); text-align: center;">No recent translations</p>';
            return;
        }

        historyDiv.innerHTML = this.translationHistory.map(item => 
            `<div class="history-item">
                <div class="source">${item.source}</div>
                <div class="target">${item.target}</div>
            </div>`
        ).join('');
    }

    swapLanguages() {
        const sourceLanguageSelect = document.getElementById('sourceLanguage');
        const targetLanguageSelect = document.getElementById('targetLanguage');
        const sourceTextArea = document.getElementById('sourceTextArea');
        const targetTextArea = document.getElementById('targetTextArea');

        // Swap language selections
        const tempLang = sourceLanguageSelect.value;
        sourceLanguageSelect.value = targetLanguageSelect.value;
        targetLanguageSelect.value = tempLang;

        // Swap text content
        const tempText = sourceTextArea.value;
        sourceTextArea.value = targetTextArea.value;
        targetTextArea.value = tempText;
    }

    startVoiceInput(targetElementId) {
        if (!this.recognition) {
            this.showToast('Voice recognition not supported', 'error');
            return;
        }

        const targetElement = document.getElementById(targetElementId);
        if (!targetElement) return;

        this.recognition.onstart = () => {
            this.showToast('Listening...', 'success');
            targetElement.style.borderColor = 'var(--error-color)';
        };

        this.recognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            if (targetElement.tagName === 'TEXTAREA' || targetElement.tagName === 'INPUT') {
                targetElement.value = transcript;
            }
            this.showToast('Voice input captured', 'success');
        };

        this.recognition.onerror = (event) => {
            console.error('Voice recognition error:', event.error);
            this.showToast('Voice recognition failed', 'error');
        };

        this.recognition.onend = () => {
            targetElement.style.borderColor = 'var(--border-color)';
        };

        this.recognition.start();
    }

    speakText(elementId) {
        const element = document.getElementById(elementId);
        if (!element || !element.value) return;

        if (this.synthesis.speaking) {
            this.synthesis.cancel();
            return;
        }

        const utterance = new SpeechSynthesisUtterance(element.value);
        utterance.lang = this.getVoiceLanguageCode(this.currentLanguage);
        utterance.rate = 0.8;
        utterance.pitch = 1;

        this.synthesis.speak(utterance);
        this.showToast('Speaking text...', 'success');
    }

    copyText(elementId) {
        const element = document.getElementById(elementId);
        if (!element || !element.value) return;

        navigator.clipboard.writeText(element.value).then(() => {
            this.showToast('Text copied to clipboard', 'success');
        }).catch(() => {
            this.showToast('Failed to copy text', 'error');
        });
    }

    formatTimeAgo(timestamp) {
        if (!timestamp) return 'Unknown';
        
        const now = new Date();
        const time = new Date(timestamp);
        const diffInHours = Math.floor((now - time) / (1000 * 60 * 60));
        
        if (diffInHours < 1) return 'Less than an hour ago';
        if (diffInHours === 1) return '1 hour ago';
        if (diffInHours < 24) return `${diffInHours} hours ago`;
        
        const diffInDays = Math.floor(diffInHours / 24);
        if (diffInDays === 1) return '1 day ago';
        return `${diffInDays} days ago`;
    }

    showToast(message, type = 'success') {
        const toastContainer = document.getElementById('toastContainer');
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        
        const icon = type === 'success' ? 'check-circle' : 
                    type === 'error' ? 'exclamation-circle' : 
                    type === 'warning' ? 'exclamation-triangle' : 'info-circle';
        
        toast.innerHTML = `
            <i class="fas fa-${icon}"></i>
            <span>${message}</span>
        `;
        
        toastContainer.appendChild(toast);
        
        // Auto remove after 3 seconds
        setTimeout(() => {
            toast.remove();
        }, 3000);
    }
}

// Global functions for HTML onclick handlers
function showScreen(screenId) {
    app.showScreen(screenId);
}

function changeGlobalLanguage() {
    const select = document.getElementById('globalLanguage');
    app.changeGlobalLanguage(select.value);
}

function toggleVoiceMode() {
    app.toggleVoiceMode();
}

function searchPrices() {
    app.searchPrices();
}

function generateNegotiationSuggestions() {
    app.generateNegotiationSuggestions();
}

function translateText() {
    app.translateText();
}

function swapLanguages() {
    app.swapLanguages();
}

function startVoiceInput(elementId) {
    app.startVoiceInput(elementId);
}

function speakText(elementId) {
    app.speakText(elementId);
}

function copyText(elementId) {
    app.copyText(elementId);
}

// Initialize the application when DOM is loaded
let app;
document.addEventListener('DOMContentLoaded', () => {
    app = new MultilingualMandi();
});

// Export for potential testing
if (typeof module !== 'undefined' && module.exports) {
    module.exports = MultilingualMandi;
}
