'use client'

import { useState } from 'react'

interface BTSTStock {
  symbol: string
  technical_score: number
  scenario: string
  direction: string
  current_price: number
  last_candle_close: number
  conservative_price: number
  conservative_probability: number
  target_change_pct: number
  btst_score: number
  risk_level: string
  volume_score: number
  momentum_score: number
  momentum_indicator: string
  price_movement_pct: number
}

// Comprehensive stock list for BTST opportunities
const BTST_SYMBOLS = [
  // Nifty 50 - High liquidity stocks
  'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'HINDUNILVR.NS',
  'ICICIBANK.NS', 'KOTAKBANK.NS', 'SBIN.NS', 'BHARTIARTL.NS', 'ASIANPAINT.NS',
  'ITC.NS', 'AXISBANK.NS', 'LT.NS', 'DMART.NS', 'SUNPHARMA.NS',
  'ULTRACEMCO.NS', 'TITAN.NS', 'NESTLEIND.NS', 'WIPRO.NS', 'MARUTI.NS',
  'NTPC.NS', 'POWERGRID.NS', 'BAJFINANCE.NS', 'HCLTECH.NS', 'ONGC.NS',
  'COALINDIA.NS', 'TATASTEEL.NS', 'GRASIM.NS', 'ADANIENT.NS', 'JSWSTEEL.NS',
  'HINDALCO.NS', 'INDUSINDBK.NS', 'BAJAJFINSV.NS', 'HEROMOTOCO.NS', 'CIPLA.NS',
  'EICHERMOT.NS', 'TECHM.NS', 'DRREDDY.NS', 'BRITANNIA.NS', 'APOLLOHOSP.NS',
  'DIVISLAB.NS', 'TATACONSUM.NS', 'UPL.NS', 'BAJAJ-AUTO.NS', 'HDFCLIFE.NS',
  'SBILIFE.NS', 'BPCL.NS', 'TATAPOWER.NS', 'ADANIPORTS.NS', 'LTIM.NS',

  // High-volume mid-cap stocks good for BTST
  'GODREJCP.NS', 'PIDILITIND.NS', 'SIEMENS.NS', 'DABUR.NS', 'INDIGO.NS',
  'HAVELLS.NS', 'ICICIPRULI.NS', 'MOTHERSON.NS', 'MCDOWELL-N.NS', 'BAJAJHLDNG.NS',
  'GLAND.NS', 'TORNTPHARM.NS', 'MARICO.NS', 'COLPAL.NS', 'BANKBARODA.NS',
  'NAUKRI.NS', 'BOSCHLTD.NS', 'SRF.NS', 'PAGEIND.NS', 'SHREECEM.NS',
  'ALKEM.NS', 'MPHASIS.NS', 'TRENT.NS', 'AMBUJACEM.NS', 'BERGEPAINT.NS',
  'LUPIN.NS', 'CONCOR.NS', 'OFSS.NS', 'MINDTREE.NS', 'CADILAHC.NS',
  'BIOCON.NS', 'NMDC.NS', 'SAIL.NS', 'VEDL.NS', 'HINDZINC.NS',
  'JINDALSTEL.NS', 'TATACHEM.NS', 'PETRONET.NS', 'GAIL.NS', 'IOC.NS',
  'ICICIGI.NS', 'SBICARD.NS', 'CHOLAFIN.NS', 'L&TFH.NS', 'MUTHOOTFIN.NS',

  // Additional liquid stocks for BTST
  'ABCAPITAL.NS', 'ABFRL.NS', 'ACC.NS', 'AIAENG.NS', 'AJANTPHARM.NS',
  'APLLTD.NS', 'ASHOKLEY.NS', 'ASTRAL.NS', 'ATUL.NS', 'AUBANK.NS',
  'AUROPHARMA.NS', 'BALKRISIND.NS', 'BANDHANBNK.NS', 'BATAINDIA.NS', 'BEL.NS',
  'BHARATFORG.NS', 'BHEL.NS', 'CANFINHOME.NS', 'CANBK.NS', 'CHAMBLFERT.NS',
  'CHOLAHLDNG.NS', 'COFORGE.NS', 'CROMPTON.NS', 'CUB.NS', 'CUMMINSIND.NS',
  'DEEPAKNTR.NS', 'DIXON.NS', 'DLF.NS', 'ESCORTS.NS', 'EXIDEIND.NS',
  'FEDERALBNK.NS', 'FORTIS.NS', 'GICRE.NS', 'GMRINFRA.NS', 'GNFC.NS',
  'GODREJPROP.NS', 'GRANULES.NS', 'GUJGASLTD.NS', 'HAL.NS', 'HDFCAMC.NS',
  'HONAUT.NS', 'IBREALEST.NS', 'IDFCFIRSTB.NS', 'IEX.NS', 'IPCALAB.NS',
  'IRB.NS', 'ISEC.NS', 'JKCEMENT.NS', 'JSWENERGY.NS', 'JUBLFOOD.NS',
  'KAJARIACER.NS', 'KPITTECH.NS', 'LALPATHLAB.NS', 'LAURUSLABS.NS', 'LICHSGFIN.NS',
  'LTTS.NS', 'M&MFIN.NS', 'MANAPPURAM.NS', 'MAXHEALTH.NS', 'MFSL.NS',
  'MGL.NS', 'NATIONALUM.NS', 'NAVINFLUOR.NS', 'OBEROIRLTY.NS', 'OIL.NS',
  'PERSISTENT.NS', 'PFIZER.NS', 'PIIND.NS', 'PNB.NS', 'POLYCAB.NS',
  'PRAJIND.NS', 'RAIN.NS', 'RAMCOCEM.NS', 'RBLBANK.NS', 'RELAXO.NS',
  'SCHAEFFLER.NS', 'SRTRANSFIN.NS', 'SUNDARMFIN.NS', 'SUNDRMFAST.NS', 'SYNGENE.NS',
  'TATACOMM.NS', 'TATAELXSI.NS', 'TORNTPOWER.NS', 'TRIDENT.NS', 'TVSMOTOR.NS',
  'UBL.NS', 'UNIONBANK.NS', 'VOLTAS.NS', 'WHIRLPOOL.NS', 'YESBANK.NS'
]

export default function BTSTDashboard() {
  const [stocks, setStocks] = useState<BTSTStock[]>([])
  const [loading, setLoading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [error, setError] = useState<string | null>(null)
  const [timeframe, setTimeframe] = useState('15m')

  // BTST specific filters
  const [searchTerm, setSearchTerm] = useState('')
  const [directionFilter, setDirectionFilter] = useState('UP') // Default to bullish for BTST
  const [minScore, setMinScore] = useState(60) // Higher minimum for BTST
  const [maxScore, setMaxScore] = useState(100)
  const [minTargetChange, setMinTargetChange] = useState(2) // Minimum 2% target for BTST
  const [maxTargetChange, setMaxTargetChange] = useState(20)
  const [riskLevelFilter, setRiskLevelFilter] = useState('ALL')
  const [sortBy, setSortBy] = useState('btst_score')
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc')

  const timeframeOptions = [
    { value: '5m', label: '5 Minutes' },
    { value: '15m', label: '15 Minutes' },
    { value: '1h', label: '1 Hour' },
    { value: '1d', label: '1 Day' }
  ]

  const riskLevels = ['ALL', 'LOW', 'MEDIUM', 'HIGH']

  // Calculate BTST specific score
  const calculateBTSTScore = (data: any) => {
    const technicalScore = data.trading_metrics?.technicalScore || 0
    const volumeScore = data.trading_metrics?.volumeScore || 0
    const momentumScore = data.trading_metrics?.momentumScore || 0
    const rsiScore = data.trading_metrics?.rsiScore || 0
    const macdScore = data.trading_metrics?.macdScore || 0
    
    // BTST scoring weights (favor momentum and volume for short-term trades)
    const btst_score = (
      technicalScore * 0.3 +
      volumeScore * 0.25 +
      momentumScore * 0.25 +
      rsiScore * 0.1 +
      macdScore * 0.1
    )
    
    return Math.round(btst_score)
  }

  // Determine risk level based on volatility and other factors
  const calculateRiskLevel = (data: any, targetChangePct: number) => {
    const volatilityScore = data.trading_metrics?.volatilityScore || 0
    const absTargetChange = Math.abs(targetChangePct)
    
    if (volatilityScore > 70 || absTargetChange > 10) return 'HIGH'
    if (volatilityScore > 40 || absTargetChange > 5) return 'MEDIUM'
    return 'LOW'
  }

  const fetchBTSTData = async () => {
    setLoading(true)
    setError(null)
    setProgress(0)

    try {
      const stocksData: BTSTStock[] = []
      const batchSize = 15 // Process more stocks at once for faster loading
      const totalBatches = Math.ceil(BTST_SYMBOLS.length / batchSize)

      for (let batchIndex = 0; batchIndex < totalBatches; batchIndex++) {
        const startIndex = batchIndex * batchSize
        const endIndex = Math.min(startIndex + batchSize, BTST_SYMBOLS.length)
        const batchSymbols = BTST_SYMBOLS.slice(startIndex, endIndex)

        // Process batch in parallel
        const batchPromises = batchSymbols.map(async (symbol) => {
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
              const conservative_price = data.target_prices?.target_prices?.conservative?.price || 0
              const conservative_probability = (data.target_prices?.target_prices?.conservative?.probability || 0) * 100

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

              const btst_score = calculateBTSTScore(data)
              const risk_level = calculateRiskLevel(data, target_change_pct)
              const volume_score = data.trading_metrics?.volumeScore || 0
              const momentum_score = data.trading_metrics?.momentumScore || 0

              // Only include stocks suitable for BTST (bullish direction, decent scores)
              if (direction === 'UP' && technical_score >= 40 && btst_score >= 40) {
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
                  btst_score,
                  risk_level,
                  volume_score,
                  momentum_score,
                  momentum_indicator,
                  price_movement_pct
                }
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

        // Small delay between batches
        if (batchIndex < totalBatches - 1) {
          await new Promise(resolve => setTimeout(resolve, 300))
        }
      }

      // Sort by BTST score descending
      stocksData.sort((a, b) => b.btst_score - a.btst_score)
      setStocks(stocksData)

    } catch (err) {
      setError('Failed to fetch BTST data')
      console.error('Error:', err)
    } finally {
      setLoading(false)
      setProgress(0)
    }
  }

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-green-500'
    if (score >= 70) return 'text-green-400'
    if (score >= 60) return 'text-yellow-400'
    if (score >= 50) return 'text-orange-400'
    return 'text-red-400'
  }

  const getBTSTScoreColor = (score: number) => {
    if (score >= 85) return 'text-emerald-500 font-bold'
    if (score >= 75) return 'text-green-400 font-bold'
    if (score >= 65) return 'text-yellow-400'
    if (score >= 55) return 'text-orange-400'
    return 'text-red-400'
  }

  const getRiskLevelColor = (risk: string) => {
    switch (risk) {
      case 'LOW': return 'text-green-400 bg-green-500/10 border-green-500/20'
      case 'MEDIUM': return 'text-yellow-400 bg-yellow-500/10 border-yellow-500/20'
      case 'HIGH': return 'text-red-400 bg-red-500/10 border-red-500/20'
      default: return 'text-gray-400 bg-gray-500/10 border-gray-500/20'
    }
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
      case 'Oversold Bounce':
        return 'text-purple-400 bg-purple-500/10 border-purple-500/20'
      default:
        return 'text-gray-500 bg-gray-600/10 border-gray-600/20'
    }
  }

  const getTargetChangeColor = (changePercent: number) => {
    if (changePercent > 8) return 'text-green-500 font-bold'
    if (changePercent > 5) return 'text-green-400 font-bold'
    if (changePercent > 3) return 'text-green-400'
    if (changePercent > 1) return 'text-yellow-400'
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
      const matchesTargetChange = stock.target_change_pct >= minTargetChange && stock.target_change_pct <= maxTargetChange
      const matchesRiskLevel = riskLevelFilter === 'ALL' || stock.risk_level === riskLevelFilter
      return matchesSearch && matchesDirection && matchesScore && matchesTargetChange && matchesRiskLevel
    })
    .sort((a, b) => {
      let aValue, bValue
      switch (sortBy) {
        case 'symbol':
          aValue = a.symbol
          bValue = b.symbol
          break
        case 'technical_score':
          aValue = a.technical_score
          bValue = b.technical_score
          break
        case 'scenario':
          aValue = a.scenario
          bValue = b.scenario
          break
        case 'current_price':
          aValue = a.current_price
          bValue = b.current_price
          break
        case 'conservative_probability':
          aValue = a.conservative_probability
          bValue = b.conservative_probability
          break
        case 'target_change_pct':
          aValue = a.target_change_pct
          bValue = b.target_change_pct
          break
        case 'risk_level':
          aValue = a.risk_level
          bValue = b.risk_level
          break
        case 'volume_score':
          aValue = a.volume_score
          bValue = b.volume_score
          break
        case 'momentum_score':
          aValue = a.momentum_score
          bValue = b.momentum_score
          break
        default:
          aValue = a.btst_score
          bValue = b.btst_score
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
          <h2 className="text-xl font-bold text-white mb-1">BTST Opportunities</h2>
          <p className="text-white/60 text-sm">Buy Today Sell Tomorrow - Short-term trading opportunities</p>
        </div>
        <div className="flex items-center space-x-3">
          {/* Timeframe Selector */}
          <div className="flex flex-col">
            <label className="text-white/60 text-xs mb-1">Timeframe</label>
            <select
              value={timeframe}
              onChange={(e) => setTimeframe(e.target.value)}
              className="px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm focus:ring-2 focus:ring-purple-500/50 focus:border-purple-500/50 outline-none transition-all duration-200"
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
              onClick={fetchBTSTData}
              disabled={loading}
              className="px-4 py-2 bg-gradient-to-r from-purple-600 to-indigo-600 text-white rounded-lg hover:from-purple-700 hover:to-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200 text-sm font-medium"
            >
              {loading ? 'Loading...' : 'Find BTST Stocks'}
            </button>
          </div>
        </div>
      </div>

      {/* Progress Bar */}
      {loading && (
        <div className="px-4 py-2">
          <div className="w-full bg-white/10 rounded-full h-2">
            <div
              className="bg-gradient-to-r from-purple-600 to-indigo-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${progress}%` }}
            ></div>
          </div>
          <p className="text-white/60 text-xs mt-1">Scanning for BTST opportunities... {Math.round(progress)}% (Batch {Math.ceil((progress / 100) * Math.ceil(BTST_SYMBOLS.length / 15))}/{Math.ceil(BTST_SYMBOLS.length / 15)})</p>
        </div>
      )}

      {/* BTST Specific Filters */}
      <div className="p-4 border-b border-white/10 bg-black/20">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
          {/* Search */}
          <div>
            <label className="text-white/80 text-xs mb-1 block">Search Stock</label>
            <input
              type="text"
              placeholder="Search stocks..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm placeholder-white/40 focus:ring-2 focus:ring-purple-500/50 focus:border-purple-500/50 outline-none transition-all duration-200"
            />
          </div>

          {/* Risk Level Filter */}
          <div>
            <label className="text-white/80 text-xs mb-1 block">Risk Level</label>
            <select
              value={riskLevelFilter}
              onChange={(e) => setRiskLevelFilter(e.target.value)}
              className="w-full px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm focus:ring-2 focus:ring-purple-500/50 focus:border-purple-500/50 outline-none transition-all duration-200"
            >
              {riskLevels.map(level => (
                <option key={level} value={level} className="bg-gray-800">{level}</option>
              ))}
            </select>
          </div>

          {/* Score Range */}
          <div>
            <label className="text-white/80 text-xs mb-1 block">Technical Score</label>
            <div className="flex gap-2">
              <input
                type="number"
                placeholder="Min"
                value={minScore}
                onChange={(e) => setMinScore(Number(e.target.value))}
                className="w-full px-2 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm placeholder-white/40 focus:ring-2 focus:ring-purple-500/50 focus:border-purple-500/50 outline-none transition-all duration-200"
                min="0"
                max="100"
              />
              <input
                type="number"
                placeholder="Max"
                value={maxScore}
                onChange={(e) => setMaxScore(Number(e.target.value))}
                className="w-full px-2 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm placeholder-white/40 focus:ring-2 focus:ring-purple-500/50 focus:border-purple-500/50 outline-none transition-all duration-200"
                min="0"
                max="100"
              />
            </div>
          </div>

          {/* Target Change Range */}
          <div>
            <label className="text-white/80 text-xs mb-1 block">Target Change %</label>
            <div className="flex gap-2">
              <input
                type="number"
                placeholder="Min"
                value={minTargetChange}
                onChange={(e) => setMinTargetChange(Number(e.target.value))}
                className="w-full px-2 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm placeholder-white/40 focus:ring-2 focus:ring-purple-500/50 focus:border-purple-500/50 outline-none transition-all duration-200"
                min="0"
                max="50"
                step="0.5"
              />
              <input
                type="number"
                placeholder="Max"
                value={maxTargetChange}
                onChange={(e) => setMaxTargetChange(Number(e.target.value))}
                className="w-full px-2 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm placeholder-white/40 focus:ring-2 focus:ring-purple-500/50 focus:border-purple-500/50 outline-none transition-all duration-200"
                min="0"
                max="50"
                step="0.5"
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
                className="flex-1 px-2 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm focus:ring-2 focus:ring-purple-500/50 focus:border-purple-500/50 outline-none transition-all duration-200"
              >
                <option value="btst_score" className="bg-gray-800">BTST Score</option>
                <option value="technical_score" className="bg-gray-800">Technical Score</option>
                <option value="target_change_pct" className="bg-gray-800">Target Change %</option>
                <option value="volume_score" className="bg-gray-800">Volume Score</option>
                <option value="momentum_score" className="bg-gray-800">Momentum Score</option>
                <option value="conservative_probability" className="bg-gray-800">Probability</option>
                <option value="symbol" className="bg-gray-800">Symbol</option>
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
            Showing {filteredAndSortedStocks.length} BTST opportunities of {stocks.length} analyzed stocks
            {searchTerm && ` • Search: "${searchTerm}"`}
            {riskLevelFilter !== 'ALL' && ` • Risk: ${riskLevelFilter}`}
            {(minScore > 0 || maxScore < 100) && ` • Score: ${minScore}-${maxScore}`}
            {(minTargetChange > 0 || maxTargetChange < 50) && ` • Target: ${minTargetChange}%-${maxTargetChange}%`}
          </span>
          {(searchTerm || riskLevelFilter !== 'ALL' || minScore > 0 || maxScore < 100 || minTargetChange > 0 || maxTargetChange < 50) && (
            <button
              onClick={() => {
                setSearchTerm('')
                setRiskLevelFilter('ALL')
                setMinScore(60)
                setMaxScore(100)
                setMinTargetChange(2)
                setMaxTargetChange(20)
              }}
              className="text-purple-400 hover:text-purple-300 transition-colors"
            >
              Reset Filters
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
                  <th className="text-center p-3 text-white/80 font-medium">BTST Score</th>
                  <th className="text-center p-3 text-white/80 font-medium">Tech Score</th>
                  <th className="text-center p-3 text-white/80 font-medium">Scenario</th>
                  <th className="text-center p-3 text-white/80 font-medium">Risk</th>
                  <th className="text-center p-3 text-white/80 font-medium">Price Momentum</th>
                  <th className="text-right p-3 text-white/80 font-medium">Current ₹</th>
                  <th className="text-right p-3 text-white/80 font-medium">Target ₹</th>
                  <th className="text-center p-3 text-white/80 font-medium">Target %</th>
                  <th className="text-center p-3 text-white/80 font-medium">Probability</th>
                  <th className="text-center p-3 text-white/80 font-medium">Volume</th>
                  <th className="text-center p-3 text-white/80 font-medium">Momentum</th>
                </tr>
              </thead>
              <tbody>
                {filteredAndSortedStocks.map((stock, index) => (
                  <tr
                    key={stock.symbol}
                    className="border-b border-white/5 hover:bg-white/5 transition-colors duration-200"
                  >
                    <td className="p-3">
                      <div className="flex items-center space-x-2">
                        <span className="text-lg">🚀</span>
                        <span className="text-white font-medium">{stock.symbol}</span>
                        <span className="text-xs text-white/40">#{index + 1}</span>
                      </div>
                    </td>
                    <td className="p-3 text-center">
                      <span className={`font-bold ${getBTSTScoreColor(stock.btst_score)}`}>
                        {stock.btst_score}
                      </span>
                    </td>
                    <td className="p-3 text-center">
                      <span className={`font-medium ${getScoreColor(stock.technical_score)}`}>
                        {stock.technical_score}
                      </span>
                    </td>
                    <td className="p-3 text-center">
                      <span className={`text-xs px-2 py-1 rounded-full border font-medium ${getScenarioColor(stock.scenario)}`}>
                        {stock.scenario}
                      </span>
                    </td>
                    <td className="p-3 text-center">
                      <span className={`text-xs px-2 py-1 rounded-full border font-medium ${getRiskLevelColor(stock.risk_level)}`}>
                        {stock.risk_level}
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
                      ₹{stock.conservative_price.toLocaleString('en-IN', { maximumFractionDigits: 2 })}
                    </td>
                    <td className="p-3 text-center">
                      <span className={`font-bold ${getTargetChangeColor(stock.target_change_pct)}`}>
                        +{stock.target_change_pct.toFixed(2)}%
                      </span>
                    </td>
                    <td className="p-3 text-center">
                      <span className="text-blue-400 font-medium">
                        {stock.conservative_probability.toFixed(1)}%
                      </span>
                    </td>
                    <td className="p-3 text-center">
                      <span className={`font-medium ${getScoreColor(stock.volume_score)}`}>
                        {stock.volume_score}
                      </span>
                    </td>
                    <td className="p-3 text-center">
                      <span className={`font-medium ${getScoreColor(stock.momentum_score)}`}>
                        {stock.momentum_score}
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
              <h3 className="text-lg font-medium text-white mb-2">No BTST Opportunities Found</h3>
              <p className="text-white/60 text-sm mb-4">Try adjusting your filters to see more results</p>
            </div>
          </div>
        ) : !loading && (
          <div className="flex-1 flex items-center justify-center p-8">
            <div className="text-center">
              <div className="text-4xl mb-4">🚀</div>
              <h3 className="text-lg font-medium text-white mb-2">Ready to Find BTST Opportunities</h3>
              <p className="text-white/60 text-sm mb-4">Click "Find BTST Stocks" to scan for short-term trading opportunities</p>
            </div>
          </div>
        )}
      </div>

      {/* Summary Stats */}
      {filteredAndSortedStocks.length > 0 && (
        <div className="p-4 border-t border-white/10 bg-black/20">
          <div className="grid grid-cols-7 gap-3 text-center">
            <div>
              <div className="text-lg font-bold text-purple-400">
                {filteredAndSortedStocks.length}
              </div>
              <div className="text-xs text-white/60">BTST Stocks</div>
            </div>
            <div>
              <div className="text-lg font-bold text-green-400">
                {(filteredAndSortedStocks.reduce((sum, s) => sum + s.btst_score, 0) / filteredAndSortedStocks.length).toFixed(1)}
              </div>
              <div className="text-xs text-white/60">Avg BTST</div>
            </div>
            <div>
              <div className="text-lg font-bold text-blue-400">
                {(filteredAndSortedStocks.reduce((sum, s) => sum + s.target_change_pct, 0) / filteredAndSortedStocks.length).toFixed(2)}%
              </div>
              <div className="text-xs text-white/60">Avg Target</div>
            </div>
            <div>
              <div className="text-lg font-bold text-yellow-400">
                {filteredAndSortedStocks.filter(s => s.risk_level === 'LOW').length}
              </div>
              <div className="text-xs text-white/60">Low Risk</div>
            </div>
            <div>
              <div className="text-lg font-bold text-emerald-400">
                {filteredAndSortedStocks.filter(s => s.btst_score >= 80).length}
              </div>
              <div className="text-xs text-white/60">High Score</div>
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