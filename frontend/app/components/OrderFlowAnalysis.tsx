'use client'

import { memo } from 'react'
import { Activity, TrendingUp, TrendingDown, BarChart3 } from 'lucide-react'
import { OrderFlowAnalysis as OrderFlowData } from '../types/prediction'

interface OrderFlowAnalysisProps {
  data: OrderFlowData
  compact?: boolean
}

const OrderFlowAnalysis = memo(function OrderFlowAnalysis({ data, compact = false }: OrderFlowAnalysisProps) {
  if (!data) {
    return (
      <div className="glass-card border border-white/10">
        <div className="flex items-center space-x-2 mb-3">
          <Activity className="w-4 h-4 text-cyan-400" />
          <span className="text-white/80 font-medium text-sm">Order Flow</span>
        </div>
        <div className="text-center text-white/70 py-4">
          <BarChart3 className="w-8 h-8 mx-auto mb-2 opacity-70" />
          <p className="text-xs">Analysis unavailable</p>
        </div>
      </div>
    )
  }

  return (
    <div className="glass-card border border-white/10">
      {/* Header */}
      <div className="flex items-center space-x-2 mb-4">
        <div className="p-1.5 bg-gradient-to-r from-cyan-500/20 to-teal-500/20 rounded-lg">
          <Activity className="w-4 h-4 text-cyan-400" />
        </div>
        <div>
          <h4 className="text-sm font-bold text-white">Order Flow</h4>
          <p className="text-white/80 text-xs">Market Microstructure</p>
        </div>
      </div>

      <div className="space-y-3">
        {/* Flow Direction */}
        {data.flow_momentum && (
          <div className="flex items-center justify-between p-2 bg-white/5 rounded-lg">
            <div className="flex items-center space-x-2">
              {data.flow_momentum.flow_direction === 'Bullish' ? (
                <TrendingUp className="w-3 h-3 text-green-400" />
              ) : data.flow_momentum.flow_direction === 'Bearish' ? (
                <TrendingDown className="w-3 h-3 text-red-400" />
              ) : (
                <Activity className="w-3 h-3 text-yellow-400" />
              )}
              <span className="text-white/80 text-xs">Flow Direction</span>
            </div>
            <div className="text-right">
              <div className={`text-xs font-bold ${
                data.flow_momentum.flow_direction === 'Bullish' 
                  ? 'text-green-400' 
                  : data.flow_momentum.flow_direction === 'Bearish'
                  ? 'text-red-400' 
                  : 'text-yellow-400'
              }`}>
                {data.flow_momentum.flow_direction}
              </div>
              <div className="text-xs text-white/70">
                {(data.flow_momentum.flow_strength * 100).toFixed(0)}%
              </div>
            </div>
          </div>
        )}

        {/* Institutional Flow */}
        {data.flow_classification && (
          <div className="flex items-center justify-between p-2 bg-white/5 rounded-lg">
            <span className="text-white/80 text-xs">Institutional</span>
            <div className="text-right">
              <div className={`text-xs font-bold ${
                data.flow_classification.net_institutional_flow === 'Buying' 
                  ? 'text-green-400' : 'text-red-400'
              }`}>
                {data.flow_classification.net_institutional_flow}
              </div>
              <div className="text-xs text-white/70">
                {(data.flow_classification.institutional_ratio * 100).toFixed(0)}%
              </div>
            </div>
          </div>
        )}

        {/* Volume Profile */}
        {data.volume_profile && (
          <div className="flex items-center justify-between p-2 bg-white/5 rounded-lg">
            <span className="text-white/80 text-xs">POC Position</span>
            <div className="text-right">
              <div className={`text-xs font-bold ${
                data.volume_profile.current_vs_poc === 'Above' 
                  ? 'text-green-400' : 'text-red-400'
              }`}>
                {data.volume_profile.current_vs_poc}
              </div>
              <div className="text-xs text-white/70">
                ${data.volume_profile.poc_price?.toFixed(2)}
              </div>
            </div>
          </div>
        )}

        {/* Liquidity */}
        {data.liquidity && (
          <div className="flex items-center justify-between p-2 bg-white/5 rounded-lg">
            <span className="text-white/80 text-xs">Liquidity</span>
            <div className="text-right">
              <div className={`text-xs font-bold ${
                data.liquidity.liquidity_rating === 'High' 
                  ? 'text-green-400' 
                  : data.liquidity.liquidity_rating === 'Low'
                  ? 'text-red-400' 
                  : 'text-yellow-400'
              }`}>
                {data.liquidity.liquidity_rating}
              </div>
              <div className="text-xs text-white/70">
                {data.liquidity.liquidity_score?.toFixed(1)}
              </div>
            </div>
          </div>
        )}

        {/* Market Efficiency */}
        {data.microstructure && (
          <div className="flex items-center justify-between p-2 bg-white/5 rounded-lg">
            <span className="text-white/80 text-xs">Efficiency</span>
            <div className="text-right">
              <div className={`text-xs font-bold ${
                data.microstructure.market_efficiency === 'High' 
                  ? 'text-green-400' : 'text-red-400'
              }`}>
                {data.microstructure.market_efficiency}
              </div>
              <div className="text-xs text-white/70">
                {(data.microstructure.reversal_rate * 100).toFixed(0)}%
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
})

export default OrderFlowAnalysis