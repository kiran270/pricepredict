'use client'

import { useState, useEffect } from 'react'
import StockSearch from './components/StockSearch'
import PredictionResults from './components/PredictionResults'
import StockChart from './components/StockChart'
import BinaryTradeAnalysis from './components/BinaryTradeAnalysis'
import TechnicalIndicatorsDashboard from './components/TechnicalIndicatorsDashboard'
import TradingDashboard from './components/TradingDashboard'
import OHLCPredictor from './components/OHLCPredictor'
import OHLCSearch from './components/OHLCSearch'
import OHLCResults from './components/OHLCResults'
import OHLCChart from './components/OHLCChart'
import ParticleBackground from './components/ParticleBackground'
import AppLoader from './components/AppLoader'
import PerformanceMonitor from './components/PerformanceMonitor'
import { PredictionData } from './types/prediction'

type TabType = 'prediction' | 'trading'

export default function Home() {
  const [predictionData, setPredictionData] = useState<PredictionData | null>(null)
  const [ohlcData, setOhlcData] = useState<any | null>(null)
  const [loading, setLoading] = useState(false)
  const [ohlcLoading, setOhlcLoading] = useState(false)
  const [mounted, setMounted] = useState(false)
  const [appLoaded, setAppLoaded] = useState(false)
  const [activeTab, setActiveTab] = useState<TabType>('prediction')
  const [currentSymbol, setCurrentSymbol] = useState('')
  const [currentInterval, setCurrentInterval] = useState('1d')

  useEffect(() => {
    setMounted(true)
    
    // Preload critical resources
    const preloadResources = () => {
      // Preconnect to API
      const link = document.createElement('link')
      link.rel = 'preconnect'
      link.href = 'http://localhost:8000'
      document.head.appendChild(link)
    }
    
    preloadResources()
  }, [])

  const handlePrediction = (data: PredictionData) => {
    setPredictionData(data)
    // Update current symbol and interval for OHLC predictor
    setCurrentSymbol(data.symbol)
    setCurrentInterval(data.interval || '1d')
  }

  const handleOHLCPrediction = (data: any) => {
    setOhlcData(data)
  }

  const handleLoading = (isLoading: boolean) => {
    setLoading(isLoading)
  }

  const handleOHLCLoading = (isLoading: boolean) => {
    setOhlcLoading(isLoading)
  }

  if (!mounted) return null

  if (!appLoaded) {
    return <AppLoader onComplete={() => setAppLoaded(true)} />
  }

  return (
    <>
      <ParticleBackground />
      <main className="container mx-auto px-2 sm:px-4 py-2 max-w-7xl relative z-10 min-h-screen flex flex-col">
        {/* Ultra Compact Header */}
        <div className="text-center mb-4 slide-in-up flex-shrink-0">
          <div className="relative inline-block">
            <h1 className="text-2xl sm:text-3xl md:text-4xl font-black mb-1 gradient-text neon-text font-cyber">
              STOCK ORACLE
            </h1>
            <div className="absolute -inset-1 bg-gradient-to-r from-blue-600/20 via-purple-600/20 to-cyan-600/20 blur-lg rounded-full"></div>
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="flex justify-center mb-6 slide-in-up" style={{ animationDelay: '0.1s' }}>
          <div className="glass-card-dark p-1 rounded-lg">
            <div className="flex space-x-1">
              <button
                onClick={() => setActiveTab('prediction')}
                className={`px-4 py-2 rounded-md text-sm font-medium transition-all duration-200 ${
                  activeTab === 'prediction'
                    ? 'bg-gradient-to-r from-blue-600 to-purple-600 text-white shadow-lg'
                    : 'text-white/70 hover:text-white hover:bg-white/10'
                }`}
              >
                Stock Prediction
              </button>
              <button
                onClick={() => setActiveTab('trading')}
                className={`px-4 py-2 rounded-md text-sm font-medium transition-all duration-200 ${
                  activeTab === 'trading'
                    ? 'bg-gradient-to-r from-blue-600 to-purple-600 text-white shadow-lg'
                    : 'text-white/70 hover:text-white hover:bg-white/10'
                }`}
              >
                Trading Dashboard
              </button>
            </div>
          </div>
        </div>

        {/* Tab Content */}
        {activeTab === 'prediction' ? (
          /* Main Content Grid - Three Column Layout with Equal Heights */
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 lg:gap-6 mb-6 flex-1 min-h-0 lg:equal-heights lg:max-h-[700px]">
            {/* Left Column - Search Form */}
            <div className="lg:col-span-3 xl:col-span-3 flex flex-col min-h-[600px] lg:min-h-[700px] lg:max-h-[700px]">
              <div className="slide-in-up flex-1 flex flex-col overflow-hidden" style={{ animationDelay: '0.2s' }}>
                <StockSearch 
                  onPrediction={handlePrediction}
                  onLoading={handleLoading}
                />
              </div>
            </div>

            {/* Middle Column - Chart */}
            <div className="lg:col-span-6 xl:col-span-6 flex flex-col min-h-[600px] lg:min-h-[700px] lg:max-h-[700px]">
              <div className="slide-in-up flex-1 flex flex-col overflow-hidden" style={{ animationDelay: '0.3s' }}>
                {predictionData ? (
                  <StockChart data={predictionData} />
                ) : (
                  <div className="glass-card flex-1 flex items-center justify-center holographic-border">
                    <div className="text-center">
                      <div className="relative mb-3">
                        <div className="text-4xl sm:text-6xl mb-2 floating-animation">📊</div>
                        <div className="absolute inset-0 bg-gradient-to-r from-blue-600/20 to-purple-600/20 blur-xl rounded-full"></div>
                      </div>
                      <h3 className="text-lg sm:text-xl font-bold text-white mb-1">Market Analysis Ready</h3>
                      <p className="text-white/60 text-sm">Enter a stock symbol to unlock AI predictions</p>
                      <div className="mt-2 flex justify-center space-x-1">
                        <div className="w-1.5 h-1.5 bg-blue-400 rounded-full animate-bounce"></div>
                        <div className="w-1.5 h-1.5 bg-purple-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                        <div className="w-1.5 h-1.5 bg-cyan-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* Right Column - Results Summary */}
            <div className="lg:col-span-3 xl:col-span-3 flex flex-col min-h-[600px] lg:min-h-[700px] lg:max-h-[700px]">
              {predictionData ? (
                <div className="fade-in-scale flex-1 flex flex-col overflow-hidden" style={{ animationDelay: '0.4s' }}>
                  <PredictionResults 
                    data={predictionData}
                    loading={loading}
                    compact={true}
                  />
                </div>
              ) : (
                <div className="flex-1 flex items-center justify-center glass-card holographic-border">
                  <div className="text-center text-white/70">
                    <div className="text-2xl mb-2">📈</div>
                    <p className="text-sm">Results will appear here</p>
                  </div>
                </div>
              )}
            </div>
          </div>
        ) : (
          /* Trading Dashboard - Full Width */
          <div className="flex-1 min-h-0 mb-6">
            <div className="slide-in-up h-full" style={{ animationDelay: '0.2s' }}>
              <TradingDashboard />
            </div>
          </div>
        )}

        {/* Compact Footer */}
        <footer className="mt-4 text-center text-white/70 text-xs fade-in-scale" style={{ animationDelay: '0.8s' }}>
          <div className="glass-card-dark py-2 px-4">
            <div className="flex justify-center space-x-4 text-xs">
              <span className="flex items-center space-x-1">
                <div className="w-1.5 h-1.5 bg-green-400 rounded-full"></div>
                <span>API Online</span>
              </span>
              <span className="flex items-center space-x-1">
                <div className="w-1.5 h-1.5 bg-blue-400 rounded-full"></div>
                <span>ML Active</span>
              </span>
              <span className="flex items-center space-x-1">
                <div className="w-1.5 h-1.5 bg-purple-400 rounded-full"></div>
                <span>Multi-Asset Trading</span>
              </span>
            </div>
          </div>
        </footer>
      </main>
      
      {/* Performance Monitor */}
      <PerformanceMonitor />
    </>
  )
}