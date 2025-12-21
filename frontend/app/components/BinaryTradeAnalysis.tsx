'use client'

import { TrendingUp, TrendingDown, Target } from 'lucide-react'
import { PredictionData } from '../types/prediction'
import { memo } from 'react'

interface BinaryTradeAnalysisProps {
  data: PredictionData
}

const BinaryTradeAnalysis = memo(function BinaryTradeAnalysis({ data }: BinaryTradeAnalysisProps) {
  if (!data.binary_trade_analysis) {
    return null
  }

  const analysis = data.binary_trade_analysis
  const isCallRecommended = analysis.recommendation === 'CALL'

  return (
    <div className="glass-card py-2 px-3">
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center space-x-1.5">
          <Target className="w-3 h-3 text-orange-400" />
          <h3 className="text-sm font-bold text-white">Binary Trade</h3>
        </div>
        
        <div className={`px-1.5 py-0.5 rounded text-xs font-semibold ${
          analysis.confidence_level === 'HIGH' ? 'bg-green-500/20 text-green-400' :
          analysis.confidence_level === 'MEDIUM' ? 'bg-yellow-500/20 text-yellow-400' :
          'bg-red-500/20 text-red-400'
        }`}>
          {analysis.confidence_level}
        </div>
      </div>

      {/* Main Content: Suggested Trade and Key Factors Side by Side */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-3">
        
        {/* Left Side: Suggested Trade */}
        <div className={`p-2.5 rounded border ${
          isCallRecommended 
            ? 'bg-gradient-to-r from-green-500/10 to-emerald-500/10 border-green-500/30' 
            : 'bg-gradient-to-r from-red-500/10 to-pink-500/10 border-red-500/30'
        }`}>
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center space-x-1.5">
              {isCallRecommended ? (
                <TrendingUp className="w-4 h-4 text-green-400" />
              ) : (
                <TrendingDown className="w-4 h-4 text-red-400" />
              )}
              <span className="text-white font-bold text-base">
                {analysis.recommendation}
              </span>
            </div>
            <div className={`text-xl font-bold ${
              isCallRecommended ? 'text-green-400' : 'text-red-400'
            }`}>
              {analysis.win_probability}%
            </div>
          </div>
          
          <div className="grid grid-cols-2 gap-1.5 text-xs">
            <div className="flex justify-between">
              <span className="text-white/60">Entry:</span>
              <span className="text-white font-semibold">${analysis.entry_price.toFixed(2)}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-white/60">Move:</span>
              <span className={`font-semibold ${
                analysis.expected_move_pct >= 0 ? 'text-green-400' : 'text-red-400'
              }`}>
                {analysis.expected_move_pct >= 0 ? '+' : ''}{analysis.expected_move_pct.toFixed(1)}%
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-white/60">Expiry:</span>
              <span className="text-white font-semibold">{analysis.expiry_time}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-white/60">P/L:</span>
              <span className="text-white font-semibold">${analysis.max_loss.toFixed(0)}/${analysis.max_profit.toFixed(0)}</span>
            </div>
          </div>
        </div>

        {/* Right Side: Key Factors */}
        <div className="p-2.5 bg-purple-500/10 border border-purple-500/20 rounded">
          <h4 className="text-white font-semibold text-xs mb-1.5">Key Factors</h4>
          
          <div className="space-y-1.5 max-h-[100px] overflow-y-auto custom-scrollbar">
            {analysis.key_factors.slice(0, 3).map((factor, index) => (
              <div key={index} className="flex items-start space-x-1.5 text-xs">
                <div className="w-1 h-1 bg-purple-400 rounded-full mt-1.5 flex-shrink-0"></div>
                <span className="text-white/80 leading-tight line-clamp-2">{factor}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
})

export default BinaryTradeAnalysis