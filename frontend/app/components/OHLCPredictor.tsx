'use client'

import { useState } from 'react'
import { TrendingUp, TrendingDown, BarChart3, Clock, Target } from 'lucide-react'
import CandlestickChart from './CandlestickChart'

interface OHLCCandle {
  open: number
  high: number
  low: number
  close: number
}

interface CandleAnalysis {
  candle_number: number
  type: string
  pattern: string
  body_size_pct: number
  upper_shadow_pct: number
  lower_shadow_pct: number
  range_pct: number
  change_from_current_pct: number
}

interface OHLCPrediction {
  status: string
  message?: string // For test responses
  test_predictions?: {
    open: number[]
    high: number[]
    low: number[]
    close: number[]
  }
  predictions?: {
    open: number[]
    high: number[]
    low: number[]
    close: number[]
  }
  confidence_scores?: {
    open: number
    high: number
    low: number
    close: number
  }
  predicted_changes_pct?: number[]
  candle_analysis?: CandleAnalysis[]
  current_price?: number
  prediction_summary?: {
    trend_direction: string
    total_change_pct: number
    avg_confidence: number
    volatility_forecast: number
  }
  symbol: string
  interval: string
  num_candles?: number
  num_candles_requested?: number
  processing_time_seconds?: number
}

interface OHLCPredictorProps {
  // Make props optional so component can be standalone
  symbol?: string
  interval?: string
}

export default function OHLCPredictor({ symbol: initialSymbol, interval: initialInterval }: OHLCPredictorProps) {
  const [prediction, setPrediction] = useState<OHLCPrediction | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [numCandles, setNumCandles] = useState(5)
  
  // Add state for symbol and interval inputs
  const [symbol, setSymbol] = useState(initialSymbol || 'AAPL')
  const [interval, setInterval] = useState(initialInterval || '1d')

  // Add keyboard shortcut for Enter key
  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !loading && symbol.trim()) {
      fetchOHLCPrediction()
    }
  }

  const fetchOHLCPrediction = async () => {
    if (!symbol.trim()) {
      setError('Please provide a symbol')
      return
    }

    setLoading(true)
    setError('')

    try {
      const response = await fetch('http://localhost:8000/predict-ohlc', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          symbol: symbol.trim().toUpperCase(),
          interval: interval,
          num_candles: numCandles
        })
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Failed to get OHLC prediction')
      }

      const data = await response.json()
      setPrediction(data)
    } catch (err: any) {
      setError(err.message)
      console.error('OHLC prediction error:', err)
    } finally {
      setLoading(false)
    }
  }

  const formatPrice = (price: number) => {
    if (symbol.includes('=X')) {
      // Forex - show more decimal places
      return price.toLocaleString(undefined, { minimumFractionDigits: 4, maximumFractionDigits: 6 })
    } else if (symbol.includes('-USD')) {
      // Crypto - show appropriate decimal places
      return price.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 6 })
    } else {
      // Stocks - show 2 decimal places
      return price.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })
    }
  }

  const getCandleColor = (candle: OHLCCandle) => {
    return candle.close > candle.open ? 'text-green-400' : 'text-red-400'
  }

  const getPatternColor = (pattern: string) => {
    const bullishPatterns = ['Hammer', 'Marubozu']
    const bearishPatterns = ['Shooting Star', 'Hanging Man', 'Inverted Hammer']
    
    if (bullishPatterns.some(p => pattern.includes(p))) return 'text-green-400'
    if (bearishPatterns.some(p => pattern.includes(p))) return 'text-red-400'
    return 'text-blue-400'
  }

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.8) return 'text-green-400'
    if (confidence >= 0.6) return 'text-yellow-400'
    return 'text-red-400'
  }

  return (
    <div className="glass-card p-6">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-gradient-to-r from-purple-500/20 to-pink-500/20 rounded-lg">
            <BarChart3 className="w-6 h-6 text-purple-400" />
          </div>
          <div>
            <h3 className="text-xl font-bold text-white">OHLC Candle Predictor</h3>
            <p className="text-white/60 text-sm">
              {symbol ? `Predict next ${numCandles} candles for ${symbol}` : 'Enter a symbol to start predicting'}
            </p>
          </div>
        </div>
      </div>

      {/* Input Controls */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
        {/* Symbol Input */}
        <div className="flex flex-col relative">
          <label className="text-white/80 text-xs mb-1 font-medium">Symbol</label>
          <div className="relative">
            <input
              type="text"
              value={symbol}
              onChange={(e) => setSymbol(e.target.value.toUpperCase())}
              onKeyPress={handleKeyPress}
              placeholder="e.g., AAPL, TSLA"
              className="w-full px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm focus:ring-2 focus:ring-purple-500/50 focus:border-purple-500/50 outline-none transition-all duration-200 placeholder-white/40"
              disabled={loading}
            />
            {/* Quick Symbol Buttons */}
            <div className="absolute top-full left-0 right-0 mt-1 flex flex-wrap gap-1 z-10">
              <div className="w-full text-xs text-white/60 mb-1">Popular Stocks:</div>
              {['AAPL', 'TSLA', 'MSFT', 'GOOGL', 'AMZN', 'NVDA'].map(quickSymbol => (
                <button
                  key={quickSymbol}
                  onClick={() => setSymbol(quickSymbol)}
                  className="px-2 py-1 text-xs bg-white/10 hover:bg-white/20 text-white/80 hover:text-white rounded border border-white/20 transition-all duration-200"
                  disabled={loading}
                >
                  {quickSymbol}
                </button>
              ))}
              <div className="w-full text-xs text-white/60 mb-1 mt-2">Crypto:</div>
              {['BTC-USD', 'ETH-USD', 'ADA-USD'].map(quickSymbol => (
                <button
                  key={quickSymbol}
                  onClick={() => setSymbol(quickSymbol)}
                  className="px-2 py-1 text-xs bg-white/10 hover:bg-white/20 text-white/80 hover:text-white rounded border border-white/20 transition-all duration-200"
                  disabled={loading}
                >
                  {quickSymbol}
                </button>
              ))}
              <div className="w-full text-xs text-white/60 mb-1 mt-2">Forex:</div>
              {['EURUSD=X', 'GBPUSD=X', 'USDJPY=X'].map(quickSymbol => (
                <button
                  key={quickSymbol}
                  onClick={() => setSymbol(quickSymbol)}
                  className="px-2 py-1 text-xs bg-white/10 hover:bg-white/20 text-white/80 hover:text-white rounded border border-white/20 transition-all duration-200"
                  disabled={loading}
                >
                  {quickSymbol}
                </button>
              ))}
            </div>
          </div>
          <div className="text-xs text-white/50 mt-1">
            Supports: Stocks, Crypto (-USD), Forex (=X), Indian (.NS)
          </div>
        </div>

        {/* Timeframe Selector */}
        <div className="flex flex-col">
          <label className="text-white/80 text-xs mb-1 font-medium">Timeframe</label>
          <select
            value={interval}
            onChange={(e) => setInterval(e.target.value)}
            className="px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm focus:ring-2 focus:ring-purple-500/50 focus:border-purple-500/50 outline-none transition-all duration-200"
            disabled={loading}
          >
            <option value="5m" className="bg-gray-800 text-white">5 Minutes</option>
            <option value="15m" className="bg-gray-800 text-white">15 Minutes</option>
            <option value="1h" className="bg-gray-800 text-white">1 Hour</option>
            <option value="1d" className="bg-gray-800 text-white">1 Day</option>
            <option value="1wk" className="bg-gray-800 text-white">1 Week</option>
          </select>
        </div>

        {/* Number of Candles Selector */}
        <div className="flex flex-col">
          <label className="text-white/80 text-xs mb-1 font-medium">Candles</label>
          <select
            value={numCandles}
            onChange={(e) => setNumCandles(Number(e.target.value))}
            className="px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm focus:ring-2 focus:ring-purple-500/50 focus:border-purple-500/50 outline-none transition-all duration-200"
            disabled={loading}
          >
            {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(num => (
              <option key={num} value={num} className="bg-gray-800 text-white">
                {num} Candle{num > 1 ? 's' : ''}
              </option>
            ))}
          </select>
        </div>
        
        {/* Predict Button */}
        <div className="flex flex-col">
          <label className="text-white/80 text-xs mb-1 font-medium">Action</label>
          <div className="flex space-x-2">
            <button
              onClick={fetchOHLCPrediction}
              disabled={loading || !symbol.trim()}
              className="flex-1 px-4 py-2 bg-gradient-to-r from-purple-600 to-pink-600 text-white rounded-lg hover:from-purple-700 hover:to-pink-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200 text-sm font-medium flex items-center justify-center space-x-2"
            >
              {loading ? (
                <>
                  <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin"></div>
                  <span>Predicting...</span>
                </>
              ) : (
                <>
                  <Target className="w-4 h-4" />
                  <span>Predict</span>
                </>
              )}
            </button>
            <button
              onClick={() => {
                setSymbol('AAPL')
                setInterval('1d')
                setNumCandles(5)
                setPrediction(null)
                setError('')
              }}
              disabled={loading}
              className="px-3 py-2 bg-white/10 hover:bg-white/20 text-white/80 hover:text-white rounded-lg transition-all duration-200 text-sm"
              title="Reset to defaults"
            >
              ↻
            </button>
          </div>
        </div>
      </div>

      {/* Error Message */}
      {error && (
        <div className="mb-4 p-3 bg-red-500/20 border border-red-500/30 text-red-300 rounded-lg backdrop-blur-sm">
          <div className="flex items-center space-x-2">
            <div className="w-2 h-2 bg-red-400 rounded-full"></div>
            <span className="text-sm">{error}</span>
          </div>
        </div>
      )}

      {/* Loading State */}
      {loading && (
        <div className="flex items-center justify-center py-12">
          <div className="text-center">
            <div className="w-8 h-8 border-2 border-purple-400 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
            <p className="text-white/60">Training models and predicting candles...</p>
          </div>
        </div>
      )}

      {/* Prediction Results */}
      {prediction && !loading && (
        <div className="space-y-6">
          {/* Test Response Display */}
          {prediction.message && (
            <div className="glass-card-dark p-4 text-center">
              <div className="text-lg font-semibold text-green-400 mb-2">
                {prediction.message}
              </div>
              <div className="text-sm text-white/60">
                Testing OHLC prediction for {prediction.symbol} ({prediction.interval})
              </div>
            </div>
          )}

          {/* Test Predictions Chart */}
          {prediction.test_predictions && (
            <div className="mb-6">
              <CandlestickChart
                data={prediction.test_predictions.open?.map((_, index) => ({
                  open: prediction.test_predictions!.open[index],
                  high: prediction.test_predictions!.high[index],
                  low: prediction.test_predictions!.low[index],
                  close: prediction.test_predictions!.close[index],
                  label: `Pred ${index + 1}`
                })) || []}
                title="Predicted Candles (Test Data)"
                width={800}
                height={400}
              />
            </div>
          )}

          {/* Full Predictions Chart */}
          {prediction.predictions && (
            <div className="mb-6">
              <CandlestickChart
                data={prediction.predictions.open?.map((_, index) => ({
                  open: prediction.predictions!.open[index],
                  high: prediction.predictions!.high[index],
                  low: prediction.predictions!.low[index],
                  close: prediction.predictions!.close[index],
                  label: `Candle ${index + 1}`
                })) || []}
                currentPrice={prediction.current_price}
                title="OHLC Predictions"
                width={800}
                height={400}
              />
            </div>
          )}

          {/* Test Predictions Table */}
          {prediction.test_predictions && (
            <div className="glass-card-dark p-4">
              <h4 className="text-lg font-semibold text-white mb-4">Test Predictions</h4>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-white/10">
                      <th className="text-left p-3 text-white/80 font-medium">Candle</th>
                      <th className="text-right p-3 text-white/80 font-medium">Open</th>
                      <th className="text-right p-3 text-white/80 font-medium">High</th>
                      <th className="text-right p-3 text-white/80 font-medium">Low</th>
                      <th className="text-right p-3 text-white/80 font-medium">Close</th>
                      <th className="text-center p-3 text-white/80 font-medium">Type</th>
                    </tr>
                  </thead>
                  <tbody>
                    {prediction.test_predictions.open?.map((_, index) => {
                      const candle = {
                        open: prediction.test_predictions!.open[index],
                        high: prediction.test_predictions!.high[index],
                        low: prediction.test_predictions!.low[index],
                        close: prediction.test_predictions!.close[index]
                      }
                      const isBullish = candle.close > candle.open
                      
                      return (
                        <tr key={index} className="border-b border-white/5 hover:bg-white/5 transition-colors">
                          <td className="p-3">
                            <div className="flex items-center space-x-2">
                              <span className="text-white font-medium">#{index + 1}</span>
                              <span className={`text-xs px-2 py-1 rounded ${isBullish ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'}`}>
                                {isBullish ? 'Bullish' : 'Bearish'}
                              </span>
                            </div>
                          </td>
                          <td className="p-3 text-right text-white font-mono">{formatPrice(candle.open)}</td>
                          <td className="p-3 text-right text-green-400 font-mono">{formatPrice(candle.high)}</td>
                          <td className="p-3 text-right text-red-400 font-mono">{formatPrice(candle.low)}</td>
                          <td className={`p-3 text-right font-mono ${getCandleColor(candle)}`}>{formatPrice(candle.close)}</td>
                          <td className="p-3 text-center">
                            <span className="text-xs px-2 py-1 rounded bg-blue-500/20 text-blue-400">
                              Test Data
                            </span>
                          </td>
                        </tr>
                      )
                    }) || []}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* Full Prediction Results (when available) */}
          {prediction.prediction_summary && (
            <>
              {/* Summary */}
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <div className="glass-card-dark p-4 text-center">
                  <div className="flex items-center justify-center mb-2">
                    {prediction.prediction_summary.trend_direction === 'UP' ? (
                      <TrendingUp className="w-5 h-5 text-green-400" />
                    ) : (
                      <TrendingDown className="w-5 h-5 text-red-400" />
                    )}
                  </div>
                  <div className={`text-lg font-bold ${prediction.prediction_summary.trend_direction === 'UP' ? 'text-green-400' : 'text-red-400'}`}>
                    {prediction.prediction_summary.trend_direction}
                  </div>
                  <div className="text-xs text-white/60">Trend Direction</div>
                </div>
                
                <div className="glass-card-dark p-4 text-center">
                  <div className="flex items-center justify-center mb-2">
                    <Target className="w-5 h-5 text-blue-400" />
                  </div>
                  <div className="text-lg font-bold text-blue-400">
                    {prediction.prediction_summary.total_change_pct > 0 ? '+' : ''}{prediction.prediction_summary.total_change_pct.toFixed(2)}%
                  </div>
                  <div className="text-xs text-white/60">Total Change</div>
                </div>
                
                <div className="glass-card-dark p-4 text-center">
                  <div className="flex items-center justify-center mb-2">
                    <Clock className="w-5 h-5 text-purple-400" />
                  </div>
                  <div className={`text-lg font-bold ${getConfidenceColor(prediction.prediction_summary.avg_confidence)}`}>
                    {(prediction.prediction_summary.avg_confidence * 100).toFixed(0)}%
                  </div>
                  <div className="text-xs text-white/60">Avg Confidence</div>
                </div>
                
                <div className="glass-card-dark p-4 text-center">
                  <div className="text-lg font-bold text-white">
                    {prediction.current_price ? formatPrice(prediction.current_price) : 'N/A'}
                  </div>
                  <div className="text-xs text-white/60">Current Price</div>
                </div>
              </div>

              {/* OHLC Predictions Table */}
              <div className="glass-card-dark p-4">
                <h4 className="text-lg font-semibold text-white mb-4">Predicted Candles</h4>
                <div className="overflow-x-auto">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="border-b border-white/10">
                        <th className="text-left p-3 text-white/80 font-medium">Candle</th>
                        <th className="text-right p-3 text-white/80 font-medium">Open</th>
                        <th className="text-right p-3 text-white/80 font-medium">High</th>
                        <th className="text-right p-3 text-white/80 font-medium">Low</th>
                        <th className="text-right p-3 text-white/80 font-medium">Close</th>
                        <th className="text-center p-3 text-white/80 font-medium">Change %</th>
                        <th className="text-center p-3 text-white/80 font-medium">Pattern</th>
                      </tr>
                    </thead>
                    <tbody>
                      {prediction.predictions?.open?.map((_, index) => {
                        const candle = {
                          open: prediction.predictions!.open[index],
                          high: prediction.predictions!.high[index],
                          low: prediction.predictions!.low[index],
                          close: prediction.predictions!.close[index]
                        }
                        const analysis = prediction.candle_analysis?.[index]
                        
                        return (
                          <tr key={index} className="border-b border-white/5 hover:bg-white/5 transition-colors">
                            <td className="p-3">
                              <div className="flex items-center space-x-2">
                                <span className="text-white font-medium">#{index + 1}</span>
                                <span className={`text-xs px-2 py-1 rounded ${analysis?.type === 'Bullish' ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'}`}>
                                  {analysis?.type || 'Unknown'}
                                </span>
                              </div>
                            </td>
                            <td className="p-3 text-right text-white font-mono">{formatPrice(candle.open)}</td>
                            <td className="p-3 text-right text-green-400 font-mono">{formatPrice(candle.high)}</td>
                            <td className="p-3 text-right text-red-400 font-mono">{formatPrice(candle.low)}</td>
                            <td className={`p-3 text-right font-mono ${getCandleColor(candle)}`}>{formatPrice(candle.close)}</td>
                            <td className="p-3 text-center">
                              <span className={`font-medium ${(prediction.predicted_changes_pct?.[index] || 0) >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                                {(prediction.predicted_changes_pct?.[index] || 0) >= 0 ? '+' : ''}{(prediction.predicted_changes_pct?.[index] || 0).toFixed(2)}%
                              </span>
                            </td>
                            <td className="p-3 text-center">
                              <span className={`text-xs px-2 py-1 rounded ${getPatternColor(analysis?.pattern || 'Normal')} bg-white/10`}>
                                {analysis?.pattern || 'Normal'}
                              </span>
                            </td>
                          </tr>
                        )
                      }) || []}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* Confidence Scores */}
              <div className="glass-card-dark p-4">
                <h4 className="text-lg font-semibold text-white mb-4">Model Confidence</h4>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  {prediction.confidence_scores && Object.entries(prediction.confidence_scores).map(([ohlc, confidence]) => (
                    <div key={ohlc} className="text-center">
                      <div className={`text-2xl font-bold ${getConfidenceColor(confidence)}`}>
                        {(confidence * 100).toFixed(0)}%
                      </div>
                      <div className="text-xs text-white/60 uppercase">{ohlc}</div>
                      <div className="w-full bg-white/10 rounded-full h-2 mt-2">
                        <div 
                          className={`h-2 rounded-full transition-all duration-300 ${
                            confidence >= 0.8 ? 'bg-green-400' : 
                            confidence >= 0.6 ? 'bg-yellow-400' : 'bg-red-400'
                          }`}
                          style={{ width: `${confidence * 100}%` }}
                        ></div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}

          {/* Processing Info */}
          <div className="text-xs text-white/40 text-center">
            {prediction.processing_time_seconds && `Processed in ${prediction.processing_time_seconds}s • `}
            {prediction.interval} interval • {prediction.num_candles || prediction.num_candles_requested} candles
          </div>
        </div>
      )}

      {/* No Data State */}
      {!prediction && !loading && !error && (
        <div className="flex flex-col items-center justify-center py-12 text-center">
          <div className="text-4xl mb-4">📊</div>
          <h3 className="text-lg font-medium text-white mb-2">OHLC Candle Prediction</h3>
          <p className="text-white/60 text-sm mb-4">
            Predict the next {numCandles} candles' Open, High, Low, and Close prices using advanced ML models
          </p>
          <p className="text-white/40 text-xs">
            Select number of candles and click "Predict OHLC" to start
          </p>
        </div>
      )}
    </div>
  )
}