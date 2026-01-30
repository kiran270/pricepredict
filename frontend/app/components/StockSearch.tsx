'use client'

import { useState, useEffect, useCallback, useMemo, useRef } from 'react'
import { Search, TrendingUp, Zap, Brain } from 'lucide-react'
import axios from 'axios'
import { PredictionData, SearchResult } from '../types/prediction'
import LoadingAnimation from './LoadingAnimation'


// Debounce hook for performance
const useDebounce = (value: string, delay: number) => {
  const [debouncedValue, setDebouncedValue] = useState(value)

  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedValue(value)
    }, delay)

    return () => {
      clearTimeout(handler)
    }
  }, [value, delay])

  return debouncedValue
}

interface StockSearchProps {
  onPrediction: (data: PredictionData) => void
  onLoading: (loading: boolean) => void
}

const API_BASE_URL = 'http://localhost:8000'

export default function StockSearch({ onPrediction, onLoading }: StockSearchProps) {
  const [symbol, setSymbol] = useState('')
  const [searchResults, setSearchResults] = useState<SearchResult[]>([])
  const [showResults, setShowResults] = useState(false)
  const [interval, setInterval] = useState('1d')
  const [loading, setLoading] = useState(false)
  const [searchLoading, setSearchLoading] = useState(false)
  const [error, setError] = useState('')
  const [autoUpdating, setAutoUpdating] = useState(false)

  
  // Refs to track previous values and prevent infinite loops
  const prevIntervalRef = useRef(interval)
  const hasInitialPredictionRef = useRef(false)
  const autoUpdateTimeoutRef = useRef<NodeJS.Timeout | null>(null)

  // Debounced search value for performance
  const debouncedSymbol = useDebounce(symbol, 300)

  // Close dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = () => {
      setShowResults(false)
    }

    if (showResults) {
      document.addEventListener('click', handleClickOutside)
      return () => document.removeEventListener('click', handleClickOutside)
    }
  }, [showResults])



  // Memoized popular stocks for performance
  const popularStocks = useMemo(() => [
    // US Stocks
    { symbol: 'AAPL', name: 'Apple' },
    { symbol: 'TSLA', name: 'Tesla' },
    { symbol: 'NVDA', name: 'NVIDIA' },
    { symbol: 'GOOGL', name: 'Google' },
    // Cryptocurrencies
    { symbol: 'BTC-USD', name: 'Bitcoin' },
    { symbol: 'ETH-USD', name: 'Ethereum' },
    { symbol: 'SOL-USD', name: 'Solana' },
    { symbol: 'ADA-USD', name: 'Cardano' },
    // Major Forex Pairs
    { symbol: 'EURUSD=X', name: 'Euro/US Dollar' },
    { symbol: 'GBPUSD=X', name: 'British Pound/US Dollar' },
    { symbol: 'USDJPY=X', name: 'US Dollar/Japanese Yen' },
    { symbol: 'USDCHF=X', name: 'US Dollar/Swiss Franc' },
    { symbol: 'AUDUSD=X', name: 'Australian Dollar/US Dollar' },
    { symbol: 'USDCAD=X', name: 'US Dollar/Canadian Dollar' },
    { symbol: 'NZDUSD=X', name: 'New Zealand Dollar/US Dollar' },
    { symbol: 'EURGBP=X', name: 'Euro/British Pound' },
    // Indian Indices
    { symbol: '^NSEI', name: 'Nifty 50' },
    { symbol: '^BSESN', name: 'Sensex' },
    // Indian Stocks
    { symbol: 'RELIANCE.NS', name: 'Reliance' },
    { symbol: 'TCS.NS', name: 'TCS' }
  ], [])

  // Local forex pairs for instant suggestions
  const forexPairs = useMemo(() => [
    // Major Pairs
    { symbol: 'EURUSD=X', name: 'Euro/US Dollar' },
    { symbol: 'GBPUSD=X', name: 'British Pound/US Dollar' },
    { symbol: 'USDJPY=X', name: 'US Dollar/Japanese Yen' },
    { symbol: 'USDCHF=X', name: 'US Dollar/Swiss Franc' },
    { symbol: 'USDCAD=X', name: 'US Dollar/Canadian Dollar' },
    { symbol: 'AUDUSD=X', name: 'Australian Dollar/US Dollar' },
    { symbol: 'NZDUSD=X', name: 'New Zealand Dollar/US Dollar' },
    
    // Cross Pairs
    { symbol: 'EURGBP=X', name: 'Euro/British Pound' },
    { symbol: 'EURJPY=X', name: 'Euro/Japanese Yen' },
    { symbol: 'EURCHF=X', name: 'Euro/Swiss Franc' },
    { symbol: 'GBPJPY=X', name: 'British Pound/Japanese Yen' },
    { symbol: 'GBPCHF=X', name: 'British Pound/Swiss Franc' },
    { symbol: 'CHFJPY=X', name: 'Swiss Franc/Japanese Yen' },
    { symbol: 'AUDJPY=X', name: 'Australian Dollar/Japanese Yen' },
    { symbol: 'CADJPY=X', name: 'Canadian Dollar/Japanese Yen' },
    
    // Emerging Markets
    { symbol: 'USDINR=X', name: 'US Dollar/Indian Rupee' },
    { symbol: 'USDCNY=X', name: 'US Dollar/Chinese Yuan' },
    { symbol: 'USDSGD=X', name: 'US Dollar/Singapore Dollar' },
    { symbol: 'USDHKD=X', name: 'US Dollar/Hong Kong Dollar' },
    { symbol: 'USDKRW=X', name: 'US Dollar/South Korean Won' },
    { symbol: 'USDMXN=X', name: 'US Dollar/Mexican Peso' },
    { symbol: 'USDBRL=X', name: 'US Dollar/Brazilian Real' },
    { symbol: 'USDZAR=X', name: 'US Dollar/South African Rand' },
    { symbol: 'USDTRY=X', name: 'US Dollar/Turkish Lira' },
    { symbol: 'USDRUB=X', name: 'US Dollar/Russian Ruble' }
  ], [])

  // Optimized search function with useCallback
  const searchSymbols = useCallback(async (searchTerm: string) => {
    if (searchTerm.length > 1) {
      setSearchLoading(true)
      
      // First, check for local forex matches
      const localForexMatches = forexPairs.filter(pair => 
        pair.symbol.toLowerCase().includes(searchTerm.toLowerCase()) ||
        pair.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        pair.symbol.replace('=X', '').toLowerCase().includes(searchTerm.toLowerCase())
      )
      
      try {
        const response = await axios.get(`${API_BASE_URL}/search/${searchTerm}`, {
          timeout: 5000 // Add timeout for better UX
        })
        
        // Ensure we have results and deduplicate them
        const apiResults = response.data.results || []
        
        // Combine local forex matches with API results, prioritizing forex
        const combinedResults = [
          ...localForexMatches,
          ...apiResults.filter((result: SearchResult) => 
            !localForexMatches.some(forex => forex.symbol === result.symbol)
          )
        ]
        
        const uniqueResults = combinedResults.filter((result: SearchResult, index: number, self: SearchResult[]) => 
          index === self.findIndex(r => r.symbol === result.symbol)
        )
        
        setSearchResults(uniqueResults)
        setShowResults(uniqueResults.length > 0)
      } catch (err) {
        console.error('Search error:', err)
        // If API fails, still show local forex matches
        setSearchResults(localForexMatches)
        setShowResults(localForexMatches.length > 0)
      } finally {
        setSearchLoading(false)
      }
    } else {
      setSearchResults([])
      setShowResults(false)
      setSearchLoading(false)
    }
  }, [forexPairs])

  // Effect for debounced search
  useEffect(() => {
    if (debouncedSymbol.length > 1) {
      searchSymbols(debouncedSymbol)
    } else {
      setSearchResults([])
      setShowResults(false)
      setSearchLoading(false)
    }
  }, [debouncedSymbol, searchSymbols])

  // Separate function for handling prediction to avoid infinite loops
  const triggerPrediction = useCallback(async (currentSymbol: string, currentInterval: string) => {
    if (!currentSymbol.trim()) return

    setLoading(true)
    onLoading(true)
    setError('')

    try {
      // Fetch prediction data (which already includes target prices)
      const predictionResponse = await axios.post(`${API_BASE_URL}/predict`, {
        symbol: currentSymbol.toUpperCase(),
        interval: currentInterval,
        timestamp: Date.now() // Cache busting
      }, {
        timeout: 30000,
        headers: {
          'Cache-Control': 'no-cache, no-store, must-revalidate',
          'Pragma': 'no-cache',
          'Expires': '0'
        }
      })

      // Use the prediction data directly (it already includes corrected target prices)
      onPrediction(predictionResponse.data)
      setShowResults(false)
    } catch (err: any) {
      console.error('❌ Prediction error:', err)
      setError(err.response?.data?.detail || 'Failed to get prediction')
    } finally {
      setLoading(false)
      onLoading(false)
    }
  }, [onPrediction, onLoading])

  // Optimized prediction handler with useCallback
  const handlePredict = useCallback(async () => {
    if (!symbol.trim()) {
      setError('Please enter a stock symbol')
      return
    }

    await triggerPrediction(symbol, interval)
    hasInitialPredictionRef.current = true // Mark that we've had an initial prediction
  }, [symbol, interval, triggerPrediction])

  // Optimized symbol selection with useCallback
  const selectSymbol = useCallback(async (selectedSymbol: string) => {
    setSymbol(selectedSymbol)
    setShowResults(false)
    
    // Auto-trigger prediction after symbol selection
    if (selectedSymbol.trim()) {
      await triggerPrediction(selectedSymbol, interval)
      hasInitialPredictionRef.current = true // Mark that we've had an initial prediction
    }
  }, [interval, triggerPrediction])

  // Auto-trigger prediction when interval changes (if symbol exists)
  useEffect(() => {
    const intervalChanged = prevIntervalRef.current !== interval
    
    // Clear any existing timeout
    if (autoUpdateTimeoutRef.current) {
      clearTimeout(autoUpdateTimeoutRef.current)
      setAutoUpdating(false)
    }
    
    // Only trigger if interval actually changed AND we have a symbol AND we've had an initial prediction
    if (intervalChanged && symbol.trim() && !loading && hasInitialPredictionRef.current) {
      setAutoUpdating(true)
      
      autoUpdateTimeoutRef.current = setTimeout(async () => {
        try {
          await triggerPrediction(symbol, interval)
        } finally {
          setAutoUpdating(false)
          autoUpdateTimeoutRef.current = null
        }
      }, 800) // Increased delay to 800ms for more stability
    }

    // Always update refs
    prevIntervalRef.current = interval

    // Cleanup function
    return () => {
      if (autoUpdateTimeoutRef.current) {
        clearTimeout(autoUpdateTimeoutRef.current)
        autoUpdateTimeoutRef.current = null
        setAutoUpdating(false)
      }
    }
  }, [interval]) // Only depend on the values that should trigger updates





  return (
    <div className="glass-card holographic-border flex-1 flex flex-col overflow-hidden">
      {/* Header */}
      <div className="flex items-center mb-4">
        <div className="p-1.5 bg-gradient-to-r from-blue-500/20 to-purple-500/20 rounded-lg mr-2.5">
          <Search className="w-5 h-5 text-blue-400" />
        </div>
        <div>
          <h2 className="text-lg font-bold text-white">Neural Scanner</h2>
          <p className="text-white/80 text-xs">AI Market Analysis</p>
        </div>
      </div>

      {/* Stock Symbol Input */}
      <div className="relative mb-4" onClick={(e) => e.stopPropagation()}>
        <div className="relative">
          <input
            type="text"
            value={symbol}
            onChange={(e) => setSymbol(e.target.value)}
            placeholder="Enter symbol (AAPL, BTC-USD, EURUSD=X, RELIANCE.NS...)"
            className="w-full px-4 py-2.5 pl-10 pr-10 bg-white/15 backdrop-blur-md border border-white/30 rounded-lg text-white placeholder-white/70 focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500/50 outline-none transition-all duration-300 text-sm"
            onKeyPress={(e) => e.key === 'Enter' && handlePredict()}
            onFocus={() => {
              if (searchResults.length > 0) setShowResults(true)
            }}
          />
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-white/40" />
          {searchLoading && (
            <div className="absolute right-3 top-1/2 transform -translate-y-1/2">
              <div className="w-4 h-4 border-2 border-white/20 border-t-blue-400 rounded-full animate-spin"></div>
            </div>
          )}
        </div>
        
        {/* Search Results Dropdown */}
        {showResults && searchResults.length > 0 && (
          <div className="absolute z-20 w-full mt-2 bg-gray-900/95 backdrop-blur-xl border border-white/30 rounded-xl shadow-2xl max-h-60 overflow-y-auto">
            {searchResults
              .filter((result, index, self) => 
                index === self.findIndex(r => r.symbol === result.symbol)
              )
              .map((result) => (
                <div
                  key={result.symbol}
                  className="px-4 py-3 hover:bg-white/15 cursor-pointer border-b border-white/10 last:border-b-0 transition-all duration-200"
                  onClick={() => selectSymbol(result.symbol)}
                >
                  <div className="font-semibold text-white">{result.symbol}</div>
                  <div className="text-sm text-white/90">{result.name}</div>
                </div>
              ))}
          </div>
        )}
      </div>

      {/* Time Interval Selection */}
      <div className="mb-3 flex-shrink-0">
        <label className="block text-white/80 text-sm font-medium mb-1.5">
          Prediction Timeframe
        </label>
        <div className="relative">
          <select
            value={interval}
            onChange={(e) => setInterval(e.target.value)}
            className="w-full p-2.5 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500/50 outline-none transition-all duration-300 cursor-pointer appearance-none text-sm"
          >
            <option value="5m" className="bg-gray-900 text-white">⚡ 5 Minutes - High-Frequency Scalping</option>
            <option value="15m" className="bg-gray-900 text-white">🔥 15 Minutes - Scalping & Quick Trades</option>
            <option value="1h" className="bg-gray-900 text-white">⚡ 1 Hour - Scalping & Day Trading</option>
            <option value="1d" className="bg-gray-900 text-white">📈 1 Day - Swing Trading</option>
            <option value="1wk" className="bg-gray-900 text-white">📊 1 Week - Position Trading</option>
          </select>
          <div className="absolute inset-y-0 right-0 flex items-center pr-3 pointer-events-none">
            {autoUpdating ? (
              <div className="w-4 h-4 border-2 border-white/20 border-t-blue-400 rounded-full animate-spin"></div>
            ) : (
              <svg className="w-4 h-4 text-white/60" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
              </svg>
            )}
          </div>
        </div>

      </div>



      {/* Error Message */}
      {error && (
        <div className="mb-3 p-3 bg-red-500/20 border border-red-500/30 text-red-300 rounded-lg backdrop-blur-sm">
          <div className="flex items-center space-x-2">
            <div className="w-2 h-2 bg-red-400 rounded-full"></div>
            <span className="text-sm">{error}</span>
          </div>
        </div>
      )}

      {/* Predict Button */}
      <div className="mt-auto space-y-2">
        {loading ? (
          <div className="glass-card-dark border border-blue-500/30">
            <LoadingAnimation message="Neural Networks Processing Market Data..." />
          </div>
        ) : (
          <>
            <button
              onClick={handlePredict}
              disabled={loading}
              className="w-full btn-primary flex items-center justify-center space-x-3 hover:shadow-neon-strong py-2.5"
            >
              <Zap className="w-4 h-4" />
              <span className="font-semibold text-sm">Analyze Market</span>
            </button>
            
            {/* Cache Clear Button */}
            <button
              onClick={async (e) => {
                const button = e.currentTarget;
                const originalText = button.innerHTML;
                button.innerHTML = '⏳ Refreshing...';
                button.disabled = true;
                
                try {
                  console.log('Attempting to clear cache...');
                  const response = await fetch('http://localhost:8000/clear-cache', {
                    method: 'POST',
                    headers: { 
                      'Content-Type': 'application/json',
                      'Accept': 'application/json'
                    },
                    mode: 'cors'
                  });
                  
                  console.log('Response status:', response.status);
                  
                  if (response.ok) {
                    const result = await response.json();
                    console.log('Cache cleared:', result);
                    button.innerHTML = '✅ Cache Cleared!';
                    
                    // Also trigger a new prediction if we have a symbol
                    if (symbol.trim()) {
                      setTimeout(async () => {
                        try {
                          await triggerPrediction(symbol, interval);
                        } catch (err) {
                          console.error('Failed to trigger new prediction:', err);
                        }
                      }, 500);
                    }
                    
                    setTimeout(() => {
                      button.innerHTML = originalText;
                      button.disabled = false;
                    }, 2000);
                  } else {
                    throw new Error(`HTTP ${response.status}: ${response.statusText}`);
                  }
                } catch (error) {
                  console.error('Failed to clear cache:', error);
                  button.innerHTML = '❌ Failed to refresh';
                  setTimeout(() => {
                    button.innerHTML = originalText;
                    button.disabled = false;
                  }, 2000);
                }
              }}
              className="w-full text-xs py-2 px-3 bg-gradient-to-r from-orange-500/30 to-red-500/30 hover:from-orange-500/40 hover:to-red-500/40 border-2 border-orange-500/60 hover:border-orange-500/80 rounded-lg text-orange-100 hover:text-white transition-all duration-300 font-semibold disabled:opacity-50 hover:scale-105 hover:shadow-xl hover:shadow-orange-500/30 animate-pulse"
            >
              🔄 Force Refresh Data
            </button>
            
            {/* Target Prices Test Button */}
            <button
              onClick={async () => {
                if (!symbol.trim()) {
                  alert('Please enter a stock symbol first (e.g., AAPL)')
                  return
                }
                
                try {
                  const response = await fetch(`http://localhost:8000/target-prices/${symbol}`)
                  const data = await response.json()
                  
                  let message = `Target Prices for ${data.symbol}:\n\n`
                  message += `Current Price: $${data.current_price.toFixed(2)}\n`
                  message += `Direction: ${data.direction}\n`
                  message += `Confidence: ${(data.confidence * 100).toFixed(1)}%\n`
                  message += `Technical Score: ${(data.target_prices.technical_score * 100).toFixed(1)}%\n\n`
                  
                  if (data.target_prices.target_prices.conservative) {
                    const cons = data.target_prices.target_prices.conservative
                    message += `Conservative Target: $${cons.price.toFixed(2)} (${(cons.probability * 100).toFixed(0)}% probability)\n`
                  }
                  
                  if (data.target_prices.target_prices.moderate) {
                    const mod = data.target_prices.target_prices.moderate
                    message += `Moderate Target: $${mod.price.toFixed(2)} (${(mod.probability * 100).toFixed(0)}% probability)\n`
                  }
                  
                  if (data.target_prices.target_prices.aggressive) {
                    const agg = data.target_prices.target_prices.aggressive
                    message += `Aggressive Target: $${agg.price.toFixed(2)} (${(agg.probability * 100).toFixed(0)}% probability)\n`
                  }
                  
                  if (data.target_prices.recommendation) {
                    message += `\nRecommendation: ${data.target_prices.recommendation.strength}\n`
                    message += `${data.target_prices.recommendation.summary}`
                  }
                  
                  alert(message)
                } catch (error) {
                  alert(`Error fetching target prices: ${error.message}`)
                }
              }}
              className="w-full text-sm py-3 px-4 bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700 border-2 border-purple-400 hover:border-purple-300 rounded-lg text-white transition-all duration-300 font-semibold hover:scale-105 hover:shadow-xl hover:shadow-purple-500/50 cursor-pointer"
            >
              🎯 Get Target Prices
            </button>

          </>
        )}
      </div>



    </div>
  )
}