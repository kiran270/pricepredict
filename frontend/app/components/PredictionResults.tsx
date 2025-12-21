'use client'

import { TrendingUp, TrendingDown, Target, Activity } from 'lucide-react'
import { PredictionData } from '../types/prediction'
import { memo, useMemo } from 'react'

interface PredictionResultsProps {
  data: PredictionData
  loading: boolean
  compact?: boolean
}

const PredictionResults = memo(function PredictionResults({ data, loading, compact = false }: PredictionResultsProps) {
  // Memoized calculations for performance
  const calculations = useMemo(() => {
    // Focus on target prices instead of predicted price
    const hasTargets = data.target_prices && data.target_prices.target_prices
    const conservativeTarget = hasTargets ? data.target_prices.target_prices.conservative : null
    const moderateTarget = hasTargets ? data.target_prices.target_prices.moderate : null
    
    return { conservativeTarget, moderateTarget, hasTargets }
  }, [data.target_prices, data.current_price])

  // Memoized confidence helpers
  const confidenceHelpers = useMemo(() => {
    const getConfidenceColor = (confidence: number) => {
      if (confidence >= 0.7) return 'text-green-400'
      if (confidence >= 0.5) return 'text-yellow-400'
      return 'text-red-400'
    }

    const getConfidenceLabel = (confidence: number) => {
      if (confidence >= 0.8) return 'Very High'
      if (confidence >= 0.7) return 'High'
      if (confidence >= 0.6) return 'Moderate'
      if (confidence >= 0.5) return 'Low'
      return 'Very Low'
    }

    const getConfidenceGradient = (confidence: number) => {
      if (confidence >= 0.7) return 'from-green-500/20 to-emerald-500/20'
      if (confidence >= 0.5) return 'from-yellow-500/20 to-orange-500/20'
      return 'from-red-500/20 to-pink-500/20'
    }

    return { getConfidenceColor, getConfidenceLabel, getConfidenceGradient }
  }, [])

  const { conservativeTarget, moderateTarget, hasTargets } = calculations
  const { getConfidenceColor, getConfidenceLabel, getConfidenceGradient } = confidenceHelpers

  if (loading) {
    return (
      <div className="glass-card">
        <div className="animate-pulse space-y-4">
          <div className="flex items-center space-x-3">
            <div className="w-8 h-8 bg-white/20 rounded-lg"></div>
            <div className="h-6 bg-white/20 rounded w-32"></div>
          </div>
          <div className="space-y-3">
            <div className="h-12 bg-white/10 rounded-xl"></div>
            <div className="h-8 bg-white/10 rounded-lg"></div>
            <div className="h-6 bg-white/10 rounded w-3/4"></div>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="flex-1 flex flex-col space-y-3 overflow-hidden">
      {/* Main Prediction Card */}
      <div className="glass-card holographic-border flex-1 flex flex-col">
        {/* Header */}
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-2">
            <div className="p-1.5 bg-gradient-to-r from-blue-500/20 to-purple-500/20 rounded-lg">
              <Activity className="w-4 h-4 text-blue-400" />
            </div>
            <div>
              <h3 className="text-lg font-bold text-white">{data.symbol}</h3>
              <div className="flex items-center space-x-2">
                <p className="text-white/80 text-xs">Neural Prediction</p>
                {data.interval && (
                  <div className="flex items-center space-x-1">
                    <div className={`w-1.5 h-1.5 rounded-full animate-pulse ${
                      data.interval === '1h' ? 'bg-red-400' : 
                      data.interval === '1d' ? 'bg-orange-400' : 
                      'bg-blue-400'
                    }`}></div>
                    <span className={`text-xs font-medium ${
                      data.interval === '1h' ? 'text-red-400' : 
                      data.interval === '1d' ? 'text-orange-400' : 
                      'text-blue-400'
                    }`}>
                      {data.interval === '1h' ? 'Hourly' : 
                       data.interval === '1d' ? 'Daily' : 
                       'Weekly'}
                    </span>
                  </div>
                )}
              </div>
            </div>
          </div>
          
          <div className={`flex items-center px-4 py-2 rounded-xl font-semibold ${
            data.direction === 'UP' 
              ? 'bg-gradient-to-r from-green-500/20 to-emerald-500/20 text-green-400 border border-green-500/30' 
              : 'bg-gradient-to-r from-red-500/20 to-pink-500/20 text-red-400 border border-red-500/30'
          }`}>
            {data.direction === 'UP' ? (
              <TrendingUp size={18} className="mr-2" />
            ) : (
              <TrendingDown size={18} className="mr-2" />
            )}
            {data.direction}
          </div>
        </div>

        {/* Price Display */}
        <div className="grid grid-cols-2 gap-4 mb-4">
          <div className="text-center">
            <p className="text-white/60 text-xs mb-1">Current Price</p>
            <div className="relative">
              <p className="text-xl font-bold text-white">
                ${data.current_price.toFixed(2)}
              </p>
              <div className="absolute -inset-1 bg-gradient-to-r from-blue-600/20 to-cyan-600/20 blur-md rounded-lg -z-10"></div>
            </div>
          </div>
          
          <div className="text-center">
            <p className="text-white/60 text-xs mb-1">Technical Direction</p>
            <div className="relative">
              <p className={`text-xl font-bold ${
                data.direction === 'UP' ? 'text-green-400' : 'text-red-400'
              }`}>
                {data.direction === 'UP' ? '↗ BULLISH' : '↘ BEARISH'}
              </p>
              <div className={`absolute -inset-1 blur-md rounded-lg -z-10 ${
                data.direction === 'UP' 
                  ? 'bg-gradient-to-r from-green-600/20 to-emerald-600/20' 
                  : 'bg-gradient-to-r from-red-600/20 to-pink-600/20'
              }`}></div>
            </div>
          </div>
        </div>

        {/* Target Prices */}
        {data.target_prices && (
          <div className="mt-4 p-3 bg-purple-500/10 border border-purple-500/20 rounded-lg">
            <div className="flex items-center space-x-2 mb-3">
              <Target size={14} className="text-purple-400" />
              <span className="text-white/80 font-medium text-sm">Technical Target Prices</span>
              <span className="text-xs text-purple-400 bg-purple-500/20 px-2 py-0.5 rounded-full">
                Score: {(data.target_prices.technical_score * 100).toFixed(0)}%
              </span>
            </div>
            
            <div className="space-y-2">
              {data.target_prices.target_prices.conservative && (
                <div className="flex items-center justify-between p-2 bg-green-500/10 border border-green-500/20 rounded">
                  <div>
                    <span className="text-green-400 text-xs font-medium">Conservative</span>
                    <div className="text-xs text-white/60">
                      {(data.target_prices.target_prices.conservative.probability * 100).toFixed(0)}% probability
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-green-400 font-bold">
                      ${data.target_prices.target_prices.conservative.price.toFixed(2)}
                    </div>
                    <div className="text-xs text-white/60">
                      {data.target_prices.target_prices.conservative.distance_pct >= 0 ? '+' : ''}
                      {data.target_prices.target_prices.conservative.distance_pct.toFixed(1)}%
                    </div>
                  </div>
                </div>
              )}
              
              {data.target_prices.target_prices.moderate && (
                <div className="flex items-center justify-between p-2 bg-yellow-500/10 border border-yellow-500/20 rounded">
                  <div>
                    <span className="text-yellow-400 text-xs font-medium">Moderate</span>
                    <div className="text-xs text-white/60">
                      {(data.target_prices.target_prices.moderate.probability * 100).toFixed(0)}% probability
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-yellow-400 font-bold">
                      ${data.target_prices.target_prices.moderate.price.toFixed(2)}
                    </div>
                    <div className="text-xs text-white/60">
                      {data.target_prices.target_prices.moderate.distance_pct >= 0 ? '+' : ''}
                      {data.target_prices.target_prices.moderate.distance_pct.toFixed(1)}%
                    </div>
                  </div>
                </div>
              )}
              
              {data.target_prices.target_prices.aggressive && (
                <div className="flex items-center justify-between p-2 bg-red-500/10 border border-red-500/20 rounded">
                  <div>
                    <span className="text-red-400 text-xs font-medium">Aggressive</span>
                    <div className="text-xs text-white/60">
                      {(data.target_prices.target_prices.aggressive.probability * 100).toFixed(0)}% probability
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-red-400 font-bold">
                      ${data.target_prices.target_prices.aggressive.price.toFixed(2)}
                    </div>
                    <div className="text-xs text-white/60">
                      {data.target_prices.target_prices.aggressive.distance_pct >= 0 ? '+' : ''}
                      {data.target_prices.target_prices.aggressive.distance_pct.toFixed(1)}%
                    </div>
                  </div>
                </div>
              )}
            </div>
            
            {data.target_prices.recommendation && (
              <div className="mt-3 p-2 bg-white/5 rounded text-xs text-white/70">
                <div className="flex items-center justify-between mb-1">
                  <span className="font-medium">Recommendation:</span>
                  <span className={`font-bold ${
                    data.target_prices.recommendation.strength === 'Strong' ? 'text-green-400' :
                    data.target_prices.recommendation.strength === 'Moderate' ? 'text-yellow-400' :
                    'text-gray-400'
                  }`}>
                    {data.target_prices.recommendation.strength}
                  </span>
                </div>
                <p className="text-white/60">{data.target_prices.recommendation.summary}</p>
              </div>
            )}
          </div>
        )}

        {/* Prediction Target Date/Time */}
        <div className="mt-3 p-3 bg-blue-500/10 border border-blue-500/20 rounded-lg">
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center space-x-2">
              <div className={`w-1.5 h-1.5 rounded-full animate-pulse ${
                data.interval === '1h' ? 'bg-red-400' : 
                data.interval === '1d' ? 'bg-orange-400' : 
                'bg-blue-400'
              }`}></div>
              <span className="text-blue-300 text-xs font-medium">Target Date & Time</span>
            </div>
            {data.hours_remaining !== undefined && data.minutes_remaining !== undefined && (
              <div className="text-xs text-blue-200">
                {data.hours_remaining > 0 ? `${data.hours_remaining}h ` : ''}
                {data.minutes_remaining}m remaining
              </div>
            )}
          </div>
          
          <div className="grid grid-cols-2 gap-2 text-xs">
            <div>
              <span className="text-white/70">Date:</span>
              <div className="text-white font-medium">
                {data.prediction_target_date || 'Next period'}
              </div>
            </div>
            <div>
              <span className="text-white/70">Time:</span>
              <div className="text-white font-medium">
                {data.prediction_target_time || 'Market hours'}
              </div>
            </div>
          </div>
          
          <div className="mt-2 text-xs text-blue-300">
            {data.interval === '1h' ? '⚡ Intraday trading signals' : 
             data.interval === '1d' ? '📊 Swing trading analysis' : 
             '🏔️ Position trading outlook'}
          </div>
        </div>


      </div>


    </div>
  )
})

export default PredictionResults