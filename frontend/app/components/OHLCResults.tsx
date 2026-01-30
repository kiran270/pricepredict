'use client'

import { TrendingUp, TrendingDown, BarChart3, Clock, Target, Activity } from 'lucide-react'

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
  symbol?: string
  interval?: string
  num_candles_requested?: number
  processing_time_seconds?: number
  method?: string
}

interface OHLCResultsProps {
  data: OHLCPrediction | null
  loading: boolean
  compact?: boolean
}

export default function OHLCResults({ data, loading, compact = false }: OHLCResultsProps) {
  if (loading) {
    return (
      <div className="glass-card holographic-border flex-1 flex items-center justify-center">
        <div className="text-center">
          <div className="relative mb-3">
            <div className="text-4xl sm:text-6xl mb-2 floating-animation">🕯️</div>
            <div className="absolute inset-0 bg-gradient-to-r from-purple-600/20 to-pink-600/20 blur-xl rounded-full"></div>
          </div>
          <h3 className="text-lg sm:text-xl font-bold text-white mb-1">Analyzing Candles</h3>
          <p className="text-white/60 text-sm">Generating OHLC predictions...</p>
          <div className="mt-2 flex justify-center space-x-1">
            <div className="w-1.5 h-1.5 bg-purple-400 rounded-full animate-bounce"></div>
            <div className="w-1.5 h-1.5 bg-pink-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
            <div className="w-1.5 h-1.5 bg-cyan-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
          </div>
        </div>
      </div>
    )
  }

  if (!data || data.status !== 'success') {
    return (
      <div className="glass-card holographic-border flex-1 flex items-center justify-center">
        <div className="text-center text-white/70">
          <div className="text-2xl mb-2">🕯️</div>
          <p className="text-sm">OHLC results will appear here</p>
        </div>
      </div>
    )
  }

  const formatPrice = (price: number, symbol?: string) => {
    if (symbol?.includes('=X')) {
      // Forex - show more decimal places
      return price.toLocaleString(undefined, { minimumFractionDigits: 4, maximumFractionDigits: 6 })
    } else if (symbol?.includes('-USD')) {
      // Crypto - show appropriate decimal places
      return price.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 6 })
    } else {
      // Stocks - show 2 decimal places
      return price.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })
    }
  }

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.8) return 'text-green-400'
    if (confidence >= 0.6) return 'text-yellow-400'
    return 'text-red-400'
  }

  const getPatternColor = (pattern: string) => {
    const bullishPatterns = ['Hammer', 'Marubozu']
    const bearishPatterns = ['Shooting Star', 'Hanging Man', 'Inverted Hammer']
    
    if (bullishPatterns.some(p => pattern.includes(p))) return 'text-green-400'
    if (bearishPatterns.some(p => pattern.includes(p))) return 'text-red-400'
    return 'text-blue-400'
  }

  const getTrendIcon = (direction: string) => {
    return direction === 'UP' ? (
      <TrendingUp className="w-4 h-4 text-green-400" />
    ) : (
      <TrendingDown className="w-4 h-4 text-red-400" />
    )
  }

  return (
    <div className="glass-card holographic-border flex-1 flex flex-col overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center space-x-2">
          <div className="p-1.5 bg-gradient-to-r from-purple-500/20 to-pink-500/20 rounded-lg">
            <BarChart3 className="w-5 h-5 text-purple-400" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-white">OHLC Prediction</h3>
            <p className="text-white/60 text-xs">
              {data.symbol} • {data.interval} • {data.num_candles_requested} candles
            </p>
          </div>
        </div>
        
        {data.prediction_summary && (
          <div className="flex items-center space-x-2">
            {getTrendIcon(data.prediction_summary.trend_direction)}
            <span className={`text-sm font-medium ${
              data.prediction_summary.trend_direction === 'UP' ? 'text-green-400' : 'text-red-400'
            }`}>
              {data.prediction_summary.total_change_pct > 0 ? '+' : ''}{data.prediction_summary.total_change_pct.toFixed(2)}%
            </span>
          </div>
        )}
      </div>

      {/* Current Price & Summary */}
      {data.current_price && data.prediction_summary && (
        <div className="grid grid-cols-2 gap-3 mb-4">
          <div className="glass-card-dark p-3 rounded-lg">
            <div className="flex items-center space-x-2 mb-1">
              <Target className="w-4 h-4 text-blue-400" />
              <span className="text-white/80 text-xs font-medium">Current Price</span>
            </div>
            <div className="text-white font-bold text-lg">
              {formatPrice(data.current_price, data.symbol)}
            </div>
          </div>
          
          <div className="glass-card-dark p-3 rounded-lg">
            <div className="flex items-center space-x-2 mb-1">
              <Activity className="w-4 h-4 text-purple-400" />
              <span className="text-white/80 text-xs font-medium">Avg Confidence</span>
            </div>
            <div className={`font-bold text-lg ${getConfidenceColor(data.prediction_summary.avg_confidence)}`}>
              {(data.prediction_summary.avg_confidence * 100).toFixed(0)}%
            </div>
          </div>
        </div>
      )}

      {/* Confidence Scores */}
      {data.confidence_scores && (
        <div className="mb-4">
          <h4 className="text-white/80 text-sm font-medium mb-2">Confidence Levels</h4>
          <div className="grid grid-cols-2 gap-2">
            {Object.entries(data.confidence_scores).map(([key, confidence]) => (
              <div key={key} className="glass-card-dark p-2 rounded">
                <div className="flex justify-between items-center mb-1">
                  <span className="text-white/70 text-xs uppercase">{key}</span>
                  <span className={`text-xs font-medium ${getConfidenceColor(confidence)}`}>
                    {(confidence * 100).toFixed(0)}%
                  </span>
                </div>
                <div className="w-full bg-white/10 rounded-full h-1.5">
                  <div 
                    className={`h-1.5 rounded-full transition-all duration-500 ${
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
      )}

      {/* Predicted Candles */}
      {data.predictions && data.candle_analysis && (
        <div className="flex-1 overflow-y-auto">
          <h4 className="text-white/80 text-sm font-medium mb-2">Predicted Candles</h4>
          <div className="space-y-2">
            {data.candle_analysis.map((candle, index) => (
              <div key={index} className="glass-card-dark p-3 rounded-lg">
                <div className="flex justify-between items-start mb-2">
                  <div className="flex items-center space-x-2">
                    <span className="text-white font-medium text-sm">
                      Candle {candle.candle_number}
                    </span>
                    <span className={`text-xs px-2 py-1 rounded ${
                      candle.type === 'Bullish' ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'
                    }`}>
                      {candle.type}
                    </span>
                    <span className={`text-xs px-2 py-1 rounded ${getPatternColor(candle.pattern)} bg-white/10`}>
                      {candle.pattern}
                    </span>
                  </div>
                  <span className={`text-xs font-medium ${
                    candle.change_from_current_pct > 0 ? 'text-green-400' : 'text-red-400'
                  }`}>
                    {candle.change_from_current_pct > 0 ? '+' : ''}{candle.change_from_current_pct}%
                  </span>
                </div>
                
                {/* OHLC Values */}
                <div className="grid grid-cols-4 gap-2 text-xs">
                  <div>
                    <span className="text-white/60">O:</span>
                    <span className="text-white ml-1">
                      {data.predictions && formatPrice(data.predictions.open[index], data.symbol)}
                    </span>
                  </div>
                  <div>
                    <span className="text-white/60">H:</span>
                    <span className="text-green-400 ml-1">
                      {data.predictions && formatPrice(data.predictions.high[index], data.symbol)}
                    </span>
                  </div>
                  <div>
                    <span className="text-white/60">L:</span>
                    <span className="text-red-400 ml-1">
                      {data.predictions && formatPrice(data.predictions.low[index], data.symbol)}
                    </span>
                  </div>
                  <div>
                    <span className="text-white/60">C:</span>
                    <span className="text-white ml-1">
                      {data.predictions && formatPrice(data.predictions.close[index], data.symbol)}
                    </span>
                  </div>
                </div>
                
                {/* Candle Characteristics */}
                <div className="mt-2 flex justify-between text-xs text-white/60">
                  <span>Body: {candle.body_size_pct}%</span>
                  <span>Range: {candle.range_pct}%</span>
                  <span>Upper: {candle.upper_shadow_pct}%</span>
                  <span>Lower: {candle.lower_shadow_pct}%</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Footer Info */}
      {data.processing_time_seconds && (
        <div className="mt-4 pt-3 border-t border-white/10">
          <div className="flex justify-between items-center text-xs text-white/60">
            <span>Method: {data.method || 'Statistical Analysis'}</span>
            <span>Processed in {data.processing_time_seconds}s</span>
          </div>
        </div>
      )}
    </div>
  )
}