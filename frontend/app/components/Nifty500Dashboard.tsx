'use client'

import { useState, useEffect } from 'react'

interface NiftyStock {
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

const NIFTY500_SYMBOLS = [
  // Nifty 50 - Large Cap
  'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'HINDUNILVR.NS',
  'ICICIBANK.NS', 'KOTAKBANK.NS', 'SBIN.NS', 'BHARTIARTL.NS', 'ASIANPAINT.NS',
  'ITC.NS', 'AXISBANK.NS', 'LT.NS', 'DMART.NS', 'SUNPHARMA.NS',
  'ULTRACEMCO.NS', 'TITAN.NS', 'NESTLEIND.NS', 'WIPRO.NS', 'MARUTI.NS',
  'NTPC.NS', 'POWERGRID.NS', 'BAJFINANCE.NS', 'HCLTECH.NS', 'ONGC.NS',
  'COALINDIA.NS', 'TATASTEEL.NS', 'GRASIM.NS', 'ADANIENT.NS', 'JSWSTEEL.NS',
  'HINDALCO.NS', 'INDUSINDBK.NS', 'BAJAJFINSV.NS', 'HEROMOTOCO.NS', 'CIPLA.NS',
  'EICHERMOT.NS', 'TECHM.NS', 'DRREDDY.NS', 'BRITANNIA.NS', 'APOLLOHOSP.NS',
  'DIVISLAB.NS', 'TATACONSUM.NS', 'UPL.NS', 'BAJAJ-AUTO.NS', 'HDFCLIFE.NS',
  'SBILIFE.NS', 'BPCL.NS', 'TATAMOTORS.NS', 'ADANIPORTS.NS', 'LTIM.NS',

  // Nifty Next 50 - Large Cap
  'GODREJCP.NS', 'PIDILITIND.NS', 'SIEMENS.NS', 'DABUR.NS', 'INDIGO.NS',
  'HAVELLS.NS', 'ICICIPRULI.NS', 'MOTHERSON.NS', 'MCDOWELL-N.NS', 'BAJAJHLDNG.NS',
  'GLAND.NS', 'TORNTPHARM.NS', 'MARICO.NS', 'COLPAL.NS', 'BANKBARODA.NS',
  'NAUKRI.NS', 'BOSCHLTD.NS', 'SRF.NS', 'PAGEIND.NS', 'SHREECEM.NS',
  'ALKEM.NS', 'MPHASIS.NS', 'TRENT.NS', 'AMBUJACEM.NS', 'BERGEPAINT.NS',
  'LUPIN.NS', 'CONCOR.NS', 'OFSS.NS', 'MINDTREE.NS', 'CADILAHC.NS',
  'BIOCON.NS', 'NMDC.NS', 'SAIL.NS', 'VEDL.NS', 'HINDZINC.NS',
  'JINDALSTEL.NS', 'TATACHEM.NS', 'PETRONET.NS', 'GAIL.NS', 'IOC.NS',
  'ICICIGI.NS', 'SBICARD.NS', 'CHOLAFIN.NS', 'L&TFH.NS', 'MUTHOOTFIN.NS',
  'SHRIRAMFIN.NS', 'PFC.NS', 'RECLTD.NS', 'IRCTC.NS', 'ZOMATO.NS',

  // Mid Cap Stocks
  'ABCAPITAL.NS', 'ABFRL.NS', 'ACC.NS', 'AIAENG.NS', 'AJANTPHARM.NS',
  'APLLTD.NS', 'ASHOKLEY.NS', 'ASTRAL.NS', 'ATUL.NS', 'AUBANK.NS',
  'AUROPHARMA.NS', 'BALKRISIND.NS', 'BANDHANBNK.NS', 'BATAINDIA.NS', 'BEL.NS',
  'BHARATFORG.NS', 'BHEL.NS', 'BLUEDART.NS', 'CANFINHOME.NS',
  'CANBK.NS', 'CHAMBLFERT.NS', 'CHOLAHLDNG.NS', 'COFORGE.NS', 'CROMPTON.NS',
  'CUB.NS', 'CUMMINSIND.NS', 'DEEPAKNTR.NS', 'DELTACORP.NS', 'DIXON.NS',
  'DLF.NS', 'ESCORTS.NS', 'EXIDEIND.NS', 'FEDERALBNK.NS',
  'FORTIS.NS', 'GICRE.NS', 'GMRINFRA.NS', 'GNFC.NS', 'GODREJPROP.NS',
  'GRANULES.NS', 'GUJGASLTD.NS', 'HAL.NS', 'HATSUN.NS', 'HDFCAMC.NS',
  'HONAUT.NS', 'IBREALEST.NS', 'IDFCFIRSTB.NS', 'IEX.NS', 'IPCALAB.NS',
  'IRB.NS', 'ISEC.NS', 'JKCEMENT.NS', 'JSWENERGY.NS',
  'JUBLFOOD.NS', 'KAJARIACER.NS', 'KPITTECH.NS', 'LALPATHLAB.NS', 'LAURUSLABS.NS',
  'LICHSGFIN.NS', 'LICI.NS', 'LTTS.NS', 'M&MFIN.NS', 'MANAPPURAM.NS',
  'MAXHEALTH.NS', 'MFSL.NS', 'MGL.NS', 'MRF.NS', 'NATIONALUM.NS', 'NAVINFLUOR.NS',
  'OBEROIRLTY.NS', 'OIL.NS', 'PERSISTENT.NS', 'PFIZER.NS', 'PHOENIXLTD.NS',
  'PIIND.NS', 'PNB.NS', 'POLYCAB.NS', 'PRAJIND.NS',
  'PVRINOX.NS', 'RAIN.NS', 'RAMCOCEM.NS', 'RBLBANK.NS',
  'RELAXO.NS', 'SCHAEFFLER.NS', 'SRTRANSFIN.NS', 'STARHEALTH.NS', 'SUNDARMFIN.NS',
  'SUNDRMFAST.NS', 'SYNGENE.NS', 'TATACOMM.NS', 'TATAELXSI.NS',
  'TATAMTRDVR.NS', 'TATAPOWER.NS', 'TORNTPOWER.NS',
  'TRIDENT.NS', 'TVSMOTOR.NS', 'UBL.NS', 'UJJIVAN.NS',
  'UNIONBANK.NS', 'VOLTAS.NS', 'WHIRLPOOL.NS',
  'YESBANK.NS', 'ZEEL.NS', 'ZYDUSLIFE.NS',

  // Small Cap Stocks
  'AAVAS.NS', 'AFFLE.NS', 'AKZOINDIA.NS', 'AMBER.NS', 'ANANTRAJ.NS',
  'ANGELONE.NS', 'APCOTEXIND.NS', 'ARVINDFASN.NS', 'ASAHIINDIA.NS', 'ASHOKA.NS',
  'ASTERDM.NS', 'ASTRAZEN.NS', 'AVANTIFEED.NS', 'BAJAJCON.NS',
  'BALAMINES.NS', 'BASF.NS', 'BAYERCROP.NS', 'BEML.NS', 'BHARTIHEXA.NS',
  'BIRLACORPN.NS', 'BLISSGVS.NS', 'BSOFT.NS', 'CAPLIPOINT.NS',
  'CARBORUNIV.NS', 'CARERATING.NS', 'CASTROLIND.NS', 'CCL.NS', 'CDSL.NS',
  'CENTURYTEX.NS', 'CERA.NS', 'CHALET.NS', 'CHEMCON.NS', 'CHEMPLASTS.NS',
  'CLEAN.NS', 'COCHINSHIP.NS', 'COROMANDEL.NS', 'CREDITACC.NS',
  'CRISIL.NS', 'CYIENT.NS', 'DATAPATTNS.NS', 'DCBBANK.NS', 'DCMSHRIRAM.NS',
  'DEEPAKFERT.NS', 'DEVYANI.NS', 'DHANI.NS', 'DHANUKA.NS',
  'DISHTV.NS', 'DOLLAR.NS', 'EASEMYTRIP.NS',
  'EDELWEISS.NS', 'EIDPARRY.NS', 'ELGIEQUIP.NS', 'EMAMILTD.NS',
  'ENDURANCE.NS', 'ENGINERSIN.NS', 'EQUITAS.NS', 'ERIS.NS', 'ESABINDIA.NS',
  'FINEORG.NS', 'FINPIPE.NS', 'FIVESTAR.NS', 'FLUOROCHEM.NS', 'FMGOETZE.NS',
  'FSL.NS', 'GALAXYSURF.NS', 'GARFIBRES.NS', 'GESHIP.NS', 'GHCL.NS',
  'GILLETTE.NS', 'GLAXO.NS', 'GLENMARK.NS', 'GLOBALVECT.NS', 'GODFRYPHLP.NS',
  'GPPL.NS', 'GRAPHITE.NS', 'GREAVESCOT.NS', 'GRINDWELL.NS', 'GSFC.NS',
  'GSPL.NS', 'GTLINFRA.NS', 'GUJALKALI.NS', 'GULFOILLUB.NS', 'HAPPSTMNDS.NS',
  'HATHWAY.NS', 'HCC.NS', 'HEG.NS', 'HEIDELBERG.NS', 'HEMIPROP.NS',
  'HERITGFOOD.NS', 'HFCL.NS', 'HIMATSEIDE.NS', 'HINDCOPPER.NS',
  'HINDPETRO.NS', 'HLEGLAS.NS', 'HMVL.NS', 'HOMEFIRST.NS',
  'HSCL.NS', 'HUDCO.NS', 'IDEA.NS', 'IFBIND.NS',
  'IIFL.NS', 'INDHOTEL.NS', 'INDIACEM.NS', 'INDIAMART.NS', 'INDIANB.NS',
  'INDOCO.NS', 'INDOSTAR.NS', 'INFIBEAM.NS',
  'INOXLEISUR.NS', 'INTELLECT.NS', 'IOB.NS',
  'IRCON.NS', 'ITI.NS',
  'J&KBANK.NS', 'JAGRAN.NS', 'JAICORPLTD.NS', 'JAMNAAUTO.NS', 'JBCHEPHARM.NS',
  'JCHAC.NS', 'JETAIRWAYS.NS', 'JKLAKSHMI.NS', 'JKPAPER.NS',
  'JKTYRE.NS', 'JMFINANCIL.NS', 'JSL.NS', 'JSWHL.NS',
  'JSWINFRA.NS', 'JUBILANT.NS', 'JUSTDIAL.NS',
  'JYOTHYLAB.NS', 'KALPATPOWR.NS', 'KANSAINER.NS', 'KARURVYSYA.NS',
  'KEC.NS', 'KEI.NS', 'KFINTECH.NS', 'KIMS.NS', 'KNRCON.NS',
  'KRBL.NS', 'KSB.NS',
  'LAOPALA.NS', 'LATENTVIEW.NS', 'LAXMIMACH.NS',
  'LEMONTREE.NS', 'LINDEINDIA.NS', 'LUXIND.NS', 'LXCHEM.NS', 'LYKALABS.NS',
  'M&M.NS', 'MAHABANK.NS', 'MAHINDCIE.NS', 'MAHLIFE.NS',
  'MAHLOG.NS', 'MAHSCOOTER.NS', 'MAHSEAMLES.NS', 'MANINFRA.NS',
  'MASTEK.NS',
  'MCX.NS', 'MEDPLUS.NS', 'MEGH.NS', 'METROBRAND.NS',
  'MHRIL.NS', 'MIDHANI.NS', 'MINDACORP.NS',
  'MMTC.NS', 'MOIL.NS', 'MOLDTKPAC.NS', 'MOREPENLAB.NS',
  'MOTILALOFS.NS', 'MRPL.NS', 'MSTCLTD.NS',
  'MTARTECH.NS', 'NATCOPHARM.NS',
  'NBCC.NS', 'NCC.NS', 'NETWORK18.NS',
  'NEWGEN.NS', 'NFL.NS', 'NHPC.NS', 'NIACL.NS', 'NIITLTD.NS',
  'NLCINDIA.NS', 'NOCIL.NS', 'NSLNISP.NS',
  'NUVOCO.NS', 'NYKAA.NS',
  'OLECTRA.NS', 'ORIENTCEM.NS', 'ORIENTELEC.NS',
  'PANAMAPET.NS', 'PATANJALI.NS', 'PAYTM.NS', 'PEL.NS',
  'PGHH.NS',
  'PNBHOUSING.NS', 'PNCINFRA.NS',
  'POLICYBZR.NS', 'POLYMED.NS',
  'PRESTIGE.NS', 'PRSMJOHNSN.NS', 'PTC.NS', 'PVR.NS',
  'QUESS.NS', 'RADICO.NS', 'RAJESHEXPO.NS', 'RALLIS.NS',
  'RANBAXY.NS', 'RATNAMANI.NS', 'RCF.NS',
  'REDINGTON.NS', 'RENUKA.NS',
  'RESPONIND.NS', 'RITES.NS', 'RKFORGE.NS', 'RNAM.NS', 'ROLEX.NS',
  'ROSSARI.NS', 'ROUTE.NS', 'RPOWER.NS', 'RRKABEL.NS', 'RTNINDIA.NS',
  'RUCHI.NS', 'RVNL.NS', 'SANOFI.NS', 'SAPPHIRE.NS',
  'SAREGAMA.NS', 'SCHNEIDER.NS',
  'SCI.NS', 'SEQUENT.NS', 'SFL.NS', 'SHANKARA.NS', 'SHILPAMED.NS',
  'SHOPERSTOP.NS', 'SHREYAS.NS', 'SHYAMMETL.NS',
  'SIS.NS', 'SJVN.NS', 'SKFINDIA.NS',
  'STARCEMENT.NS', 'STLTECH.NS', 'SUBEXLTD.NS',
  'SUDARSCHEM.NS', 'SUMICHEM.NS', 'SUNTV.NS', 'SUPRAJIT.NS', 'SURYAROSNI.NS', 'SUZLON.NS', 'SWANENERGY.NS',
  'SYMPHONY.NS', 'TAKE.NS', 'TANLA.NS',
  'TATAINVEST.NS', 'TEAMLEASE.NS',
  'TEJASNET.NS', 'THERMAX.NS', 'THOMASCOOK.NS', 'THYROCARE.NS',
  'TIDEWATER.NS', 'TIMKEN.NS', 'TNPETRO.NS', 'TNPL.NS',
  'TRITURBINE.NS',
  'TTKPRESTIG.NS', 'TV18BRDCST.NS',
  'UNICHEMLAB.NS', 'UTIAMC.NS',
  'UTTAMSUGAR.NS', 'VAIBHAVGBL.NS', 'VAKRANGEE.NS', 'VARROC.NS', 'VBL.NS',
  'VENKEYS.NS', 'VGUARD.NS', 'VINATIORGA.NS', 'VIPIND.NS',
  'VMART.NS', 'VTL.NS', 'WABAG.NS', 'WELCORP.NS',
  'WELSPUNIND.NS', 'WESTLIFE.NS', 'WOCKPHARMA.NS',
  'ZENSARTECH.NS'
]

// Remove duplicates and create final unique array
const UNIQUE_NIFTY500_SYMBOLS = [...new Set(NIFTY500_SYMBOLS)]
console.log(`Total unique Nifty 500 symbols: ${UNIQUE_NIFTY500_SYMBOLS.length}`)

export default function Nifty500Dashboard() {
  const [stocks, setStocks] = useState<NiftyStock[]>([])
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

  const fetchNifty500Data = async () => {
    setLoading(true)
    setError(null)
    setProgress(0)

    try {
      const stocksData: NiftyStock[] = []

      for (let i = 0; i < UNIQUE_NIFTY500_SYMBOLS.length; i++) {
        const symbol = UNIQUE_NIFTY500_SYMBOLS[i]
        setProgress(((i + 1) / UNIQUE_NIFTY500_SYMBOLS.length) * 100)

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

            stocksData.push({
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
            })
          }
        } catch (err) {
          console.error(`Error fetching ${symbol}:`, err)
        }

        // Small delay to prevent overwhelming the API (reduced for faster processing)
        await new Promise(resolve => setTimeout(resolve, 100))
      }

      // Sort by technical score descending
      stocksData.sort((a, b) => b.technical_score - a.technical_score)
      setStocks(stocksData)

    } catch (err) {
      setError('Failed to fetch Nifty 500 data')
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
    if (changePercent > 5) return 'text-green-500 font-bold'
    if (changePercent > 0) return 'text-green-400'
    if (changePercent < -5) return 'text-red-500 font-bold'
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
        case 'scenario':
          aValue = a.scenario
          bValue = b.scenario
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
          <h2 className="text-xl font-bold text-white mb-1">Nifty 500 Analysis</h2>
          <p className="text-white/60 text-sm">Complete Nifty 500 stocks technical analysis (~2-3 minutes to load)</p>
        </div>
        <div className="flex items-center space-x-3">
          {/* Timeframe Selector */}
          <div className="flex flex-col">
            <label className="text-white/60 text-xs mb-1">Timeframe</label>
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
              onClick={fetchNifty500Data}
              disabled={loading}
              className="px-4 py-2 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-lg hover:from-blue-700 hover:to-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200 text-sm font-medium"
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
              className="bg-gradient-to-r from-blue-600 to-purple-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${progress}%` }}
            ></div>
          </div>
          <p className="text-white/60 text-xs mt-1">Loading {timeframeOptions.find(t => t.value === timeframe)?.label} data... {Math.round(progress)}% (Batch {Math.ceil((progress / 100) * Math.ceil(UNIQUE_NIFTY500_SYMBOLS.length / 10))}/{Math.ceil(UNIQUE_NIFTY500_SYMBOLS.length / 10)})</p>
        </div>
      )}

      {/* Filters */}
      <div className="p-4 border-b border-white/10 bg-black/20">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {/* Search */}
          <div>
            <label className="text-white/80 text-xs mb-1 block">Search Symbol</label>
            <input
              type="text"
              placeholder="Search stocks..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm placeholder-white/40 focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500/50 outline-none transition-all duration-200"
            />
          </div>

          {/* Direction Filter */}
          <div>
            <label className="text-white/80 text-xs mb-1 block">Direction</label>
            <select
              value={directionFilter}
              onChange={(e) => setDirectionFilter(e.target.value)}
              className="w-full px-3 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500/50 outline-none transition-all duration-200"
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
                className="w-full px-2 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm placeholder-white/40 focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500/50 outline-none transition-all duration-200"
                min="0"
                max="100"
              />
              <input
                type="number"
                placeholder="Max"
                value={maxScore}
                onChange={(e) => setMaxScore(Number(e.target.value))}
                className="w-full px-2 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm placeholder-white/40 focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500/50 outline-none transition-all duration-200"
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
                className="flex-1 px-2 py-2 bg-white/10 backdrop-blur-md border border-white/20 rounded-lg text-white text-sm focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500/50 outline-none transition-all duration-200"
              >
                <option value="technical_score" className="bg-gray-800">Score</option>
                <option value="symbol" className="bg-gray-800">Symbol</option>
                <option value="scenario" className="bg-gray-800">Scenario</option>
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
            Showing {filteredAndSortedStocks.length} of {stocks.length} stocks ({UNIQUE_NIFTY500_SYMBOLS.length} total in Nifty 500)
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
              className="text-blue-400 hover:text-blue-300 transition-colors"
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
                  <th className="text-left p-3 text-white/80 font-medium">Symbol</th>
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
                    key={stock.symbol}
                    className="border-b border-white/5 hover:bg-white/5 transition-colors duration-200"
                  >
                    <td className="p-3">
                      <div className="flex items-center space-x-2">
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
              <div className="text-4xl mb-4">📊</div>
              <h3 className="text-lg font-medium text-white mb-2">No Data Available</h3>
              <p className="text-white/60 text-sm mb-4">Click "Refresh Data" to load Nifty 500 analysis</p>
            </div>
          </div>
        )}
      </div>

      {/* Summary Stats */}
      {filteredAndSortedStocks.length > 0 && (
        <div className="p-4 border-t border-white/10 bg-black/20">
          <div className="grid grid-cols-5 gap-4 text-center">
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