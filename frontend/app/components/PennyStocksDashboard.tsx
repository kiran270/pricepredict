'use client'

import { useState, useEffect } from 'react'

interface PennyStock {
  symbol: string
  technical_score: number
  scenario: string
  direction: string
  current_price: number
  last_candle_close: number
  conservative_price: number
  conservative_probability: number
  target_change_pct: number
  momentum_indicator: string
  price_movement_pct: number
}

// Remove duplicates and create unique penny stocks list
const PENNY_STOCKS_SYMBOLS = Array.from(new Set([
  // Penny Stocks - Small cap stocks typically under ₹50
  'SUZLON.NS', 'RPOWER.NS', 'YESBANK.NS', 'IDEA.NS', 'JETAIRWAYS.NS',
  'JPASSOCIAT.NS', 'SPICEJET.NS', 'PCJEWELLER.NS', 'RCOM.NS', 'DHFL.NS',
  'JAIPRAKASH.NS', 'JMFINANCIL.NS', 'JPPOWER.NS', 'RNAVAL.NS', 'GTLINFRA.NS',
  'RELINFRA.NS', 'ADANIPOWER.NS', 'GMRINFRA.NS', 'IBREALEST.NS', 'UNITECH.NS',
  'PUNJABTRAC.NS', 'WOCKPHARMA.NS', 'DISHTV.NS', 'HATHWAY.NS', 'SITI.NS',
  'DENNETWORKS.NS', 'NETWORK18.NS', 'TV18BRDCST.NS', 'EDELWEISS.NS', 'DHANLAXMI.NS',
  'LAKSHVILAS.NS', 'TMBANK.NS', 'KTKBANK.NS', 'NKIND.NS', 'ORIENTREF.NS',
  'ORIENTPPR.NS', 'ORIENTELEC.NS', 'ORISSAMINE.NS', 'MOIL.NS', 'SAIL.NS',
  'NMDC.NS', 'COALINDIA.NS', 'ONGC.NS', 'GAIL.NS', 'IOC.NS',
  'BPCL.NS', 'HPCL.NS', 'MRPL.NS', 'CHENNPETRO.NS', 'MANGCHEFER.NS',
  
  // Additional Penny Stocks (duplicates will be automatically removed)
  'RUCHI.NS', 'PATANJALI.NS', 'FUTURE.NS', 'RELCAPITAL.NS', 'RELPOWER.NS',
  'RNRL.NS', 'GOAIR.NS', 'INDIGO.NS', 'BHARTIHEXA.NS', 'HFCL.NS',
  'RAILTEL.NS', 'RVNL.NS', 'IRCON.NS', 'NBCC.NS', 'NCC.NS',
  'HCC.NS', 'JKPAPER.NS', 'JKTYRE.NS', 'CEAT.NS', 'APOLLOTYRE.NS',
  'MRF.NS', 'BALKRISIND.NS', 'JK.NS', 'CENTURYPLY.NS', 'GREENPLY.NS',
  'RUSHIL.NS', 'KITEX.NS', 'WELSPUNIND.NS', 'TRIDENT.NS', 'VARDHACRLC.NS',
  'SPENTEX.NS', 'ALOKTEXT.NS', 'RSWM.NS', 'RAYMOND.NS', 'ARVIND.NS',
  'ADITYANB1.NS', 'CENTURYTEX.NS', 'INDORAMA.NS', 'FILATEX.NS', 'DONEAR.NS',
  'GARFIBRES.NS', 'HIMATSEIDE.NS', 'WELCORP.NS', 'WESTLIFE.NS', 'ZENSARTECH.NS',
  'ZOMATO.NS', 'ZYDUSLIFE.NS', 'AAVAS.NS', 'AFFLE.NS', 'AKZOINDIA.NS',
  'AMBER.NS', 'ASHOKLEY.NS', 'BAJAJHLDNG.NS', 'BEML.NS', 'BHEL.NS',
  'CONCOR.NS', 'CRISIL.NS', 'DELTACORP.NS', 'DIXON.NS', 'EICHERMOT.NS',
  'FEDERALBNK.NS', 'GLENMARK.NS', 'HAVELLS.NS', 'HINDPETRO.NS', 'IBULHSGFIN.NS',
  'JSWENERGY.NS', 'KAJARIACER.NS', 'LICHSGFIN.NS', 'MARICO.NS', 'NESTLEIND.NS',
  'OFSS.NS', 'PAGEIND.NS', 'PIDILITIND.NS', 'POLYCAB.NS', 'RELAXO.NS',
  'SCHAEFFLER.NS', 'TATACOMM.NS', 'TORNTPHARM.NS', 'VOLTAS.NS', 'WHIRLPOOL.NS'
]))

export default function PennyStocksDashboard() {
  const [stocks, setStocks] = useState<PennyStock[]>([])
  const [loading, setLoading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [error, setError] = useState<string | null>(null)
  const [timeframe, setTimeframe] = useState('1h')
  
  // Filter states
  const [searchTerm, setSearchTerm] = useState('')
  const [directionFilter, setDirectionFilter] = useState('ALL')
  const [minScore, setMinScore] = useState(0)
  const [maxScore, setMaxScore] = useState(100)
  const [sortBy, setSortBy] = useState('technical_score')
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc')

  const timeframeOptions = [
    { value: '5m', label: '5 Minutes' },
    { value: '15m', label: '15 Minutes' },
    { value: '1h', label: '1 Hour' },
    { value: '1d', label: '1 Day' },
    { value: '1wk', label: '1 Week' },
    { value: '1mo', label: '1 Month' }
  ]

  const fetchPennyStocksData = async () => {
    setLoading(true)
    setError(null)
    setProgress(0)

    try {
      const stocksData: PennyStock[] = []
      const batchSize = 10 // Process 10 stocks at a time for better performance
      const totalBatches = Math.ceil(PENNY_STOCKS_SYMBOLS.length / batchSize)

      for (let batchIndex = 0; batchIndex < totalBatches; batchIndex++) {
        const startIndex = batchIndex * batchSize
        const endIndex = Math.min(startIndex + batchSize, PENNY_STOCKS_SYMBOLS.length)
        const batchSymbols = PENNY_STOCKS_SYMBOLS.slice(startIndex, endIndex)

        // Process batch in parallel
        const batchPromises = batchSymbols.map(async (symbol, index) => {
          const globalIndex = startIndex + index
          try {
            const response = await fetch('http://localhost:8000/predict', {
              method: 'POST',
              headers: {
                'Content-Type': 'application/json',
              },
              body: JSON.stringify({
                symbol: symbol,
                interval: timeframe,
                timestamp: Date.now()
              })
            })

            if (response.ok) {
              const data = await response.json()

              // Extract the specific fields you requested
              const technical_score = data.trading_metrics?.technicalScore || 0
              const scenario = data.trading_metrics?.scenario || 'Unknown'
              const direction = data.direction || 'UNKNOWN'
              const current_price = data.current_price || 0
              const last_candle_close = data.last_candle_close || 0
              const conservative_price = data.target_prices?.target_prices?.conservative?.price || 0
              const conservative_probability = (data.target_prices?.target_prices?.conservative?.probability || 0) * 100

              // Calculate percentage change from last candle close to target
              const target_change_pct = last_candle_close > 0 
                ? ((conservative_price - last_candle_close) / last_candle_close) * 100 
                : 0

              // Calculate price movement (current vs last candle)
              const price_movement_pct = last_candle_close > 0
                ? ((current_price - last_candle_close) / last_candle_close) * 100
                : 0

              // Determine momentum indicator
              let momentum_indicator = 'NEUTRAL'
              if (direction === 'UP') {
                momentum_indicator = price_movement_pct > 0 ? 'TOWARDS_TARGET' : 'AWAY_FROM_TARGET'
              } else if (direction === 'DOWN') {
                momentum_indicator = price_movement_pct < 0 ? 'TOWARDS_TARGET' : 'AWAY_FROM_TARGET'
              }

              return {
                symbol: symbol.replace('.NS', ''),
                technical_score,
                scenario,
                direction,
                current_price,
                last_candle_close,
                conservative_price,
                conservative_probability,
                target_change_pct,
                momentum_indicator,
                price_movement_pct
              }
            }
          } catch (err) {
            console.error(`Error fetching ${symbol}:`, err)
          }
          return null
        })

        // Wait for batch to complete
        const batchResults = await Promise.all(batchPromises)
        
        // Add successful results to stocksData
        batchResults.forEach(result => {
          if (result) {
            stocksData.push(result)
          }
        })

        // Update progress
        setProgress(((batchIndex + 1) / totalBatches) * 100)

        // Small delay between batches to prevent overwhelming the API
        if (batchIndex < totalBatches - 1) {
          await new Promise(resolve => setTimeout(resolve, 500))
        }
      }

      // Sort by technical score descending and remove any duplicates by symbol
      const uniqueStocksData = stocksData.reduce((acc, current) => {
        const existingStock = acc.find(stock => stock.symbol === current.symbol)
        if (!existingStock) {
          acc.push(current)
        }
        return acc
      }, [] as PennyStock[])
      
      uniqueStocksData.sort((a, b) => b.technical_score - a.technical_score)
      setStocks(uniqueStocksData)

    } catch (err) {
      setError('Failed to fetch Penny Stocks data')
      console.error('Error:', err)
    } finally {
      setLoading(false)
      setProgress(0)
    }
  }

  const getScoreColor = (score: number) => {
    if (score >= 70) return 'text-green-400'
    if (score >= 40) return 'text-yellow-400'
    return 'text-red-400'
  }

  const getScenarioColor = (scenario: string) => {
    switch (scenario) {
      case 'Yet to Rally':
        return 'text-emerald-400 bg-emerald-500/10 border-emerald-500/20'
      case 'Already Rallying':
        return 'text-green-400 bg-green-500/10 border-green-500/20'
      case 'Strong Bullish':
        return 'text-green-300 bg-green-600/10 border-green-600/20'
      case 'Early Recovery':
        return 'text-cyan-400 bg-cyan-500/10 border-cyan-500/20'
      case 'Mixed Signals':
        return 'text-yellow-400 bg-yellow-500/10 border-yellow-500/20'
      case 'Consolidation':
        return 'text-blue-400 bg-blue-500/10 border-blue-500/20'
      case 'Neutral':
        return 'text-gray-400 bg-gray-500/10 border-gray-500/20'
      case 'Oversold Bounce':
        return 'text-purple-400 bg-purple-500/10 border-purple-500/20'
      case 'Falling Knife':
        return 'text-red-400 bg-red-500/10 border-red-500/20'
      case 'Weak Bearish':
        return 'text-orange-400 bg-orange-500/10 border-orange-500/20'
      case 'Deep Oversold':
        return 'text-violet-400 bg-violet-500/10 border-violet-500/20'
      case 'Active Downtrend':
        return 'text-red-500 bg-red-600/10 border-red-600/20'
      case 'High Risk':
        return 'text-red-600 bg-red-700/10 border-red-700/20'
      default:
        return 'text-gray-500 bg-gray-600/10 border-gray-600/20'
    }
  }

  const getDirectionColor = (direction: string) => {
    return direction === 'UP' ? 'text-green-400' : direction === 'DOWN' ? 'text-red-400' : 'text-gray-400'
  }

  const getTargetChangeColor = (changePercent: number) => {
    if (changePercent > 10) return 'text-green-500 font-bold'
    if (changePercent > 0) return 'text-green-400'
    if (changePercent < -10) return 'text-red-500 font-bold'
    if (changePercent < 0) return 'text-red-400'
    return 'text-gray-400'
  }

  const getMomentumIndicator = (indicator: string, priceMovement: number) => {
    if (indicator === 'TOWARDS_TARGET') {
      return {
        icon: '✓',
        text: 'Towards',
        color: 'text-green-400 bg-green-500/10 border-green-500/20',
        movement: priceMovement
      }
    } else if (indicator === 'AWAY_FROM_TARGET') {
      return {
        icon: '✗',
        text: 'Away',
        color: 'text-red-400 bg-red-500/10 border-red-500/20',
        movement: priceMovement
      }
    } else {
      return {
        icon: '−',
        text: 'Neutral',
        color: 'text-gray-400 bg-gray-500/10 border-gray-500/20',
        movement: priceMovement
      }
    }
  }

  // Filter and sort stocks
  const filteredAndSortedStocks = stocks
    .filter(stock => {
      const matchesSearch = stock.symbol.toLowerCase().includes(searchTerm.toLowerCase())
      const matchesDirection = directionFilter === 'ALL' || stock.direction === directionFilter
      const matchesScore = stock.technical_score >= minScore && stock.technical_score <= maxScore
      return matchesSearch && matchesDirection && matchesScore
    })
    .sort((a, b) => {
      let aValue, bValue
      switch (sortBy) {
        case 'symbol':
          aValue = a.symbol
          bValue = b.symbol
          break
        case 'direction':
          aValue = a.direction
          bValue = b.direction
          break
        case 'current_price':
          aValue = a.current_price
          bValue = b.current_price
          break
        case 'last_candle_close':
          aValue = a.last_candle_close
          bValue = b.last_candle_close
          break
        case 'conservative_price':
          aValue = a.conservative_price
          bValue = b.conservative_price
          break
        case 'conservative_probability':
          aValue = a.conservative_probability
          bValue = b.conservative_probability
          break
        case 'target_change_pct':
          aValue = a.target_change_pct
          bValue = b.target_change_pct
          break
        default:
          aValue = a.technical_score
          bValue = b.technical_score
      }
      
      if (typeof aValue === 'string') {
        return sortOrder === 'asc' ? aValue.localeCompare(bValue as string) : (bValue as string).localeCompare(aValue)
      } else {
        return sortOrder === 'asc' ? (aValue as number) - (bValue as number) : (bValue as number) - (aValue as number)
      }
    })

  return (
    <div className="glass-card h-full flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-white/10">
        <div>
          <h2 className="text-xl font-bold text-white mb-1">Penny Stocks Analysis</h2>
          <p className="text-white/60 text-sm">100 small-cap penny stocks technical analysis</p>
        </div>
        <div className="flex items-center space-x-3">
          {/* Timeframe Selector */}
          <div className="flex flex-col">
            <label className="text-white/60 text-xs mb-1">Timeframe</label>
            <select
              value={timeframe}
              onChange={(e) => setTimeframe(e.target.value)}
              className="px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm focus:ring-2 focus:ring-red-500/50 focus:border-red-500/50 outline-none transition-all duration-200"
              disabled={loading}
            >
              {timeframeOptions.map((option) => (
                <option key={option.value} value={option.value} className="bg-gray-800 text-white">
                  {option.label}
                </option>
              ))}
            </select>
          </div>

          {/* Refresh Button */}
          <div className="flex flex-col">
            <label className="text-transparent text-xs mb-1">Action</label>
            <button
              onClick={fetchPennyStocksData}
              disabled={loading}
              className="px-4 py-2 bg-gradient-to-r from-red-600 to-pink-600 text-white rounded-lg hover:from-red-700 hover:to-pink-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200 text-sm font-medium"
            >
              {loading ? 'Loading...' : 'Refresh Data'}
            </button>
          </div>
        </div>
      </div>

      {/* Progress Bar */}
      {loading && (
        <div className="px-4 py-2">
          <div className="w-full bg-white/10 rounded-full h-2">
            <div
              className="bg-gradient-to-r from-red-600 to-pink-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${progress}%` }}
            ></div>
          </div>
          <p className="text-white/60 text-xs mt-1">Loading {timeframeOptions.find(t => t.value === timeframe)?.label} data... {Math.round(progress)}% (Batch {Math.ceil((progress / 100) * Math.ceil(PENNY_STOCKS_SYMBOLS.length / 10))}/{Math.ceil(PENNY_STOCKS_SYMBOLS.length / 10)})</p>
        </div>
      )}

      {/* Filters */}
      <div className="p-4 border-b border-white/10 bg-black/20">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {/* Search */}
          <div>
            <label className="text-white/80 text-xs mb-1 block">Search Stock</label>
            <input
              type="text"
              placeholder="Search penny stocks..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm placeholder-white/40 focus:ring-2 focus:ring-red-500/50 focus:border-red-500/50 outline-none transition-all duration-200"
            />
          </div>

          {/* Direction Filter */}
          <div>
            <label className="text-white/80 text-xs mb-1 block">Direction</label>
            <select
              value={directionFilter}
              onChange={(e) => setDirectionFilter(e.target.value)}
              className="w-full px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm focus:ring-2 focus:ring-red-500/50 focus:border-red-500/50 outline-none transition-all duration-200"
            >
              <option value="ALL" className="bg-gray-800">All Directions</option>
              <option value="UP" className="bg-gray-800">Bullish (UP)</option>
              <option value="DOWN" className="bg-gray-800">Bearish (DOWN)</option>
            </select>
          </div>

          {/* Score Range */}
          <div>
            <label className="text-white/80 text-xs mb-1 block">Score Range</label>
            <div className="flex gap-2">
              <input
                type="number"
                placeholder="Min"
                value={minScore}
                onChange={(e) => setMinScore(Number(e.target.value))}
                className="w-full px-2 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm placeholder-white/40 focus:ring-2 focus:ring-red-500/50 focus:border-red-500/50 outline-none transition-all duration-200"
                min="0"
                max="100"
              />
              <input
                type="number"
                placeholder="Max"
                value={maxScore}
                onChange={(e) => setMaxScore(Number(e.target.value))}
                className="w-full px-2 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm placeholder-white/40 focus:ring-2 focus:ring-red-500/50 focus:border-red-500/50 outline-none transition-all duration-200"
                min="0"
                max="100"
              />
            </div>
          </div>

          {/* Sort Options */}
          <div>
            <label className="text-white/80 text-xs mb-1 block">Sort By</label>
            <div className="flex gap-2">
              <select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value)}
                className="flex-1 px-2 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm focus:ring-2 focus:ring-red-500/50 focus:border-red-500/50 outline-none transition-all duration-200"
              >
                <option value="technical_score" className="bg-gray-800">Score</option>
                <option value="symbol" className="bg-gray-800">Symbol</option>
                <option value="current_price" className="bg-gray-800">Current Price</option>
                <option value="last_candle_close" className="bg-gray-800">Last Close</option>
                <option value="conservative_probability" className="bg-gray-800">Probability</option>
                <option value="target_change_pct" className="bg-gray-800">Target Change %</option>
              </select>
              <button
                onClick={() => setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc')}
                className="px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm hover:bg-white/20 transition-all duration-200"
                title={`Sort ${sortOrder === 'asc' ? 'Descending' : 'Ascending'}`}
              >
                {sortOrder === 'asc' ? '↑' : '↓'}
              </button>
            </div>
          </div>
        </div>

        {/* Filter Summary */}
        <div className="mt-3 flex items-center justify-between text-xs text-white/60">
          <span>
            Showing {filteredAndSortedStocks.length} of {stocks.length} stocks ({PENNY_STOCKS_SYMBOLS.length} total penny stocks)
            {searchTerm && ` • Search: "${searchTerm}"`}
            {directionFilter !== 'ALL' && ` • Direction: ${directionFilter}`}
            {(minScore > 0 || maxScore < 100) && ` • Score: ${minScore}-${maxScore}`}
          </span>
          {(searchTerm || directionFilter !== 'ALL' || minScore > 0 || maxScore < 100) && (
            <button
              onClick={() => {
                setSearchTerm('')
                setDirectionFilter('ALL')
                setMinScore(0)
                setMaxScore(100)
              }}
              className="text-red-400 hover:text-red-300 transition-colors"
            >
              Clear Filters
            </button>
          )}
        </div>
      </div>

      {/* Error Message */}
      {error && (
        <div className="p-4 bg-red-500/10 border border-red-500/20 rounded-lg m-4">
          <p className="text-red-400 text-sm">{error}</p>
        </div>
      )}

      {/* Data Table */}
      <div className="flex-1 overflow-auto">
        {filteredAndSortedStocks.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="sticky top-0 bg-black/50 backdrop-blur-sm">
                <tr className="border-b border-white/10">
                  <th className="text-left p-3 text-white/80 font-medium">Stock</th>
                  <th className="text-center p-3 text-white/80 font-medium">Score</th>
                  <th className="text-center p-3 text-white/80 font-medium">Scenario</th>
                  <th className="text-center p-3 text-white/80 font-medium">Direction</th>
                  <th className="text-center p-3 text-white/80 font-medium">Momentum</th>
                  <th className="text-right p-3 text-white/80 font-medium">Current ₹</th>
                  <th className="text-right p-3 text-white/80 font-medium">Last Close ₹</th>
                  <th className="text-right p-3 text-white/80 font-medium">Target ₹</th>
                  <th className="text-center p-3 text-white/80 font-medium">Probability</th>
                  <th className="text-center p-3 text-white/80 font-medium">Target Change %</th>
                </tr>
              </thead>
              <tbody>
                {filteredAndSortedStocks.map((stock, index) => (
                  <tr
                    key={`${stock.symbol}-${index}`}
                    className="border-b border-white/5 hover:bg-white/5 transition-colors duration-200"
                  >
                    <td className="p-3">
                      <div className="flex items-center space-x-2">
                        <span className="text-lg">💰</span>
                        <span className="text-white font-medium">{stock.symbol}</span>
                        <span className="text-xs text-white/40">#{index + 1}</span>
                      </div>
                    </td>
                    <td className="p-3 text-center">
                      <span className={`font-bold ${getScoreColor(stock.technical_score)}`}>
                        {stock.technical_score}
                      </span>
                    </td>
                    <td className="p-3 text-center">
                      <span className={`text-xs px-2 py-1 rounded-full border font-medium ${getScenarioColor(stock.scenario)}`}>
                        {stock.scenario}
                      </span>
                    </td>
                    <td className="p-3 text-center">
                      <span className={`font-medium ${getDirectionColor(stock.direction)}`}>
                        {stock.direction}
                      </span>
                    </td>
                    <td className="p-3 text-center">
                      {(() => {
                        const momentum = getMomentumIndicator(stock.momentum_indicator, stock.price_movement_pct)
                        return (
                          <div className="flex flex-col items-center gap-1">
                            <span className={`text-xs px-2 py-1 rounded-full border font-medium ${momentum.color}`}>
                              {momentum.icon} {momentum.text}
                            </span>
                            <span className={`text-xs ${momentum.movement >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                              {momentum.movement >= 0 ? '+' : ''}{momentum.movement.toFixed(2)}%
                            </span>
                          </div>
                        )
                      })()}
                    </td>
                    <td className="p-3 text-right text-white">
                      ₹{stock.current_price.toLocaleString('en-IN', { maximumFractionDigits: 2 })}
                    </td>
                    <td className="p-3 text-right text-white">
                      ₹{stock.last_candle_close.toLocaleString('en-IN', { maximumFractionDigits: 2 })}
                    </td>
                    <td className="p-3 text-right text-white">
                      ₹{stock.conservative_price.toLocaleString('en-IN', { maximumFractionDigits: 2 })}
                    </td>
                    <td className="p-3 text-center">
                      <span className="text-blue-400 font-medium">
                        {stock.conservative_probability.toFixed(1)}%
                      </span>
                    </td>
                    <td className="p-3 text-center">
                      <span className={`font-medium ${getTargetChangeColor(stock.target_change_pct)}`}>
                        {stock.target_change_pct > 0 ? '+' : ''}{stock.target_change_pct.toFixed(2)}%
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : stocks.length > 0 ? (
          <div className="flex-1 flex items-center justify-center p-8">
            <div className="text-center">
              <div className="text-4xl mb-4">🔍</div>
              <h3 className="text-lg font-medium text-white mb-2">No Results Found</h3>
              <p className="text-white/60 text-sm mb-4">Try adjusting your filters to see more results</p>
            </div>
          </div>
        ) : !loading && (
          <div className="flex-1 flex items-center justify-center p-8">
            <div className="text-center">
              <div className="text-4xl mb-4">💰</div>
              <h3 className="text-lg font-medium text-white mb-2">No Data Available</h3>
              <p className="text-white/60 text-sm mb-4">Click "Refresh Data" to load Penny Stocks analysis</p>
            </div>
          </div>
        )}
      </div>

      {/* Summary Stats */}
      {filteredAndSortedStocks.length > 0 && (
        <div className="p-4 border-t border-white/10 bg-black/20">
          <div className="grid grid-cols-6 gap-4 text-center">
            <div>
              <div className="text-lg font-bold text-green-400">
                {filteredAndSortedStocks.filter(s => s.direction === 'UP').length}
              </div>
              <div className="text-xs text-white/60">Bullish</div>
            </div>
            <div>
              <div className="text-lg font-bold text-blue-400">
                {(filteredAndSortedStocks.reduce((sum, s) => sum + s.technical_score, 0) / filteredAndSortedStocks.length).toFixed(1)}
              </div>
              <div className="text-xs text-white/60">Avg Score</div>
            </div>
            <div>
              <div className="text-lg font-bold text-purple-400">
                {filteredAndSortedStocks.filter(s => s.technical_score >= 70).length}
              </div>
              <div className="text-xs text-white/60">High Score</div>
            </div>
            <div>
              <div className="text-lg font-bold text-pink-400">
                ₹{(filteredAndSortedStocks.reduce((sum, s) => sum + s.current_price, 0) / filteredAndSortedStocks.length).toFixed(2)}
              </div>
              <div className="text-xs text-white/60">Avg Price</div>
            </div>
            <div>
              <div className="text-lg font-bold text-green-400">
                {filteredAndSortedStocks.filter(s => s.momentum_indicator === 'TOWARDS_TARGET').length}
              </div>
              <div className="text-xs text-white/60">✓ Towards</div>
            </div>
            <div>
              <div className="text-lg font-bold text-red-400">
                {filteredAndSortedStocks.filter(s => s.momentum_indicator === 'AWAY_FROM_TARGET').length}
              </div>
              <div className="text-xs text-white/60">✗ Away</div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}