'use client'

import { useState } from 'react'

interface CryptoStock {
  symbol: string
  technical_score: number
  direction: string
  current_price: number
  last_candle_close: number
  conservative_price: number
  conservative_probability: number
  target_change_pct: number
}

const CryptoDashboard = () => {
  const [stocks, setStocks] = useState<CryptoStock[]>([])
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

  // Comprehensive cryptocurrency list - 150+ major cryptocurrencies
  const CRYPTO_SYMBOLS = [
    // Top 10 Market Cap
    'BTC-USD', 'ETH-USD', 'BNB-USD', 'XRP-USD', 'ADA-USD',
    'SOL-USD', 'DOGE-USD', 'DOT-USD', 'AVAX-USD', 'SHIB-USD',
    
    // Major Layer 1 Blockchains
    'MATIC-USD', 'LTC-USD', 'ATOM-USD', 'NEAR-USD', 'FTM-USD',
    'ALGO-USD', 'HBAR-USD', 'ICP-USD', 'EGLD-USD', 'FLOW-USD',
    'ROSE-USD', 'ONE-USD', 'HARMONY-USD', 'KAVA-USD', 'CELO-USD',
    'MINA-USD', 'ZIL-USD', 'QTUM-USD', 'WAVES-USD', 'KSM-USD',
    
    // DeFi Tokens
    'UNI-USD', 'LINK-USD', 'AAVE-USD', 'MKR-USD', 'COMP-USD',
    'SUSHI-USD', 'CRV-USD', 'YFI-USD', 'SNX-USD', 'BAL-USD',
    'CAKE-USD', 'ALPHA-USD', 'RUNE-USD', 'KAVA-USD', 'OSMO-USD',
    'DYDX-USD', 'GMX-USD', 'JOE-USD', 'SPELL-USD', 'CVX-USD',
    
    // Layer 2 & Scaling Solutions
    'ARB-USD', 'OP-USD', 'LRC-USD', 'IMX-USD', 'STRK-USD',
    'METIS-USD', 'BOBA-USD', 'CELR-USD', 'SKL-USD', 'CTSI-USD',
    
    // Meme Coins & Community Tokens
    'PEPE-USD', 'FLOKI-USD', 'BONK-USD', 'WIF-USD', 'BOME-USD',
    'MEME-USD', 'WOJAK-USD', 'TURBO-USD', 'LADYS-USD', 'PEPE2-USD',
    'BABYDOGE-USD', 'ELON-USD', 'KISHU-USD', 'AKITA-USD', 'HOGE-USD',
    
    // AI & Machine Learning
    'FET-USD', 'AGIX-USD', 'OCEAN-USD', 'RLC-USD', 'NMR-USD',
    'CTXC-USD', 'DBC-USD', 'AGI-USD', 'MATRIX-USD', 'EFFECT-USD',
    
    // Gaming & Metaverse
    'AXS-USD', 'SAND-USD', 'MANA-USD', 'ENJ-USD', 'GALA-USD',
    'ILV-USD', 'ALICE-USD', 'TLM-USD', 'SLP-USD', 'GHST-USD',
    'RADIO-USD', 'STARL-USD', 'UFO-USD', 'NFTB-USD', 'REVV-USD',
    
    // Privacy Coins
    'XMR-USD', 'ZEC-USD', 'DASH-USD', 'SCRT-USD', 'BEAM-USD',
    'GRIN-USD', 'FIRO-USD', 'ARRR-USD', 'DERO-USD', 'OXEN-USD',
    
    // Established Altcoins
    'XLM-USD', 'BCH-USD', 'VET-USD', 'XTZ-USD', 'EOS-USD',
    'TRX-USD', 'ETC-USD', 'BSV-USD', 'NEO-USD', 'IOTA-USD',
    'ONT-USD', 'ICX-USD', 'ZRX-USD', 'BAT-USD', 'REP-USD',
    
    // Enterprise & Business
    'HBAR-USD', 'VET-USD', 'IOTA-USD', 'XDC-USD', 'TFUEL-USD',
    'HOT-USD', 'ANKR-USD', 'LTO-USD', 'VIDT-USD', 'TRAC-USD',
    
    // Oracles & Data
    'LINK-USD', 'BAND-USD', 'TRB-USD', 'API3-USD', 'DIA-USD',
    'FLUX-USD', 'ERG-USD', 'NEST-USD', 'DOS-USD', 'RAZOR-USD',
    
    // Storage & Infrastructure
    'FIL-USD', 'AR-USD', 'STORJ-USD', 'SC-USD', 'BTT-USD',
    'SAFE-USD', 'OPACITY-USD', 'BURST-USD', 'MASS-USD', 'SWTH-USD',
    
    // New & Trending (2023-2024)
    'SUI-USD', 'APT-USD', 'SEI-USD', 'TIA-USD', 'JUP-USD',
    'PYTH-USD', 'WLD-USD', 'ORDI-USD', 'SATS-USD', 'RATS-USD',
    'BLUR-USD', 'ID-USD', 'ARK-USD', 'MAGIC-USD', 'RDNT-USD',
    
    // Stablecoins & Wrapped Assets
    'USDT-USD', 'USDC-USD', 'BUSD-USD', 'DAI-USD', 'TUSD-USD',
    'WBTC-USD', 'WETH-USD', 'STETH-USD', 'FRAX-USD', 'LUSD-USD',
    
    // Cross-Chain & Interoperability
    'DOT-USD', 'ATOM-USD', 'RUNE-USD', 'REN-USD', 'POLY-USD',
    'CELR-USD', 'CBRIDGE-USD', 'SYNAPSE-USD', 'MULTI-USD', 'ROUTE-USD',
    
    // Social & Creator Economy
    'CHZ-USD', 'AUDIO-USD', 'RALLY-USD', 'WHALE-USD', 'CREATOR-USD',
    'SOCIAL-USD', 'MASK-USD', 'DESO-USD', 'LENS-USD', 'CYBER-USD',
    
    // Real World Assets & Commodities
    'PAXG-USD', 'DGX-USD', 'CACHE-USD', 'RWA-USD', 'GOLD-USD',
    'SILVER-USD', 'OIL-USD', 'COMMODITY-USD', 'REAL-USD', 'ASSET-USD'
  ]

  const fetchCryptoData = async () => {
    setLoading(true)
    setError('')
    setProgress(0)
    
    try {
      const stocksData: CryptoStock[] = []
      const batchSize = 10 // Process 10 cryptos at a time for better performance
      const totalBatches = Math.ceil(CRYPTO_SYMBOLS.length / batchSize)
      
      for (let batchIndex = 0; batchIndex < totalBatches; batchIndex++) {
        const startIndex = batchIndex * batchSize
        const endIndex = Math.min(startIndex + batchSize, CRYPTO_SYMBOLS.length)
        const batchSymbols = CRYPTO_SYMBOLS.slice(startIndex, endIndex)
        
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
                symbol: symbol.replace('-USD', ''),
                technical_score,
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
      
      // Sort by technical score descending and remove any duplicates
      const uniqueStocksData = stocksData.reduce((acc, current) => {
        const existingStock = acc.find(stock => stock.symbol === current.symbol)
        if (!existingStock) {
          acc.push(current)
        }
        return acc
      }, [] as CryptoStock[])
      
      uniqueStocksData.sort((a, b) => b.technical_score - a.technical_score)
      setStocks(uniqueStocksData)
      
    } catch (err) {
      setError('Failed to fetch crypto data')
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

  const getDirectionColor = (direction: string) => {
    return direction === 'UP' ? 'text-green-400' : direction === 'DOWN' ? 'text-red-400' : 'text-gray-400'
  }

  const getTargetChangeColor = (changePercent: number) => {
    if (changePercent > 5) return 'text-green-500 font-bold'
    if (changePercent > 0) return 'text-green-400'
    if (changePercent < -5) return 'text-red-500 font-bold'
    if (changePercent < 0) return 'text-red-400'
    return 'text-gray-400'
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
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-white/10">
        <div>
          <h2 className="text-xl font-bold text-white mb-1">Crypto Analysis</h2>
          <p className="text-white/60 text-sm">150+ major cryptocurrencies technical analysis</p>
        </div>
        
        <div className="flex items-end gap-3">
          {/* Timeframe Selector */}
          <div className="flex flex-col">
            <label className="text-white/80 text-xs mb-1">Timeframe</label>
            <select
              value={timeframe}
              onChange={(e) => setTimeframe(e.target.value)}
              className="px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500/50 outline-none transition-all duration-200"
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
              onClick={fetchCryptoData}
              disabled={loading}
              className="px-4 py-2 bg-gradient-to-r from-orange-600 to-yellow-600 text-white rounded-lg hover:from-orange-700 hover:to-yellow-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200 text-sm font-medium"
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
              className="bg-gradient-to-r from-orange-600 to-yellow-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${progress}%` }}
            ></div>
          </div>
          <p className="text-white/60 text-xs mt-1">Loading {timeframeOptions.find(t => t.value === timeframe)?.label} crypto data... {Math.round(progress)}% (Batch {Math.ceil((progress / 100) * Math.ceil(CRYPTO_SYMBOLS.length / 10))}/{Math.ceil(CRYPTO_SYMBOLS.length / 10)})</p>
        </div>
      )}

      {/* Filters */}
      <div className="p-4 border-b border-white/10 bg-black/20">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {/* Search */}
          <div>
            <label className="text-white/80 text-xs mb-1 block">Search Crypto</label>
            <input
              type="text"
              placeholder="Search crypto..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm placeholder-white/40 focus:ring-2 focus:ring-orange-500/50 focus:border-orange-500/50 outline-none transition-all duration-200"
            />
          </div>

          {/* Direction Filter */}
          <div>
            <label className="text-white/80 text-xs mb-1 block">Direction</label>
            <select
              value={directionFilter}
              onChange={(e) => setDirectionFilter(e.target.value)}
              className="w-full px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm focus:ring-2 focus:ring-orange-500/50 focus:border-orange-500/50 outline-none transition-all duration-200"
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
                className="w-full px-2 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm placeholder-white/40 focus:ring-2 focus:ring-orange-500/50 focus:border-orange-500/50 outline-none transition-all duration-200"
                min="0"
                max="100"
              />
              <input
                type="number"
                placeholder="Max"
                value={maxScore}
                onChange={(e) => setMaxScore(Number(e.target.value))}
                className="w-full px-2 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm placeholder-white/40 focus:ring-2 focus:ring-orange-500/50 focus:border-orange-500/50 outline-none transition-all duration-200"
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
                className="flex-1 px-2 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm focus:ring-2 focus:ring-orange-500/50 focus:border-orange-500/50 outline-none transition-all duration-200"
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
            Showing {filteredAndSortedStocks.length} of {stocks.length} cryptos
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
              className="text-orange-400 hover:text-orange-300 transition-colors"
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
                  <th className="text-left p-3 text-white/80 font-medium">Crypto</th>
                  <th className="text-center p-3 text-white/80 font-medium">Score</th>
                  <th className="text-center p-3 text-white/80 font-medium">Direction</th>
                  <th className="text-right p-3 text-white/80 font-medium">Current $</th>
                  <th className="text-right p-3 text-white/80 font-medium">Last Close $</th>
                  <th className="text-right p-3 text-white/80 font-medium">
                    Target $ 
                    <span className="text-xs text-orange-400 ml-1">
                      ({timeframeOptions.find(t => t.value === timeframe)?.label})
                    </span>
                  </th>
                  <th className="text-center p-3 text-white/80 font-medium">Probability</th>
                  <th className="text-center p-3 text-white/80 font-medium">Target Change %</th>
                </tr>
              </thead>
              <tbody>
                {filteredAndSortedStocks.map((stock, index) => (
                  <tr key={stock.symbol} className="border-b border-white/5 hover:bg-white/5 transition-colors">
                    <td className="p-3">
                      <div className="flex items-center gap-2">
                        <span className="text-lg">₿</span>
                        <span className="font-medium text-white">{stock.symbol}</span>
                      </div>
                    </td>
                    <td className="text-center p-3">
                      <span className={`font-bold ${getScoreColor(stock.technical_score)}`}>
                        {stock.technical_score.toFixed(0)}
                      </span>
                    </td>
                    <td className="text-center p-3">
                      <span className={`font-medium ${getDirectionColor(stock.direction)}`}>
                        {stock.direction}
                      </span>
                    </td>
                    <td className="text-right p-3 text-white font-mono">
                      ${stock.current_price.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 6 })}
                    </td>
                    <td className="text-right p-3 text-white font-mono">
                      ${stock.last_candle_close.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 6 })}
                    </td>
                    <td className="text-right p-3 text-white font-mono">
                      ${stock.conservative_price.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 6 })}
                    </td>
                    <td className="text-center p-3">
                      <span className="text-blue-400 font-medium">
                        {stock.conservative_probability.toFixed(0)}%
                      </span>
                    </td>
                    <td className="text-center p-3">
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
        ) : (
          <div className="flex flex-col items-center justify-center h-64 text-center">
            <div className="text-6xl mb-4">₿</div>
            <h3 className="text-xl font-semibold text-white mb-2">No Crypto Data</h3>
            <p className="text-white/60 text-sm mb-4">Select timeframe and click "Refresh Data" to load crypto analysis</p>
          </div>
        )}
      </div>
    </div>
  )
}

export default CryptoDashboard