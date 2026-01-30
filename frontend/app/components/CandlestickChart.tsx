'use client'

import { useMemo, useRef, useEffect, useState } from 'react'

interface CandleData {
  open: number
  high: number
  low: number
  close: number
  label?: string
}

interface CandlestickChartProps {
  data: CandleData[]
  currentPrice?: number
  title?: string
}

export default function CandlestickChart({ 
  data, 
  currentPrice,
  title = "OHLC Predictions"
}: CandlestickChartProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const [dimensions, setDimensions] = useState({ width: 800, height: 400 })

  // Update dimensions when container size changes
  useEffect(() => {
    const updateDimensions = () => {
      if (containerRef.current) {
        const { width, height } = containerRef.current.getBoundingClientRect()
        setDimensions({ 
          width: Math.max(400, width - 32), // Account for padding, minimum 400px
          height: Math.max(300, height - 120) // Account for title and legend, minimum 300px
        })
      }
    }

    updateDimensions()
    window.addEventListener('resize', updateDimensions)
    
    // Use ResizeObserver for more accurate container size tracking
    const resizeObserver = new ResizeObserver(updateDimensions)
    if (containerRef.current) {
      resizeObserver.observe(containerRef.current)
    }

    return () => {
      window.removeEventListener('resize', updateDimensions)
      resizeObserver.disconnect()
    }
  }, [])
  
  const chartData = useMemo(() => {
    if (!data || data.length === 0) return null

    const { width, height } = dimensions

    // Calculate price range
    const allPrices = data.flatMap(d => [d.open, d.high, d.low, d.close])
    if (currentPrice) allPrices.push(currentPrice)
    
    const minPrice = Math.min(...allPrices)
    const maxPrice = Math.max(...allPrices)
    const priceRange = maxPrice - minPrice
    const padding = priceRange * 0.1 // 10% padding
    
    const chartMinPrice = minPrice - padding
    const chartMaxPrice = maxPrice + padding
    const chartPriceRange = chartMaxPrice - chartMinPrice

    // Chart dimensions - responsive margins
    const margin = { 
      top: 40, 
      right: Math.max(60, width * 0.08), 
      bottom: 60, 
      left: Math.max(80, width * 0.1) 
    }
    const chartWidth = width - margin.left - margin.right
    const chartHeight = height - margin.top - margin.bottom

    // Calculate candle positions - adjust based on number of candles
    const numCandles = data.length
    const availableWidth = chartWidth
    const maxCandleWidth = Math.min(80, availableWidth / numCandles * 0.7) // Max 80px, 70% of available space
    const minCandleWidth = 20 // Minimum candle width
    const candleWidth = Math.max(minCandleWidth, maxCandleWidth)
    const candleSpacing = availableWidth / numCandles

    // Scale prices to chart coordinates (flip Y axis)
    const scaleY = (price: number) => margin.top + chartHeight - ((price - chartMinPrice) / chartPriceRange) * chartHeight

    const candles = data.map((candle, index) => {
      const x = margin.left + candleSpacing * (index + 0.5) - candleWidth / 2
      
      const openY = scaleY(candle.open)
      const closeY = scaleY(candle.close)
      const highY = scaleY(candle.high)
      const lowY = scaleY(candle.low)
      
      const isBullish = candle.close > candle.open
      const bodyTop = Math.min(openY, closeY)
      const bodyHeight = Math.abs(closeY - openY)
      
      return {
        x,
        openY,
        closeY,
        highY,
        lowY,
        bodyTop,
        bodyHeight,
        isBullish,
        candleWidth,
        label: candle.label || `Candle ${index + 1}`,
        ...candle
      }
    })

    // Generate Y-axis labels
    const yAxisLabels = []
    const labelCount = Math.min(8, Math.floor(chartHeight / 40)) // Adjust based on height
    for (let i = 0; i <= labelCount; i++) {
      const price = chartMinPrice + (chartPriceRange * i / labelCount)
      const y = margin.top + chartHeight - (i / labelCount) * chartHeight
      yAxisLabels.push({ price, y })
    }

    // Current price line
    const currentPriceLine = currentPrice ? {
      y: scaleY(currentPrice),
      price: currentPrice
    } : null

    return {
      candles,
      yAxisLabels,
      currentPriceLine,
      chartWidth,
      chartHeight,
      margin,
      candleSpacing,
      minPrice: chartMinPrice,
      maxPrice: chartMaxPrice,
      width,
      height
    }
  }, [data, dimensions, currentPrice])

  if (!chartData) {
    return (
      <div ref={containerRef} className="flex items-center justify-center h-full w-full">
        <div className="text-center text-white/60">
          <div className="text-4xl mb-2">📊</div>
          <p>No candle data available</p>
        </div>
      </div>
    )
  }

  const formatPrice = (price: number) => {
    return price.toLocaleString(undefined, { 
      minimumFractionDigits: 2, 
      maximumFractionDigits: 4 
    })
  }

  return (
    <div ref={containerRef} className="w-full h-full flex flex-col">
      {/* Chart Title */}
      <div className="flex items-center justify-between mb-2 px-4 flex-shrink-0">
        <h3 className="text-lg font-semibold text-white">{title}</h3>
        <div className="flex items-center space-x-4 text-xs text-white/60">
          <div className="flex items-center space-x-2">
            <div className="w-3 h-3 bg-green-500 rounded"></div>
            <span>Bullish</span>
          </div>
          <div className="flex items-center space-x-2">
            <div className="w-3 h-3 bg-red-500 rounded"></div>
            <span>Bearish</span>
          </div>
          {chartData.currentPriceLine && (
            <div className="flex items-center space-x-2">
              <div className="w-3 h-1 bg-blue-400 rounded"></div>
              <span>Current Price</span>
            </div>
          )}
        </div>
      </div>

      {/* SVG Chart */}
      <div className="flex-1 bg-gradient-to-br from-black/40 to-gray-900/40 rounded-lg p-2">
        <svg 
          width="100%" 
          height="100%" 
          viewBox={`0 0 ${chartData.width} ${chartData.height}`}
          className="bg-black/20 rounded-lg border border-white/10"
          preserveAspectRatio="xMidYMid meet"
        >
          {/* Gradient Definitions */}
          <defs>
            <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
              <path d="M 40 0 L 0 0 0 40" fill="none" stroke="rgba(255,255,255,0.05)" strokeWidth="1"/>
            </pattern>
            <linearGradient id="bullishGradient" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stopColor="#10B981" stopOpacity="0.8"/>
              <stop offset="100%" stopColor="#059669" stopOpacity="0.9"/>
            </linearGradient>
            <linearGradient id="bearishGradient" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stopColor="#EF4444" stopOpacity="0.8"/>
              <stop offset="100%" stopColor="#DC2626" stopOpacity="0.9"/>
            </linearGradient>
          </defs>
          <rect width={chartData.width} height={chartData.height} fill="url(#grid)" />

          {/* Chart Background */}
          <rect
            x={chartData.margin.left}
            y={chartData.margin.top}
            width={chartData.chartWidth}
            height={chartData.chartHeight}
            fill="rgba(0,0,0,0.1)"
            rx="4"
          />

          {/* Y-axis */}
          <line 
            x1={chartData.margin.left} 
            y1={chartData.margin.top} 
            x2={chartData.margin.left} 
            y2={chartData.margin.top + chartData.chartHeight}
            stroke="rgba(255,255,255,0.4)" 
            strokeWidth="2"
          />

          {/* X-axis */}
          <line 
            x1={chartData.margin.left} 
            y1={chartData.margin.top + chartData.chartHeight} 
            x2={chartData.margin.left + chartData.chartWidth} 
            y2={chartData.margin.top + chartData.chartHeight}
            stroke="rgba(255,255,255,0.4)" 
            strokeWidth="2"
          />

          {/* Y-axis Labels */}
          {chartData.yAxisLabels.map((label, index) => (
            <g key={index}>
              <line
                x1={chartData.margin.left}
                y1={label.y}
                x2={chartData.margin.left + chartData.chartWidth}
                y2={label.y}
                stroke="rgba(255,255,255,0.08)"
                strokeWidth="1"
                strokeDasharray="2,2"
              />
              {/* Background for better text visibility */}
              <rect
                x={chartData.margin.left - 70}
                y={label.y - 8}
                width="60"
                height="16"
                fill="rgba(0,0,0,0.7)"
                rx="3"
              />
              <text
                x={chartData.margin.left - 8}
                y={label.y + 4}
                textAnchor="end"
                className="fill-white text-sm font-mono font-medium"
                style={{ fontSize: '12px' }}
              >
                {formatPrice(label.price)}
              </text>
            </g>
          ))}

          {/* Current Price Line */}
          {chartData.currentPriceLine && (
            <g>
              <line
                x1={chartData.margin.left}
                y1={chartData.currentPriceLine.y}
                x2={chartData.margin.left + chartData.chartWidth}
                y2={chartData.currentPriceLine.y}
                stroke="#60A5FA"
                strokeWidth="3"
                strokeDasharray="8,4"
                opacity="0.8"
              />
              <circle
                cx={chartData.margin.left + chartData.chartWidth}
                cy={chartData.currentPriceLine.y}
                r="4"
                fill="#60A5FA"
                className="animate-pulse"
              />
              {/* Background for current price label */}
              <rect
                x={chartData.margin.left + chartData.chartWidth + 8}
                y={chartData.currentPriceLine.y - 10}
                width="120"
                height="20"
                fill="rgba(96, 165, 250, 0.9)"
                rx="4"
              />
              <text
                x={chartData.margin.left + chartData.chartWidth + 15}
                y={chartData.currentPriceLine.y + 4}
                className="fill-white text-sm font-mono font-bold"
                style={{ fontSize: '12px' }}
              >
                Current: {formatPrice(chartData.currentPriceLine.price)}
              </text>
            </g>
          )}

          {/* Candlesticks */}
          {chartData.candles.map((candle, index) => (
            <g key={index} className="hover:opacity-80 transition-opacity duration-200">
              {/* High-Low Line (Wick) */}
              <line
                x1={candle.x + candle.candleWidth / 2}
                y1={candle.highY}
                x2={candle.x + candle.candleWidth / 2}
                y2={candle.lowY}
                stroke={candle.isBullish ? "#10B981" : "#EF4444"}
                strokeWidth="3"
                strokeLinecap="round"
              />

              {/* Candle Body */}
              <rect
                x={candle.x}
                y={candle.bodyTop}
                width={candle.candleWidth}
                height={Math.max(candle.bodyHeight, 3)} // Minimum height for doji candles
                fill={candle.isBullish ? "url(#bullishGradient)" : "url(#bearishGradient)"}
                stroke={candle.isBullish ? "#059669" : "#DC2626"}
                strokeWidth="2"
                rx="3"
                className="drop-shadow-lg"
              />

              {/* High/Low Price Markers */}
              <circle
                cx={candle.x + candle.candleWidth / 2}
                cy={candle.highY}
                r="2"
                fill="#F59E0B"
                className="opacity-70"
              />
              <circle
                cx={candle.x + candle.candleWidth / 2}
                cy={candle.lowY}
                r="2"
                fill="#8B5CF6"
                className="opacity-70"
              />

              {/* X-axis Labels */}
              <rect
                x={candle.x + candle.candleWidth / 2 - 25}
                y={chartData.margin.top + chartData.chartHeight + 8}
                width="50"
                height="16"
                fill="rgba(0,0,0,0.7)"
                rx="3"
              />
              <text
                x={candle.x + candle.candleWidth / 2}
                y={chartData.margin.top + chartData.chartHeight + 20}
                textAnchor="middle"
                className="fill-white text-sm font-medium"
                style={{ fontSize: '11px' }}
              >
                {candle.label}
              </text>

              {/* Hover Tooltip */}
              <g className="opacity-0 hover:opacity-100 transition-opacity duration-200 pointer-events-none">
                <rect
                  x={candle.x - 15}
                  y={candle.highY - 60}
                  width={candle.candleWidth + 30}
                  height="50"
                  fill="rgba(0,0,0,0.9)"
                  stroke="rgba(255,255,255,0.2)"
                  strokeWidth="1"
                  rx="6"
                />
                <text
                  x={candle.x + candle.candleWidth / 2}
                  y={candle.highY - 40}
                  textAnchor="middle"
                  className="fill-white text-xs font-mono"
                >
                  H: {formatPrice(candle.high)}
                </text>
                <text
                  x={candle.x + candle.candleWidth / 2}
                  y={candle.highY - 25}
                  textAnchor="middle"
                  className="fill-white text-xs font-mono"
                >
                  L: {formatPrice(candle.low)}
                </text>
              </g>
            </g>
          ))}

          {/* Chart Border */}
          <rect
            x={chartData.margin.left}
            y={chartData.margin.top}
            width={chartData.chartWidth}
            height={chartData.chartHeight}
            fill="none"
            stroke="rgba(255,255,255,0.3)"
            strokeWidth="2"
            rx="6"
          />
        </svg>
      </div>
    </div>
  )
}