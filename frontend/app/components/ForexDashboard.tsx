'use client'

import { useState } from 'react'

interface ForexPair {
  symbol: string
  technical_score: number
  scenario: string
  direction: string
  current_price: number
  last_candle_close: number
  conservative_price: number
  conservative_probability: number
  target_change_pct: number
}

const ForexDashboard = () => {
  const [pairs, setPairs] = useState<ForexPair[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [progress, setProgress] = useState(0)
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

  // Major forex pairs - Comprehensive list
  const FOREX_SYMBOLS = [
    // Major Pairs (USD as base or quote)
    'EURUSD=X', 'GBPUSD=X', 'USDJPY=X', 'USDCHF=X', 'USDCAD=X',
    'AUDUSD=X', 'NZDUSD=X', 'USDSEK=X', 'USDNOK=X', 'USDDKK=X',
    
    // Cross Pairs (No USD)
    'EURGBP=X', 'EURJPY=X', 'EURCHF=X', 'EURCAD=X', 'EURAUD=X',
    'EURNZD=X', 'EURSEK=X', 'EURNOK=X', 'EURDKK=X', 'EURPLN=X',
    'GBPJPY=X', 'GBPCHF=X', 'GBPCAD=X', 'GBPAUD=X', 'GBPNZD=X',
    'CHFJPY=X', 'CADJPY=X', 'AUDJPY=X', 'NZDJPY=X', 'AUDCAD=X',
    'AUDCHF=X', 'AUDNZD=X', 'CADCHF=X', 'NZDCAD=X', 'NZDCHF=X',
    
    // Emerging Market Currencies
    'USDMXN=X', 'USDBRL=X', 'USDARS=X', 'USDCLP=X', 'USDCOP=X',
    'USDPEN=X', 'USDZAR=X', 'USDTRY=X', 'USDRUB=X', 'USDPLN=X',
    'USDCZK=X', 'USDHUF=X', 'USDRON=X', 'USDBGN=X', 'USDHRK=X',
    
    // Asian Currencies
    'USDCNY=X', 'USDHKD=X', 'USDSGD=X', 'USDTHB=X', 'USDPHP=X',
    'USDIDR=X', 'USDMYR=X', 'USDVND=X', 'USDKRW=X', 'USDTWD=X',
    'USDINR=X', 'USDPKR=X', 'USDLKR=X', 'USDBDT=X', 'USDNPR=X',
    
    // Middle East & Africa
    'USDAED=X', 'USDSAR=X', 'USDQAR=X', 'USDKWD=X', 'USDBHD=X',
    'USDOMR=X', 'USDEGP=X', 'USDMAD=X', 'USDDZD=X', 'USDTND=X',
    'USDNGN=X', 'USDKES=X', 'USDUGX=X', 'USDTZS=X', 'USDZMW=X',
    
    // Commodity Currencies & Others
    'USDILS=X', 'USDISK=X', 'USDALL=X', 'USDMKD=X', 'USDRSD=X',
    'USDAMD=X', 'USDAZN=X', 'USDGEL=X', 'USDKZT=X', 'USDUZS=X',
    
    // Pacific & Oceania
    'USDFJI=X', 'USDPGK=X', 'USDTOP=X', 'USDVUV=X', 'USDWST=X',
    
    // Caribbean & Central America
    'USDJMD=X', 'USDTTD=X', 'USDBBD=X', 'USDXCD=X', 'USDGTQ=X',
    'USDHNL=X', 'USDNIO=X', 'USDCRC=X', 'USDPAB=X', 'USDDOP=X'
  ]

  const fetchForexData = async () => {
    setLoading(true)
    setError('')
    setProgress(0)
    
    try {
      const pairsData: ForexPair[] = []
      const batchSize = 10 // Process 10 pairs at a time for better performance
      const totalBatches = Math.ceil(FOREX_SYMBOLS.length / batchSize)
      
      for (let batchIndex = 0; batchIndex < totalBatches; batchIndex++) {
        const startIndex = batchIndex * batchSize
        const endIndex = Math.min(startIndex + batchSize, FOREX_SYMBOLS.length)
        const batchSymbols = FOREX_SYMBOLS.slice(startIndex, endIndex)
        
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
              
              const technical_score = data.trading_metrics?.technicalScore || 0
              const scenario = data.trading_metrics?.scenario || 'Unknown'
              const direction = data.direction || 'UNKNOWN'
              const current_price = data.current_price || 0
              const last_candle_close = data.last_candle_close || 0
              
              let conservative_price = 0
              let conservative_probability = 0
              
              if (data.target_prices && data.target_prices.target_prices && data.target_prices.target_prices.conservative) {
                conservative_price = data.target_prices.target_prices.conservative.price || 0
                conservative_probability = (data.target_prices.target_prices.conservative.probability || 0) * 100
              }
              
              // Calculate percentage change from last candle close to target
              const target_change_pct = last_candle_close > 0 
                ? ((conservative_price - last_candle_close) / last_candle_close) * 100 
                : 0
              
              return {
                symbol: symbol.replace('=X', ''),
                technical_score,
                scenario,
                direction,
                current_price,
                last_candle_close,
                conservative_price,
                conservative_probability,
                target_change_pct
              }
            }
          } catch (err) {
            console.error(`Error fetching ${symbol}:`, err)
          }
          return null
        })
        
        // Wait for batch to complete
        const batchResults = await Promise.all(batchPromises)
        
        // Add successful results to pairsData
        batchResults.forEach(result => {
          if (result) {
            pairsData.push(result)
          }
        })
        
        // Update progress
        setProgress(((batchIndex + 1) / totalBatches) * 100)
        
        // Small delay between batches to prevent overwhelming the API
        if (batchIndex < totalBatches - 1) {
          await new Promise(resolve => setTimeout(resolve, 500))
        }
      }
      
      // Sort by technical score descending and remove any duplicates
      const uniquePairsData = pairsData.reduce((acc, current) => {
        const existingPair = acc.find(pair => pair.symbol === current.symbol)
        if (!existingPair) {
          acc.push(current)
        }
        return acc
      }, [] as ForexPair[])
      
      uniquePairsData.sort((a, b) => b.technical_score - a.technical_score)
      setPairs(uniquePairsData)
      
    } catch (err) {
      setError('Failed to fetch forex data')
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
    if (changePercent > 2) return 'text-green-500 font-bold'
    if (changePercent > 0) return 'text-green-400'
    if (changePercent < -2) return 'text-red-500 font-bold'
    if (changePercent < 0) return 'text-red-400'
    return 'text-gray-400'
  }

  // Format currency pair for display
  const formatPairName = (symbol: string) => {
    if (symbol.length === 6) {
      return `${symbol.slice(0, 3)}/${symbol.slice(3, 6)}`
    }
    return symbol
  }

  // Filter and sort pairs
  const filteredAndSortedPairs = pairs
    .filter(pair => {
      const matchesSearch = pair.symbol.toLowerCase().includes(searchTerm.toLowerCase())
      const matchesDirection = directionFilter === 'ALL' || pair.direction === directionFilter
      const matchesScore = pair.technical_score >= minScore && pair.technical_score <= maxScore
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
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-white/10">
        <div>
          <h2 className="text-xl font-bold text-white mb-1">Forex Analysis</h2>
          <p className="text-white/60 text-sm">100+ major currency pairs technical analysis</p>
        </div>
        
        <div className="flex items-end gap-3">
          {/* Timeframe Selector */}
          <div className="flex flex-col">
            <label className="text-white/80 text-xs mb-1">Timeframe</label>
            <select
              value={timeframe}
              onChange={(e) => setTimeframe(e.target.value)}
              className="px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm focus:ring-2 focus:ring-emerald-500/50 focus:border-emerald-500/50 outline-none transition-all duration-200"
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
              onClick={fetchForexData}
              disabled={loading}
              className="px-4 py-2 bg-gradient-to-r from-emerald-600 to-teal-600 text-white rounded-lg hover:from-emerald-700 hover:to-teal-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200 text-sm font-medium"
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
              className="bg-gradient-to-r from-emerald-600 to-teal-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${progress}%` }}
            ></div>
          </div>
          <p className="text-white/60 text-xs mt-1">Loading {timeframeOptions.find(t => t.value === timeframe)?.label} forex data... {Math.round(progress)}% (Batch {Math.ceil((progress / 100) * Math.ceil(FOREX_SYMBOLS.length / 10))}/{Math.ceil(FOREX_SYMBOLS.length / 10)})</p>
        </div>
      )}

      {/* Filters */}
      <div className="p-4 border-b border-white/10 bg-black/20">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {/* Search */}
          <div>
            <label className="text-white/80 text-xs mb-1 block">Search Pair</label>
            <input
              type="text"
              placeholder="Search currency pairs..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm placeholder-white/40 focus:ring-2 focus:ring-emerald-500/50 focus:border-emerald-500/50 outline-none transition-all duration-200"
            />
          </div>

          {/* Direction Filter */}
          <div>
            <label className="text-white/80 text-xs mb-1 block">Direction</label>
            <select
              value={directionFilter}
              onChange={(e) => setDirectionFilter(e.target.value)}
              className="w-full px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm focus:ring-2 focus:ring-emerald-500/50 focus:border-emerald-500/50 outline-none transition-all duration-200"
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
                className="w-full px-2 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm placeholder-white/40 focus:ring-2 focus:ring-emerald-500/50 focus:border-emerald-500/50 outline-none transition-all duration-200"
                min="0"
                max="100"
              />
              <input
                type="number"
                placeholder="Max"
                value={maxScore}
                onChange={(e) => setMaxScore(Number(e.target.value))}
                className="w-full px-2 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm placeholder-white/40 focus:ring-2 focus:ring-emerald-500/50 focus:border-emerald-500/50 outline-none transition-all duration-200"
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
                className="flex-1 px-2 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm focus:ring-2 focus:ring-emerald-500/50 focus:border-emerald-500/50 outline-none transition-all duration-200"
              >
                <option value="technical_score" className="bg-gray-800">Score</option>
                <option value="symbol" className="bg-gray-800">Pair</option>
                <option value="current_price" className="bg-gray-800">Current Rate</option>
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
            Showing {filteredAndSortedPairs.length} of {pairs.length} currency pairs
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
              className="text-emerald-400 hover:text-emerald-300 transition-colors"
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
        {filteredAndSortedPairs.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="sticky top-0 bg-black/50 backdrop-blur-sm">
                <tr className="border-b border-white/10">
                  <th className="text-left p-3 text-white/80 font-medium">Currency Pair</th>
                  <th className="text-center p-3 text-white/80 font-medium">Score</th>
                  <th className="text-center p-3 text-white/80 font-medium">Scenario</th>
                  <th className="text-center p-3 text-white/80 font-medium">Direction</th>
                  <th className="text-right p-3 text-white/80 font-medium">Current Rate</th>
                  <th className="text-right p-3 text-white/80 font-medium">Last Close</th>
                  <th className="text-right p-3 text-white/80 font-medium">
                    Target Rate
                    <span className="text-xs text-emerald-400 ml-1">
                      ({timeframeOptions.find(t => t.value === timeframe)?.label})
                    </span>
                  </th>
                  <th className="text-center p-3 text-white/80 font-medium">Probability</th>
                  <th className="text-center p-3 text-white/80 font-medium">Target Change %</th>
                </tr>
              </thead>
              <tbody>
                {filteredAndSortedPairs.map((pair, index) => (
                  <tr key={`${pair.symbol}-${index}`} className="border-b border-white/5 hover:bg-white/5 transition-colors">
                    <td className="p-3">
                      <div className="flex items-center gap-2">
                        <span className="text-lg">💱</span>
                        <span className="font-medium text-white">{formatPairName(pair.symbol)}</span>
                      </div>
                    </td>
                    <td className="text-center p-3">
                      <span className={`font-bold ${getScoreColor(pair.technical_score)}`}>
                        {pair.technical_score.toFixed(0)}
                      </span>
                    </td>
                    <td className="text-center p-3">
                      <span className={`text-xs px-2 py-1 rounded-full border font-medium ${getScenarioColor(pair.scenario)}`}>
                        {pair.scenario}
                      </span>
                    </td>
                    <td className="text-center p-3">
                      <span className={`font-medium ${getDirectionColor(pair.direction)}`}>
                        {pair.direction}
                      </span>
                    </td>
                    <td className="text-right p-3 text-white font-mono">
                      {pair.current_price.toLocaleString(undefined, { minimumFractionDigits: 4, maximumFractionDigits: 6 })}
                    </td>
                    <td className="text-right p-3 text-white font-mono">
                      {pair.last_candle_close.toLocaleString(undefined, { minimumFractionDigits: 4, maximumFractionDigits: 6 })}
                    </td>
                    <td className="text-right p-3 text-white font-mono">
                      {pair.conservative_price.toLocaleString(undefined, { minimumFractionDigits: 4, maximumFractionDigits: 6 })}
                    </td>
                    <td className="text-center p-3">
                      <span className="text-blue-400 font-medium">
                        {pair.conservative_probability.toFixed(0)}%
                      </span>
                    </td>
                    <td className="text-center p-3">
                      <span className={`font-medium ${getTargetChangeColor(pair.target_change_pct)}`}>
                        {pair.target_change_pct > 0 ? '+' : ''}{pair.target_change_pct.toFixed(3)}%
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : pairs.length > 0 ? (
          <div className="flex-1 flex items-center justify-center p-8">
            <div className="text-center">
              <div className="text-4xl mb-4">🔍</div>
              <h3 className="text-lg font-medium text-white mb-2">No Results Found</h3>
              <p className="text-white/60 text-sm mb-4">Try adjusting your filters to see more results</p>
            </div>
          </div>
        ) : (
          <div className="flex flex-col items-center justify-center h-64 text-center">
            <div className="text-6xl mb-4">💱</div>
            <h3 className="text-xl font-semibold text-white mb-2">No Forex Data</h3>
            <p className="text-white/60 text-sm mb-4">Select timeframe and click "Refresh Data" to load forex analysis</p>
          </div>
        )}
      </div>

      {/* Summary Stats */}
      {filteredAndSortedPairs.length > 0 && (
        <div className="p-4 border-t border-white/10 bg-black/20">
          <div className="grid grid-cols-4 gap-4 text-center">
            <div>
              <div className="text-lg font-bold text-green-400">
                {filteredAndSortedPairs.filter(p => p.direction === 'UP').length}
              </div>
              <div className="text-xs text-white/60">Bullish</div>
            </div>
            <div>
              <div className="text-lg font-bold text-blue-400">
                {(filteredAndSortedPairs.reduce((sum, p) => sum + p.technical_score, 0) / filteredAndSortedPairs.length).toFixed(1)}
              </div>
              <div className="text-xs text-white/60">Avg Score</div>
            </div>
            <div>
              <div className="text-lg font-bold text-purple-400">
                {filteredAndSortedPairs.filter(p => p.technical_score >= 70).length}
              </div>
              <div className="text-xs text-white/60">High Score</div>
            </div>
            <div>
              <div className="text-lg font-bold text-emerald-400">
                {(filteredAndSortedPairs.reduce((sum, p) => sum + Math.abs(p.target_change_pct), 0) / filteredAndSortedPairs.length).toFixed(2)}%
              </div>
              <div className="text-xs text-white/60">Avg Move</div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default ForexDashboard