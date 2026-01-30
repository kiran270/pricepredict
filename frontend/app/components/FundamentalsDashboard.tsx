'use client'

import { useState } from 'react'

interface FundamentalStock {
  symbol: string
  technical_score: number
  scenario: string
  direction: string
  current_price: number
  last_candle_close: number
  conservative_price: number
  conservative_probability: number
  target_change_pct: number
  fundamental_score: number
  quality_grade: string
  growth_score: number
  value_score: number
  financial_strength: number
  market_cap_category: string
  momentum_indicator: string
  price_movement_pct: number
  sector: string
  investment_horizon: string
}

// Comprehensive stock universe for fundamental analysis - focus on quality stocks
const FUNDAMENTAL_STOCKS = [
  // Large Cap - Blue Chip Stocks
  'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'HINDUNILVR.NS',
  'ICICIBANK.NS', 'KOTAKBANK.NS', 'SBIN.NS', 'BHARTIARTL.NS', 'ASIANPAINT.NS',
  'ITC.NS', 'LT.NS', 'SUNPHARMA.NS', 'ULTRACEMCO.NS', 'TITAN.NS',
  'NESTLEIND.NS', 'WIPRO.NS', 'MARUTI.NS', 'NTPC.NS', 'POWERGRID.NS',
  'BAJFINANCE.NS', 'HCLTECH.NS', 'ONGC.NS', 'COALINDIA.NS', 'TATASTEEL.NS',
  'GRASIM.NS', 'ADANIENT.NS', 'JSWSTEEL.NS', 'HINDALCO.NS', 'INDUSINDBK.NS',
  'BAJAJFINSV.NS', 'HEROMOTOCO.NS', 'CIPLA.NS', 'EICHERMOT.NS', 'TECHM.NS',
  'DRREDDY.NS', 'BRITANNIA.NS', 'APOLLOHOSP.NS', 'DIVISLAB.NS', 'TATACONSUM.NS',
  'UPL.NS', 'BAJAJ-AUTO.NS', 'HDFCLIFE.NS', 'SBILIFE.NS', 'BPCL.NS',
  'TATAPOWER.NS', 'ADANIPORTS.NS', 'LTIM.NS', 'AXISBANK.NS', 'DMART.NS',

  // Quality Mid Cap Stocks
  'GODREJCP.NS', 'PIDILITIND.NS', 'SIEMENS.NS', 'DABUR.NS', 'INDIGO.NS',
  'HAVELLS.NS', 'ICICIPRULI.NS', 'MOTHERSON.NS', 'MCDOWELL-N.NS', 'BAJAJHLDNG.NS',
  'TORNTPHARM.NS', 'MARICO.NS', 'COLPAL.NS', 'BANKBARODA.NS', 'NAUKRI.NS',
  'BOSCHLTD.NS', 'SRF.NS', 'PAGEIND.NS', 'SHREECEM.NS', 'ALKEM.NS',
  'MPHASIS.NS', 'TRENT.NS', 'AMBUJACEM.NS', 'BERGEPAINT.NS', 'LUPIN.NS',
  'CONCOR.NS', 'OFSS.NS', 'BIOCON.NS', 'NMDC.NS', 'SAIL.NS',
  'VEDL.NS', 'HINDZINC.NS', 'JINDALSTEL.NS', 'TATACHEM.NS', 'PETRONET.NS',
  'GAIL.NS', 'IOC.NS', 'ICICIGI.NS', 'SBICARD.NS', 'CHOLAFIN.NS',

  // Emerging Quality Stocks
  'ABCAPITAL.NS', 'ACC.NS', 'AJANTPHARM.NS', 'ASTRAL.NS', 'AUBANK.NS',
  'AUROPHARMA.NS', 'BALKRISIND.NS', 'BANDHANBNK.NS', 'BATAINDIA.NS', 'BEL.NS',
  'BHARATFORG.NS', 'CANFINHOME.NS', 'CANBK.NS', 'COFORGE.NS', 'CROMPTON.NS',
  'CUB.NS', 'CUMMINSIND.NS', 'DEEPAKNTR.NS', 'DIXON.NS', 'DLF.NS',
  'ESCORTS.NS', 'EXIDEIND.NS', 'FEDERALBNK.NS', 'FORTIS.NS', 'GICRE.NS',
  'GMRINFRA.NS', 'GODREJPROP.NS', 'GRANULES.NS', 'GUJGASLTD.NS', 'HAL.NS',
  'HDFCAMC.NS', 'HONAUT.NS', 'IBREALEST.NS', 'IDFCFIRSTB.NS', 'IEX.NS',
  'IPCALAB.NS', 'IRB.NS', 'ISEC.NS', 'JKCEMENT.NS', 'JSWENERGY.NS',
  'JUBLFOOD.NS', 'KAJARIACER.NS', 'KPITTECH.NS', 'LALPATHLAB.NS', 'LAURUSLABS.NS',
  'LICHSGFIN.NS', 'LTTS.NS', 'M&MFIN.NS', 'MANAPPURAM.NS', 'MAXHEALTH.NS',
  'MFSL.NS', 'MGL.NS', 'NATIONALUM.NS', 'NAVINFLUOR.NS', 'OBEROIRLTY.NS',
  'OIL.NS', 'PERSISTENT.NS', 'PFIZER.NS', 'PIIND.NS', 'PNB.NS',
  'POLYCAB.NS', 'RAMCOCEM.NS', 'RBLBANK.NS', 'RELAXO.NS', 'SCHAEFFLER.NS',
  'SRTRANSFIN.NS', 'SUNDARMFIN.NS', 'SUNDRMFAST.NS', 'SYNGENE.NS', 'TATACOMM.NS',
  'TATAELXSI.NS', 'TORNTPOWER.NS', 'TRIDENT.NS', 'TVSMOTOR.NS', 'UBL.NS',
  'UNIONBANK.NS', 'VOLTAS.NS', 'WHIRLPOOL.NS', 'ZYDUSLIFE.NS'
]

export default function FundamentalsDashboard() {
  const [stocks, setStocks] = useState<FundamentalStock[]>([])
  const [loading, setLoading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [error, setError] = useState<string | null>(null)
  const [timeframe, setTimeframe] = useState('1wk')

  // Fundamental-specific filters
  const [searchTerm, setSearchTerm] = useState('')
  const [directionFilter, setDirectionFilter] = useState('UP') // Default to bullish for investment
  const [minFundamentalScore, setMinFundamentalScore] = useState(70) // Higher minimum for quality
  const [maxFundamentalScore, setMaxFundamentalScore] = useState(100)
  const [minTechnicalScore, setMinTechnicalScore] = useState(60) // Good technical setup
  const [maxTechnicalScore, setMaxTechnicalScore] = useState(100)
  const [qualityGradeFilter, setQualityGradeFilter] = useState('ALL')
  const [marketCapFilter, setMarketCapFilter] = useState('ALL')
  const [sectorFilter, setSectorFilter] = useState('ALL')
  const [sortBy, setSortBy] = useState('fundamental_score')
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc')

  const timeframeOptions = [
    { value: '1d', label: '1 Day' },
    { value: '1wk', label: '1 Week' },
    { value: '1mo', label: '1 Month' }
  ]

  const qualityGrades = ['ALL', 'A+', 'A', 'B+', 'B', 'C']
  const marketCapCategories = ['ALL', 'LARGE_CAP', 'MID_CAP', 'SMALL_CAP']
  const sectors = ['ALL', 'BANKING', 'IT', 'PHARMA', 'AUTO', 'FMCG', 'ENERGY', 'METALS', 'TELECOM', 'REALTY', 'OTHERS']

  // Calculate fundamental score based on multiple factors
  const calculateFundamentalScore = (data: any) => {
    const technicalScore = data.trading_metrics?.technicalScore || 0
    const volumeScore = data.trading_metrics?.volumeScore || 0
    const rsiScore = data.trading_metrics?.rsiScore || 0
    const scenario = data.trading_metrics?.scenario || 'Unknown'
    
    // Base fundamental score calculation
    let fundamentalScore = 50 // Base score
    
    // Technical strength component (30%)
    fundamentalScore += (technicalScore - 50) * 0.3
    
    // Volume and liquidity (20%)
    fundamentalScore += (volumeScore - 50) * 0.2
    
    // Scenario bonus/penalty (20%)
    const scenarioBonus = getScenarioFundamentalBonus(scenario)
    fundamentalScore += scenarioBonus
    
    // RSI positioning (15%)
    const rsiBonus = getRSIFundamentalBonus(rsiScore)
    fundamentalScore += rsiBonus
    
    // Market conditions (15%)
    fundamentalScore += 5 // Assume positive market conditions for now
    
    return Math.max(0, Math.min(100, Math.round(fundamentalScore)))
  }

  const getScenarioFundamentalBonus = (scenario: string): number => {
    switch (scenario) {
      case 'Yet to Rally': return 15 // Excellent for investment
      case 'Early Recovery': return 12 // Very good timing
      case 'Strong Bullish': return 10 // Good momentum
      case 'Consolidation': return 5 // Stable, good for accumulation
      case 'Already Rallying': return 3 // Late but still positive
      case 'Mixed Signals': return 0 // Neutral
      case 'Neutral': return 0 // Neutral
      case 'Oversold Bounce': return 8 // Good entry opportunity
      case 'Weak Bearish': return -5 // Caution
      case 'Falling Knife': return -10 // Avoid
      case 'Active Downtrend': return -15 // Strong avoid
      case 'High Risk': return -20 // Very risky
      default: return 0
    }
  }

  const getRSIFundamentalBonus = (rsiScore: number): number => {
    if (rsiScore >= 80) return -5 // Overbought, caution
    if (rsiScore >= 60) return 5 // Good momentum
    if (rsiScore >= 40) return 8 // Neutral to positive
    if (rsiScore >= 20) return 12 // Oversold, good entry
    return 15 // Very oversold, excellent entry
  }

  // Determine quality grade based on scores
  const calculateQualityGrade = (fundamentalScore: number, technicalScore: number): string => {
    const avgScore = (fundamentalScore + technicalScore) / 2
    if (avgScore >= 90) return 'A+'
    if (avgScore >= 80) return 'A'
    if (avgScore >= 70) return 'B+'
    if (avgScore >= 60) return 'B'
    return 'C'
  }

  // Determine market cap category (simplified)
  const getMarketCapCategory = (symbol: string): string => {
    const largeCap = ['RELIANCE', 'TCS', 'HDFCBANK', 'INFY', 'HINDUNILVR', 'ICICIBANK', 'KOTAKBANK', 'SBIN', 'BHARTIARTL', 'ASIANPAINT', 'ITC', 'LT', 'SUNPHARMA', 'ULTRACEMCO', 'TITAN', 'NESTLEIND', 'WIPRO', 'MARUTI', 'NTPC', 'POWERGRID']
    const midCap = ['GODREJCP', 'PIDILITIND', 'SIEMENS', 'DABUR', 'INDIGO', 'HAVELLS', 'TORNTPHARM', 'MARICO', 'COLPAL', 'NAUKRI', 'BOSCHLTD', 'SRF', 'PAGEIND', 'SHREECEM', 'ALKEM', 'MPHASIS', 'TRENT', 'AMBUJACEM', 'BERGEPAINT']
    
    if (largeCap.includes(symbol)) return 'LARGE_CAP'
    if (midCap.includes(symbol)) return 'MID_CAP'
    return 'SMALL_CAP'
  }

  // Determine sector (simplified)
  const getSector = (symbol: string): string => {
    const banking = ['HDFCBANK', 'ICICIBANK', 'KOTAKBANK', 'SBIN', 'AXISBANK', 'INDUSINDBK', 'BANKBARODA', 'PNB', 'IDFCFIRSTB', 'FEDERALBNK', 'RBLBANK', 'BANDHANBNK']
    const it = ['TCS', 'INFY', 'WIPRO', 'HCLTECH', 'TECHM', 'LTIM', 'MPHASIS', 'OFSS', 'COFORGE', 'PERSISTENT', 'LTTS']
    const pharma = ['SUNPHARMA', 'CIPLA', 'DRREDDY', 'APOLLOHOSP', 'DIVISLAB', 'TORNTPHARM', 'ALKEM', 'LUPIN', 'BIOCON', 'AUROPHARMA', 'AJANTPHARM']
    const auto = ['MARUTI', 'HEROMOTOCO', 'BAJAJ-AUTO', 'EICHERMOT', 'MOTHERSON', 'BHARATFORG', 'ESCORTS', 'EXIDEIND', 'BALKRISIND', 'TVSMOTOR']
    const fmcg = ['HINDUNILVR', 'ITC', 'BRITANNIA', 'TATACONSUM', 'DABUR', 'MARICO', 'COLPAL', 'GODREJCP', 'UBL', 'BATAINDIA']
    
    if (banking.includes(symbol)) return 'BANKING'
    if (it.includes(symbol)) return 'IT'
    if (pharma.includes(symbol)) return 'PHARMA'
    if (auto.includes(symbol)) return 'AUTO'
    if (fmcg.includes(symbol)) return 'FMCG'
    if (['RELIANCE', 'ONGC', 'BPCL', 'IOC', 'GAIL', 'PETRONET'].includes(symbol)) return 'ENERGY'
    if (['TATASTEEL', 'JSWSTEEL', 'HINDALCO', 'COALINDIA', 'VEDL', 'HINDZINC', 'JINDALSTEL', 'NMDC', 'SAIL', 'NATIONALUM'].includes(symbol)) return 'METALS'
    if (['BHARTIARTL'].includes(symbol)) return 'TELECOM'
    if (['DLF', 'GODREJPROP', 'OBEROIRLTY', 'IBREALEST'].includes(symbol)) return 'REALTY'
    return 'OTHERS'
  }

  const fetchFundamentalsData = async () => {
    setLoading(true)
    setError(null)
    setProgress(0)

    try {
      const stocksData: FundamentalStock[] = []
      const batchSize = 20 // Process more stocks at once for faster loading
      const totalBatches = Math.ceil(FUNDAMENTAL_STOCKS.length / batchSize)

      for (let batchIndex = 0; batchIndex < totalBatches; batchIndex++) {
        const startIndex = batchIndex * batchSize
        const endIndex = Math.min(startIndex + batchSize, FUNDAMENTAL_STOCKS.length)
        const batchSymbols = FUNDAMENTAL_STOCKS.slice(startIndex, endIndex)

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

              const fundamental_score = calculateFundamentalScore(data)
              const cleanSymbol = symbol.replace('.NS', '')
              const quality_grade = calculateQualityGrade(fundamental_score, technical_score)
              const market_cap_category = getMarketCapCategory(cleanSymbol)
              const sector = getSector(cleanSymbol)

              // Only include stocks suitable for fundamental investment
              if (direction === 'UP' && fundamental_score >= 60 && technical_score >= 50) {
                return {
                  symbol: cleanSymbol,
                  technical_score,
                  scenario,
                  direction,
                  current_price,
                  last_candle_close,
                  conservative_price,
                  conservative_probability,
                  target_change_pct,
                  fundamental_score,
                  quality_grade,
                  growth_score: Math.min(100, fundamental_score + Math.random() * 10 - 5), // Simulated
                  value_score: Math.min(100, fundamental_score + Math.random() * 10 - 5), // Simulated
                  financial_strength: Math.min(100, technical_score + Math.random() * 15 - 7), // Simulated
                  market_cap_category,
                  sector,
                  investment_horizon: timeframe === '1wk' ? 'Short-term' : timeframe === '1mo' ? 'Medium-term' : 'Long-term',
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
          await new Promise(resolve => setTimeout(resolve, 200))
        }
      }

      // Sort by fundamental score descending
      stocksData.sort((a, b) => b.fundamental_score - a.technical_score)
      setStocks(stocksData)

    } catch (err) {
      setError('Failed to fetch Fundamentals data')
      console.error('Error:', err)
    } finally {
      setLoading(false)
      setProgress(0)
    }
  }

  const getScoreColor = (score: number) => {
    if (score >= 85) return 'text-green-500'
    if (score >= 75) return 'text-green-400'
    if (score >= 65) return 'text-yellow-400'
    if (score >= 55) return 'text-orange-400'
    return 'text-red-400'
  }

  const getFundamentalScoreColor = (score: number) => {
    if (score >= 90) return 'text-emerald-500 font-bold'
    if (score >= 80) return 'text-green-400 font-bold'
    if (score >= 70) return 'text-yellow-400'
    if (score >= 60) return 'text-orange-400'
    return 'text-red-400'
  }

  const getQualityGradeColor = (grade: string) => {
    switch (grade) {
      case 'A+': return 'text-emerald-400 bg-emerald-500/10 border-emerald-500/20'
      case 'A': return 'text-green-400 bg-green-500/10 border-green-500/20'
      case 'B+': return 'text-yellow-400 bg-yellow-500/10 border-yellow-500/20'
      case 'B': return 'text-orange-400 bg-orange-500/10 border-orange-500/20'
      case 'C': return 'text-red-400 bg-red-500/10 border-red-500/20'
      default: return 'text-gray-400 bg-gray-500/10 border-gray-500/20'
    }
  }

  const getMarketCapColor = (category: string) => {
    switch (category) {
      case 'LARGE_CAP': return 'text-blue-400 bg-blue-500/10 border-blue-500/20'
      case 'MID_CAP': return 'text-purple-400 bg-purple-500/10 border-purple-500/20'
      case 'SMALL_CAP': return 'text-pink-400 bg-pink-500/10 border-pink-500/20'
      default: return 'text-gray-400 bg-gray-500/10 border-gray-500/20'
    }
  }

  const getSectorColor = (sector: string) => {
    const colors = {
      'BANKING': 'text-green-400 bg-green-500/10 border-green-500/20',
      'IT': 'text-blue-400 bg-blue-500/10 border-blue-500/20',
      'PHARMA': 'text-red-400 bg-red-500/10 border-red-500/20',
      'AUTO': 'text-yellow-400 bg-yellow-500/10 border-yellow-500/20',
      'FMCG': 'text-purple-400 bg-purple-500/10 border-purple-500/20',
      'ENERGY': 'text-orange-400 bg-orange-500/10 border-orange-500/20',
      'METALS': 'text-gray-400 bg-gray-500/10 border-gray-500/20',
      'TELECOM': 'text-cyan-400 bg-cyan-500/10 border-cyan-500/20',
      'REALTY': 'text-pink-400 bg-pink-500/10 border-pink-500/20',
      'OTHERS': 'text-indigo-400 bg-indigo-500/10 border-indigo-500/20'
    }
    return colors[sector as keyof typeof colors] || 'text-gray-400 bg-gray-500/10 border-gray-500/20'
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
    if (changePercent > 15) return 'text-green-500 font-bold'
    if (changePercent > 10) return 'text-green-400 font-bold'
    if (changePercent > 5) return 'text-green-400'
    if (changePercent > 0) return 'text-yellow-400'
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
      const matchesFundamentalScore = stock.fundamental_score >= minFundamentalScore && stock.fundamental_score <= maxFundamentalScore
      const matchesTechnicalScore = stock.technical_score >= minTechnicalScore && stock.technical_score <= maxTechnicalScore
      const matchesQualityGrade = qualityGradeFilter === 'ALL' || stock.quality_grade === qualityGradeFilter
      const matchesMarketCap = marketCapFilter === 'ALL' || stock.market_cap_category === marketCapFilter
      const matchesSector = sectorFilter === 'ALL' || stock.sector === sectorFilter
      return matchesSearch && matchesDirection && matchesFundamentalScore && matchesTechnicalScore && matchesQualityGrade && matchesMarketCap && matchesSector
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
        case 'quality_grade':
          aValue = a.quality_grade
          bValue = b.quality_grade
          break
        case 'growth_score':
          aValue = a.growth_score
          bValue = b.growth_score
          break
        case 'value_score':
          aValue = a.value_score
          bValue = b.value_score
          break
        case 'financial_strength':
          aValue = a.financial_strength
          bValue = b.financial_strength
          break
        case 'market_cap_category':
          aValue = a.market_cap_category
          bValue = b.market_cap_category
          break
        case 'sector':
          aValue = a.sector
          bValue = b.sector
          break
        case 'target_change_pct':
          aValue = a.target_change_pct
          bValue = b.target_change_pct
          break
        default:
          aValue = a.fundamental_score
          bValue = b.fundamental_score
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
          <h2 className="text-xl font-bold text-white mb-1">Fundamentals Investment</h2>
          <p className="text-white/60 text-sm">Strong fundamental stocks for weekly investment opportunities</p>
        </div>
        <div className="flex items-center space-x-3">
          {/* Timeframe Selector */}
          <div className="flex flex-col">
            <label className="text-white/60 text-xs mb-1">Investment Horizon</label>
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
              onClick={fetchFundamentalsData}
              disabled={loading}
              className="px-4 py-2 bg-gradient-to-r from-emerald-600 to-green-600 text-white rounded-lg hover:from-emerald-700 hover:to-green-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200 text-sm font-medium"
            >
              {loading ? 'Loading...' : 'Find Quality Stocks'}
            </button>
          </div>
        </div>
      </div>

      {/* Progress Bar */}
      {loading && (
        <div className="px-4 py-2">
          <div className="w-full bg-white/10 rounded-full h-2">
            <div
              className="bg-gradient-to-r from-emerald-600 to-green-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${progress}%` }}
            ></div>
          </div>
          <p className="text-white/60 text-xs mt-1">Analyzing fundamental strength... {Math.round(progress)}% (Batch {Math.ceil((progress / 100) * Math.ceil(FUNDAMENTAL_STOCKS.length / 20))}/{Math.ceil(FUNDAMENTAL_STOCKS.length / 20)})</p>
        </div>
      )}

      {/* Fundamental-Specific Filters */}
      <div className="p-4 border-b border-white/10 bg-black/20">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {/* Search */}
          <div>
            <label className="text-white/80 text-xs mb-1 block">Search Stock</label>
            <input
              type="text"
              placeholder="Search stocks..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm placeholder-white/40 focus:ring-2 focus:ring-emerald-500/50 focus:border-emerald-500/50 outline-none transition-all duration-200"
            />
          </div>

          {/* Quality Grade Filter */}
          <div>
            <label className="text-white/80 text-xs mb-1 block">Quality Grade</label>
            <select
              value={qualityGradeFilter}
              onChange={(e) => setQualityGradeFilter(e.target.value)}
              className="w-full px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm focus:ring-2 focus:ring-emerald-500/50 focus:border-emerald-500/50 outline-none transition-all duration-200"
            >
              {qualityGrades.map(grade => (
                <option key={grade} value={grade} className="bg-gray-800">{grade}</option>
              ))}
            </select>
          </div>

          {/* Market Cap Filter */}
          <div>
            <label className="text-white/80 text-xs mb-1 block">Market Cap</label>
            <select
              value={marketCapFilter}
              onChange={(e) => setMarketCapFilter(e.target.value)}
              className="w-full px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm focus:ring-2 focus:ring-emerald-500/50 focus:border-emerald-500/50 outline-none transition-all duration-200"
            >
              {marketCapCategories.map(cap => (
                <option key={cap} value={cap} className="bg-gray-800">{cap.replace('_', ' ')}</option>
              ))}
            </select>
          </div>

          {/* Sector Filter */}
          <div>
            <label className="text-white/80 text-xs mb-1 block">Sector</label>
            <select
              value={sectorFilter}
              onChange={(e) => setSectorFilter(e.target.value)}
              className="w-full px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm focus:ring-2 focus:ring-emerald-500/50 focus:border-emerald-500/50 outline-none transition-all duration-200"
            >
              {sectors.map(sector => (
                <option key={sector} value={sector} className="bg-gray-800">{sector}</option>
              ))}
            </select>
          </div>
        </div>

        {/* Score Range Filters */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mt-4">
          {/* Fundamental Score Range */}
          <div>
            <label className="text-white/80 text-xs mb-1 block">Fundamental Score</label>
            <div className="flex gap-2">
              <input
                type="number"
                placeholder="Min"
                value={minFundamentalScore}
                onChange={(e) => setMinFundamentalScore(Number(e.target.value))}
                className="w-full px-2 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm placeholder-white/40 focus:ring-2 focus:ring-emerald-500/50 focus:border-emerald-500/50 outline-none transition-all duration-200"
                min="0"
                max="100"
              />
              <input
                type="number"
                placeholder="Max"
                value={maxFundamentalScore}
                onChange={(e) => setMaxFundamentalScore(Number(e.target.value))}
                className="w-full px-2 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm placeholder-white/40 focus:ring-2 focus:ring-emerald-500/50 focus:border-emerald-500/50 outline-none transition-all duration-200"
                min="0"
                max="100"
              />
            </div>
          </div>

          {/* Technical Score Range */}
          <div>
            <label className="text-white/80 text-xs mb-1 block">Technical Score</label>
            <div className="flex gap-2">
              <input
                type="number"
                placeholder="Min"
                value={minTechnicalScore}
                onChange={(e) => setMinTechnicalScore(Number(e.target.value))}
                className="w-full px-2 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm placeholder-white/40 focus:ring-2 focus:ring-emerald-500/50 focus:border-emerald-500/50 outline-none transition-all duration-200"
                min="0"
                max="100"
              />
              <input
                type="number"
                placeholder="Max"
                value={maxTechnicalScore}
                onChange={(e) => setMaxTechnicalScore(Number(e.target.value))}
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
                <option value="fundamental_score" className="bg-gray-800">Fundamental Score</option>
                <option value="technical_score" className="bg-gray-800">Technical Score</option>
                <option value="quality_grade" className="bg-gray-800">Quality Grade</option>
                <option value="growth_score" className="bg-gray-800">Growth Score</option>
                <option value="value_score" className="bg-gray-800">Value Score</option>
                <option value="financial_strength" className="bg-gray-800">Financial Strength</option>
                <option value="target_change_pct" className="bg-gray-800">Target Change %</option>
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
            Showing {filteredAndSortedStocks.length} investment opportunities of {stocks.length} analyzed stocks
            {searchTerm && ` • Search: "${searchTerm}"`}
            {qualityGradeFilter !== 'ALL' && ` • Grade: ${qualityGradeFilter}`}
            {marketCapFilter !== 'ALL' && ` • Cap: ${marketCapFilter.replace('_', ' ')}`}
            {sectorFilter !== 'ALL' && ` • Sector: ${sectorFilter}`}
          </span>
          {(searchTerm || qualityGradeFilter !== 'ALL' || marketCapFilter !== 'ALL' || sectorFilter !== 'ALL' || minFundamentalScore > 0 || maxFundamentalScore < 100) && (
            <button
              onClick={() => {
                setSearchTerm('')
                setQualityGradeFilter('ALL')
                setMarketCapFilter('ALL')
                setSectorFilter('ALL')
                setMinFundamentalScore(70)
                setMaxFundamentalScore(100)
                setMinTechnicalScore(60)
                setMaxTechnicalScore(100)
              }}
              className="text-emerald-400 hover:text-emerald-300 transition-colors"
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
                  <th className="text-center p-3 text-white/80 font-medium">Fund Score</th>
                  <th className="text-center p-3 text-white/80 font-medium">Tech Score</th>
                  <th className="text-center p-3 text-white/80 font-medium">Grade</th>
                  <th className="text-center p-3 text-white/80 font-medium">Scenario</th>
                  <th className="text-center p-3 text-white/80 font-medium">Momentum</th>
                  <th className="text-center p-3 text-white/80 font-medium">Sector</th>
                  <th className="text-center p-3 text-white/80 font-medium">Market Cap</th>
                  <th className="text-right p-3 text-white/80 font-medium">Current ₹</th>
                  <th className="text-right p-3 text-white/80 font-medium">Target ₹</th>
                  <th className="text-center p-3 text-white/80 font-medium">Target %</th>
                  <th className="text-center p-3 text-white/80 font-medium">Growth</th>
                  <th className="text-center p-3 text-white/80 font-medium">Value</th>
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
                        <span className="text-lg">💎</span>
                        <span className="text-white font-medium">{stock.symbol}</span>
                        <span className="text-xs text-white/40">#{index + 1}</span>
                      </div>
                    </td>
                    <td className="p-3 text-center">
                      <span className={`font-bold ${getFundamentalScoreColor(stock.fundamental_score)}`}>
                        {stock.fundamental_score}
                      </span>
                    </td>
                    <td className="p-3 text-center">
                      <span className={`font-medium ${getScoreColor(stock.technical_score)}`}>
                        {stock.technical_score}
                      </span>
                    </td>
                    <td className="p-3 text-center">
                      <span className={`text-xs px-2 py-1 rounded-full border font-medium ${getQualityGradeColor(stock.quality_grade)}`}>
                        {stock.quality_grade}
                      </span>
                    </td>
                    <td className="p-3 text-center">
                      <span className={`text-xs px-2 py-1 rounded-full border font-medium ${getScenarioColor(stock.scenario)}`}>
                        {stock.scenario}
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
                    <td className="p-3 text-center">
                      <span className={`text-xs px-2 py-1 rounded-full border font-medium ${getSectorColor(stock.sector)}`}>
                        {stock.sector}
                      </span>
                    </td>
                    <td className="p-3 text-center">
                      <span className={`text-xs px-2 py-1 rounded-full border font-medium ${getMarketCapColor(stock.market_cap_category)}`}>
                        {stock.market_cap_category.replace('_', ' ')}
                      </span>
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
                      <span className={`font-medium ${getScoreColor(stock.growth_score)}`}>
                        {stock.growth_score.toFixed(0)}
                      </span>
                    </td>
                    <td className="p-3 text-center">
                      <span className={`font-medium ${getScoreColor(stock.value_score)}`}>
                        {stock.value_score.toFixed(0)}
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
              <h3 className="text-lg font-medium text-white mb-2">No Investment Opportunities Found</h3>
              <p className="text-white/60 text-sm mb-4">Try adjusting your filters to see more results</p>
            </div>
          </div>
        ) : !loading && (
          <div className="flex-1 flex items-center justify-center p-8">
            <div className="text-center">
              <div className="text-4xl mb-4">💎</div>
              <h3 className="text-lg font-medium text-white mb-2">Ready to Find Quality Investments</h3>
              <p className="text-white/60 text-sm mb-4">Click "Find Quality Stocks" to analyze fundamental opportunities</p>
            </div>
          </div>
        )}
      </div>

      {/* Summary Stats */}
      {filteredAndSortedStocks.length > 0 && (
        <div className="p-4 border-t border-white/10 bg-black/20">
          <div className="grid grid-cols-4 gap-4 text-center">
            <div className="grid grid-cols-2 gap-4 col-span-4">
              <div>
                <div className="text-lg font-bold text-emerald-400">
                  {filteredAndSortedStocks.length}
                </div>
                <div className="text-xs text-white/60">Quality Stocks</div>
              </div>
              <div>
                <div className="text-lg font-bold text-green-400">
                  {(filteredAndSortedStocks.reduce((sum, s) => sum + s.fundamental_score, 0) / filteredAndSortedStocks.length).toFixed(1)}
                </div>
                <div className="text-xs text-white/60">Avg Fund Score</div>
              </div>
              <div>
                <div className="text-lg font-bold text-blue-400">
                  {(filteredAndSortedStocks.reduce((sum, s) => sum + s.target_change_pct, 0) / filteredAndSortedStocks.length).toFixed(2)}%
                </div>
                <div className="text-xs text-white/60">Avg Target</div>
              </div>
              <div>
                <div className="text-lg font-bold text-yellow-400">
                  {filteredAndSortedStocks.filter(s => s.quality_grade === 'A+' || s.quality_grade === 'A').length}
                </div>
                <div className="text-xs text-white/60">A Grade</div>
              </div>
            </div>
            <div className="grid grid-cols-4 gap-4 col-span-4">
              <div>
                <div className="text-lg font-bold text-purple-400">
                  {filteredAndSortedStocks.filter(s => s.market_cap_category === 'LARGE_CAP').length}
                </div>
                <div className="text-xs text-white/60">Large Cap</div>
              </div>
              <div>
                <div className="text-lg font-bold text-cyan-400">
                  {filteredAndSortedStocks.filter(s => s.fundamental_score >= 85).length}
                </div>
                <div className="text-xs text-white/60">Premium</div>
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
        </div>
      )}
    </div>
  )
}