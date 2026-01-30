'use client'

import CandlestickChart from './CandlestickChart'

interface OHLCPrediction {
  status: string
  predictions?: {
    open: number[]
    high: number[]
    low: number[]
    close: number[]
  }
  current_price?: number
  symbol?: string
  interval?: string
  num_candles_requested?: number
  last_candle_timestamp?: string
}

interface OHLCChartProps {
  data: OHLCPrediction
}

export default function OHLCChart({ data }: OHLCChartProps) {
  if (!data || data.status !== 'success' || !data.predictions) {
    return (
      <div className="glass-card flex-1 flex items-center justify-center holographic-border">
        <div className="text-center">
          <div className="relative mb-3">
            <div className="text-4xl sm:text-6xl mb-2 floating-animation">🕯️</div>
            <div className="absolute inset-0 bg-gradient-to-r from-purple-600/20 to-pink-600/20 blur-xl rounded-full"></div>
          </div>
          <h3 className="text-lg sm:text-xl font-bold text-white mb-1">OHLC Chart Ready</h3>
          <p className="text-white/60 text-sm">Generate predictions to view candlestick chart</p>
          <div className="mt-2 flex justify-center space-x-1">
            <div className="w-1.5 h-1.5 bg-purple-400 rounded-full animate-bounce"></div>
            <div className="w-1.5 h-1.5 bg-pink-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
            <div className="w-1.5 h-1.5 bg-cyan-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
          </div>
        </div>
      </div>
    )
  }

  // Convert OHLC prediction data to CandlestickChart format with realistic timestamps
  const chartData = []
  const numCandles = data.predictions.open.length

  // Generate future timestamps based on interval with market-aware logic
  const generateFutureTimestamp = (index: number, interval: string, lastCandleTimestamp?: string) => {
    // Use last candle timestamp as base, fallback to current time
    const baseTime = lastCandleTimestamp ? new Date(lastCandleTimestamp) : new Date()
    let futureDate = new Date(baseTime)

    switch (interval) {
      case '5m':
        // Add 5 minutes per candle
        futureDate.setMinutes(baseTime.getMinutes() + (index + 1) * 5)
        return futureDate.toLocaleTimeString('en-US', { 
          hour: '2-digit', 
          minute: '2-digit',
          hour12: false 
        })
      
      case '15m':
        // Add 15 minutes per candle
        futureDate.setMinutes(baseTime.getMinutes() + (index + 1) * 15)
        return futureDate.toLocaleTimeString('en-US', { 
          hour: '2-digit', 
          minute: '2-digit',
          hour12: false 
        })
      
      case '1h':
        // Add 1 hour per candle
        futureDate.setHours(baseTime.getHours() + (index + 1))
        return futureDate.toLocaleTimeString('en-US', { 
          hour: '2-digit', 
          minute: '2-digit',
          hour12: false 
        })
      
      case '1d':
        // Add 1 day per candle, skip weekends for stocks
        let daysToAdd = index + 1
        futureDate.setDate(baseTime.getDate() + daysToAdd)
        
        // Skip weekends for stock symbols (not crypto or forex)
        if (data.symbol && !data.symbol.includes('-USD') && !data.symbol.includes('=X')) {
          while (futureDate.getDay() === 0 || futureDate.getDay() === 6) {
            futureDate.setDate(futureDate.getDate() + 1)
          }
        }
        
        return futureDate.toLocaleDateString('en-US', { 
          weekday: 'short',
          month: 'short', 
          day: 'numeric' 
        })
      
      case '1wk':
        // Add 1 week per candle
        futureDate.setDate(baseTime.getDate() + (index + 1) * 7)
        return futureDate.toLocaleDateString('en-US', { 
          month: 'short', 
          day: 'numeric' 
        })
      
      default:
        // Default to daily
        futureDate.setDate(baseTime.getDate() + (index + 1))
        return futureDate.toLocaleDateString('en-US', { 
          month: 'short', 
          day: 'numeric' 
        })
    }
  }

  for (let i = 0; i < numCandles; i++) {
    chartData.push({
      open: data.predictions.open[i],
      high: data.predictions.high[i],
      low: data.predictions.low[i],
      close: data.predictions.close[i],
      label: generateFutureTimestamp(i, data.interval || '1d', data.last_candle_timestamp)
    })
  }

  const title = `${data.symbol || 'OHLC'} Predictions - ${data.interval || '1d'} (${numCandles} candles)`

  return (
    <div className="glass-card flex-1 flex flex-col overflow-hidden holographic-border">
      <CandlestickChart 
        data={chartData}
        currentPrice={data.current_price}
        title={title}
      />
    </div>
  )
}