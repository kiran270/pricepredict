'use client'

import { useMemo, memo } from 'react'
import { PredictionData } from '../types/prediction'
import { BarChart3, Activity, Clock } from 'lucide-react'

interface StockChartProps {
  data: PredictionData
}

const TradingInsights = memo(function TradingInsights({ data }: StockChartProps) {
  const tradingMetrics = useMemo(() => {
    // Calculate price change based on direction and confidence
    const priceChange = data.direction === 'UP' ? 
      (data.current_price * data.confidence / 100) : 
      -(data.current_price * data.confidence / 100)
    const priceChangePercent = (priceChange / data.current_price) * 100
    
    if (data.trading_metrics && data.trading_metrics.scoreBreakdown) {
      return {
        priceChange,
        priceChangePercent,
        technicalScore: data.trading_metrics.technicalScore,
        scoreBreakdown: data.trading_metrics.scoreBreakdown,
        riskLevel: data.trading_metrics.riskLevel,
        positionSize: data.trading_metrics.positionSize * 100,
        stopLossPercent: data.trading_metrics.stopLoss * 100,
        takeProfitPercent: data.trading_metrics.takeProfit * 100,
        riskRewardRatio: data.trading_metrics.riskReward
      }
    }
    
    return {
      priceChange,
      priceChangePercent,
      technicalScore: 50,
      scoreBreakdown: {
        rsi: 0, macd: 0, ema: 0, stochastic: 0, williams: 0, cci: 0,
        adx: 0, mfi: 0, uo: 0, roc: 0, aroon: 0, cmf: 0,
        rvi: 0, bollinger: 0, volatility: 0, momentum: 0
      },
      riskLevel: 'Medium',
      positionSize: 3,
      stopLossPercent: 5,
      takeProfitPercent: 8,
      riskRewardRatio: 1.6
    }
  }, [data])

  return (
    <div className="glass-card holographic-border flex-1 flex flex-col overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between mb-4 flex-shrink-0">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-gradient-to-r from-cyan-500/20 to-blue-500/20 rounded-lg">
            <BarChart3 className="w-5 h-5 text-cyan-400" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-white">{data.symbol} Trading Insights</h3>
            <div className="flex items-center space-x-2">
              <p className="text-white/60 text-sm">Actionable Analysis</p>
              <div className={`px-2 py-0.5 rounded text-xs font-medium ${
                tradingMetrics.priceChangePercent >= 0 ? 'bg-green-500/20 text-green-300' : 'bg-red-500/20 text-red-300'
              }`}>
                {tradingMetrics.priceChangePercent >= 0 ? '+' : ''}{tradingMetrics.priceChangePercent.toFixed(2)}%
              </div>
            </div>
          </div>
        </div>
        <div className="flex items-center space-x-2">
          <div className={`px-3 py-1.5 rounded-lg border ${
            tradingMetrics.technicalScore >= 75 ? 'bg-green-500/20 border-green-500/30 text-green-300' :
            tradingMetrics.technicalScore >= 50 ? 'bg-yellow-500/20 border-yellow-500/30 text-yellow-300' :
            'bg-red-500/20 border-red-500/30 text-red-300'
          }`}>
            <span className="text-sm font-semibold">{tradingMetrics.technicalScore}/100</span>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="flex-1 overflow-hidden">
        <div className="bg-gradient-to-br from-blue-900/20 via-cyan-900/20 to-teal-900/20 rounded-xl p-4 space-y-4 h-full overflow-hidden">
          
          {/* Technical Strength */}
          <div className="border-t border-white/10 pt-3">
            <div className="flex justify-between items-center mb-2">
              <span className="text-white/70 text-sm">Technical Score</span>
              <div className="flex items-center space-x-2">
                <span className={`font-bold ${
                  tradingMetrics.technicalScore >= 75 ? 'text-green-400' : 
                  tradingMetrics.technicalScore >= 50 ? 'text-yellow-400' : 'text-red-400'
                }`}>
                  {tradingMetrics.technicalScore}/100
                </span>
                <span className={`text-xs px-1.5 py-0.5 rounded ${
                  tradingMetrics.technicalScore >= 75 ? 'bg-green-500/20 text-green-300' :
                  tradingMetrics.technicalScore >= 50 ? 'bg-yellow-500/20 text-yellow-300' :
                  'bg-red-500/20 text-red-300'
                }`}>
                  {tradingMetrics.technicalScore >= 75 ? 'Strong' :
                   tradingMetrics.technicalScore >= 50 ? 'Moderate' : 'Weak'}
                </span>
              </div>
            </div>
            <div className="w-full bg-white/10 rounded-full h-2 mb-2">
              <div 
                className={`h-2 rounded-full transition-all duration-1000 ${
                  tradingMetrics.technicalScore >= 75 ? 'bg-gradient-to-r from-green-400 to-emerald-400' :
                  tradingMetrics.technicalScore >= 50 ? 'bg-gradient-to-r from-yellow-400 to-orange-400' :
                  'bg-gradient-to-r from-red-400 to-pink-400'
                }`}
                style={{ width: `${tradingMetrics.technicalScore}%` }}
              ></div>
            </div>
          </div>
              
          {/* Two Column Table Layout */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 flex-1 min-h-0">
            
            {/* Left Column - All Indicator Scores */}
            <div className="border-t border-white/10 pt-2">
              <div className="text-xs text-white/70 mb-2 text-center">All Indicator Scores</div>
              <div 
                className="overflow-y-scroll border border-white/10 rounded-lg bg-black/20"
                style={{
                  height: '450px',
                  scrollbarWidth: 'thin',
                  scrollbarColor: '#6B7280 #374151'
                }}
              >
                <table className="w-full" style={{ fontSize: '10px' }}>
                  <thead className="sticky top-0 bg-black/80 backdrop-blur-sm">
                    <tr className="bg-white/10 border-b border-white/20">
                      <th className="text-left py-0.5 px-0.5 text-white/90 font-medium">Indicator</th>
                      <th className="text-right py-0.5 px-0.5 text-white/90 font-medium">Score</th>
                      <th className="text-left py-0.5 px-0.5 text-white/90 font-medium">Indicator</th>
                      <th className="text-right py-0.5 px-0.5 text-white/90 font-medium">Score</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-white/5">
                    {(() => {
                      const indicators = Object.entries(tradingMetrics.scoreBreakdown);
                      const rows = [];
                      
                      for (let i = 0; i < indicators.length; i += 2) {
                        const [indicator1, score1] = indicators[i];
                        const [indicator2, score2] = indicators[i + 1] || ['', 0];
                        
                        const formatName = (name: string) => name
                          .replace(/([A-Z])/g, ' $1')
                          .replace(/^./, str => str.toUpperCase())
                          .replace('Rsi', 'RSI')
                          .replace('Macd', 'MACD')
                          .replace('Ema', 'EMA')
                          .replace('Adx', 'ADX')
                          .replace('Cci', 'CCI')
                          .replace('Mfi', 'MFI')
                          .replace('Atr', 'ATR')
                          .replace('Roc', 'ROC')
                          .replace('Cmo', 'CMO')
                          .replace('Kst', 'KST')
                          .replace('Pvt', 'PVT')
                          .replace('Eom', 'EOM')
                          .replace('Vpci', 'VPCI')
                          .replace('Nvi', 'NVI')
                          .replace('Pvi', 'PVI')
                          .replace('Bop', 'BOP')
                          .replace('Ppo', 'PPO')
                          .replace('Stc', 'STC')
                          .replace('Ao', 'AO')
                          .replace('Ac', 'AC')
                          .replace('Frama', 'FRAMA')
                          .replace('Kama', 'KAMA')
                          .replace('Zlema', 'ZLEMA')
                          .replace('Hma', 'HMA')
                          .replace('Trima', 'TRIMA')
                          .replace('Vidya', 'VIDYA')
                          .replace('Jma', 'JMA')
                          .replace('Rmi', 'RMI')
                          .replace('Imi', 'IMI')
                          .replace('Psy', 'PSY');
                        
                        const displayName1 = formatName(indicator1);
                        const displayName2 = indicator2 ? formatName(indicator2) : '';
                        
                        const numericScore1 = score1 || 0;
                        const numericScore2 = score2 || 0;
                        
                        const isPositive1 = numericScore1 > 0;
                        const isNeutral1 = numericScore1 === 0;
                        const isPositive2 = numericScore2 > 0;
                        const isNeutral2 = numericScore2 === 0;
                        
                        const getBgColor1 = () => isPositive1 ? 'bg-green-500/10' : isNeutral1 ? 'bg-gray-500/10' : 'bg-red-500/10';
                        const getBgColor2 = () => indicator2 ? (isPositive2 ? 'bg-green-500/10' : isNeutral2 ? 'bg-gray-500/10' : 'bg-red-500/10') : '';
                        
                        rows.push(
                          <tr key={i} className="hover:bg-white/5 transition-colors">
                            <td className={`py-0.5 px-0.5 text-white/90 ${getBgColor1()}`}>{displayName1}</td>
                            <td className={`py-0.5 px-0.5 text-right font-medium ${getBgColor1()}`}>
                              <span className={`${
                                isPositive1 ? 'text-green-300' : 
                                isNeutral1 ? 'text-gray-300' : 'text-red-300'
                              }`}>
                                {isPositive1 ? '+' : ''}{numericScore1}
                              </span>
                            </td>
                            <td className={`py-0.5 px-0.5 text-white/90 ${getBgColor2()}`}>{displayName2}</td>
                            <td className={`py-0.5 px-0.5 text-right font-medium ${getBgColor2()}`}>
                              {indicator2 && (
                                <span className={`${
                                  isPositive2 ? 'text-green-300' : 
                                  isNeutral2 ? 'text-gray-300' : 'text-red-300'
                                }`}>
                                  {isPositive2 ? '+' : ''}{numericScore2}
                                </span>
                              )}
                            </td>
                          </tr>
                        );
                      }
                      
                      return rows;
                    })()}
                    
                    <tr className="bg-white/10 border-t-2 border-white/20">
                      <td className="py-0.5 px-0.5 text-center">
                        <span className="text-green-300 font-medium">+{Object.values(tradingMetrics.scoreBreakdown).filter(score => (score || 0) > 0).length}</span>
                      </td>
                      <td className="py-0.5 px-0.5 text-center">
                        <span className="text-red-300 font-medium">-{Object.values(tradingMetrics.scoreBreakdown).filter(score => (score || 0) < 0).length}</span>
                      </td>
                      <td className="py-0.5 px-0.5 text-center">
                        <span className="text-gray-300 font-medium">={Object.values(tradingMetrics.scoreBreakdown).filter(score => (score || 0) === 0).length}</span>
                      </td>
                      <td className="py-0.5 px-0.5 text-center">
                        <div className="flex items-center justify-center space-x-1">
                          <span className="font-bold text-white">
                            {Object.values(tradingMetrics.scoreBreakdown).reduce((sum, score) => sum + (score || 0), 0)}
                          </span>
                          <span className={`px-1 py-0.5 rounded text-xs font-medium ${
                            tradingMetrics.technicalScore >= 75 ? 'bg-green-500/20 text-green-300' :
                            tradingMetrics.technicalScore >= 50 ? 'bg-yellow-500/20 text-yellow-300' :
                            'bg-red-500/20 text-red-300'
                          }`}>
                            {tradingMetrics.technicalScore >= 75 ? 'STRONG' :
                             tradingMetrics.technicalScore >= 50 ? 'MOD' : 'WEAK'}
                          </span>
                        </div>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>

            {/* Right Column - Market Signals */}
            <div className="border-t border-white/10 pt-2">
              <div className="flex items-center space-x-2 mb-2 justify-center">
                <Activity className="w-4 h-4 text-orange-400" />
                <h4 className="text-white font-semibold text-xs">Market Signals</h4>
              </div>
              
              <div 
                className="overflow-y-scroll rounded border border-white/10 bg-black/20"
                style={{
                  height: '450px',
                  scrollbarWidth: 'thin',
                  scrollbarColor: '#6B7280 #374151'
                }}
              >
                <table className="w-full" style={{ fontSize: '10px' }}>
                  <thead className="sticky top-0 bg-black/80 backdrop-blur-sm">
                    <tr className="bg-white/10 border-b border-white/20">
                      <th className="text-left py-0.5 px-0.5 text-white/90 font-medium">Indicator</th>
                      <th className="text-right py-0.5 px-0.5 text-white/90 font-medium">Value</th>
                      <th className="text-center py-0.5 px-0.5 text-white/90 font-medium">Signal</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-white/5">
                    <tr className="hover:bg-white/5 transition-colors">
                      <td className="py-0.5 px-0.5 text-white/90">RSI</td>
                      <td className="py-0.5 px-0.5 text-right text-white">{data.technical_indicators.RSI.toFixed(0)}</td>
                      <td className="py-0.5 px-0.5 text-center">
                        <span className={`px-1 py-0.5 rounded ${
                          data.technical_indicators.RSI > 70 ? 'bg-red-500/20 text-red-300' :
                          data.technical_indicators.RSI < 30 ? 'bg-green-500/20 text-green-300' :
                          'bg-blue-500/20 text-blue-300'
                        }`}>
                          {data.technical_indicators.RSI > 70 ? 'OB' :
                           data.technical_indicators.RSI < 30 ? 'OS' : 'N'}
                        </span>
                      </td>
                    </tr>
                    
                    <tr className="hover:bg-white/5 transition-colors">
                      <td className="py-0.5 px-0.5 text-white/90">MACD</td>
                      <td className="py-0.5 px-0.5 text-right text-white">{data.technical_indicators.MACD.toFixed(2)}</td>
                      <td className="py-0.5 px-0.5 text-center">
                        <span className={`px-1 py-0.5 rounded ${
                          data.technical_indicators.MACD > data.technical_indicators.MACD_Signal ? 
                          'bg-green-500/20 text-green-300' : 'bg-red-500/20 text-red-300'
                        }`}>
                          {data.technical_indicators.MACD > data.technical_indicators.MACD_Signal ? 'Bull' : 'Bear'}
                        </span>
                      </td>
                    </tr>

                    <tr className="hover:bg-white/5 transition-colors">
                      <td className="py-0.5 px-0.5 text-white/90">Stochastic</td>
                      <td className="py-0.5 px-0.5 text-right text-white">{(data.technical_indicators.Stoch_K || 50).toFixed(0)}</td>
                      <td className="py-0.5 px-0.5 text-center">
                        <span className={`px-1 py-0.5 rounded ${
                          (data.technical_indicators.Stoch_K || 50) > 80 ? 'bg-red-500/20 text-red-300' :
                          (data.technical_indicators.Stoch_K || 50) < 20 ? 'bg-green-500/20 text-green-300' :
                          'bg-blue-500/20 text-blue-300'
                        }`}>
                          {(data.technical_indicators.Stoch_K || 50) > 80 ? 'OB' :
                           (data.technical_indicators.Stoch_K || 50) < 20 ? 'OS' : 'N'}
                        </span>
                      </td>
                    </tr>

                    <tr className="hover:bg-white/5 transition-colors">
                      <td className="py-0.5 px-0.5 text-white/90">ADX</td>
                      <td className="py-0.5 px-0.5 text-right text-white">{(data.technical_indicators.ADX || 25).toFixed(0)}</td>
                      <td className="py-0.5 px-0.5 text-center">
                        <span className={`px-1 py-0.5 rounded ${
                          (data.technical_indicators.ADX || 25) > 25 ? 'bg-green-500/20 text-green-300' : 'bg-yellow-500/20 text-yellow-300'
                        }`}>
                          {(data.technical_indicators.ADX || 25) > 25 ? 'Strong' : 'Weak'}
                        </span>
                      </td>
                    </tr>

                    <tr className="hover:bg-white/5 transition-colors">
                      <td className="py-0.5 px-0.5 text-white/90">Volatility</td>
                      <td className="py-0.5 px-0.5 text-right text-white">{data.technical_indicators.Volatility.toFixed(2)}</td>
                      <td className="py-0.5 px-0.5 text-center">
                        <span className={`px-1 py-0.5 rounded ${
                          data.technical_indicators.Volatility > 0.05 ? 'bg-red-500/20 text-red-300' :
                          data.technical_indicators.Volatility > 0.02 ? 'bg-yellow-500/20 text-yellow-300' :
                          'bg-green-500/20 text-green-300'
                        }`}>
                          {data.technical_indicators.Volatility > 0.05 ? 'High' :
                           data.technical_indicators.Volatility > 0.02 ? 'Med' : 'Low'}
                        </span>
                      </td>
                    </tr>

                    <tr className="hover:bg-white/5 transition-colors">
                      <td className="py-0.5 px-0.5 text-white/90">Williams %R</td>
                      <td className="py-0.5 px-0.5 text-right text-white">{(data.technical_indicators.Williams_R || -50).toFixed(0)}</td>
                      <td className="py-0.5 px-0.5 text-center">
                        <span className={`px-1 py-0.5 rounded ${
                          (data.technical_indicators.Williams_R || -50) > -20 ? 'bg-red-500/20 text-red-300' :
                          (data.technical_indicators.Williams_R || -50) < -80 ? 'bg-green-500/20 text-green-300' :
                          'bg-blue-500/20 text-blue-300'
                        }`}>
                          {(data.technical_indicators.Williams_R || -50) > -20 ? 'OB' :
                           (data.technical_indicators.Williams_R || -50) < -80 ? 'OS' : 'N'}
                        </span>
                      </td>
                    </tr>

                    <tr className="hover:bg-white/5 transition-colors">
                      <td className="py-0.5 px-0.5 text-white/90">CCI</td>
                      <td className="py-0.5 px-0.5 text-right text-white">{(data.technical_indicators.CCI || 0).toFixed(0)}</td>
                      <td className="py-0.5 px-0.5 text-center">
                        <span className={`px-1 py-0.5 rounded ${
                          (data.technical_indicators.CCI || 0) > 100 ? 'bg-red-500/20 text-red-300' :
                          (data.technical_indicators.CCI || 0) < -100 ? 'bg-green-500/20 text-green-300' :
                          'bg-blue-500/20 text-blue-300'
                        }`}>
                          {(data.technical_indicators.CCI || 0) > 100 ? 'OB' :
                           (data.technical_indicators.CCI || 0) < -100 ? 'OS' : 'N'}
                        </span>
                      </td>
                    </tr>

                    <tr className="hover:bg-white/5 transition-colors">
                      <td className="py-0.5 px-0.5 text-white/90">MFI</td>
                      <td className="py-0.5 px-0.5 text-right text-white">{(data.technical_indicators.MFI || 50).toFixed(0)}</td>
                      <td className="py-0.5 px-0.5 text-center">
                        <span className={`px-1 py-0.5 rounded ${
                          (data.technical_indicators.MFI || 50) > 80 ? 'bg-red-500/20 text-red-300' :
                          (data.technical_indicators.MFI || 50) < 20 ? 'bg-green-500/20 text-green-300' :
                          'bg-blue-500/20 text-blue-300'
                        }`}>
                          {(data.technical_indicators.MFI || 50) > 80 ? 'OB' :
                           (data.technical_indicators.MFI || 50) < 20 ? 'OS' : 'N'}
                        </span>
                      </td>
                    </tr>

                    <tr className="hover:bg-white/5 transition-colors">
                      <td className="py-0.5 px-0.5 text-white/90">ROC</td>
                      <td className="py-0.5 px-0.5 text-right text-white">{(data.technical_indicators.ROC || 0).toFixed(1)}%</td>
                      <td className="py-0.5 px-0.5 text-center">
                        <span className={`px-1 py-0.5 rounded ${
                          (data.technical_indicators.ROC || 0) > 5 ? 'bg-green-500/20 text-green-300' :
                          (data.technical_indicators.ROC || 0) < -5 ? 'bg-red-500/20 text-red-300' :
                          'bg-blue-500/20 text-blue-300'
                        }`}>
                          {(data.technical_indicators.ROC || 0) > 5 ? 'Up' :
                           (data.technical_indicators.ROC || 0) < -5 ? 'Down' : 'N'}
                        </span>
                      </td>
                    </tr>

                    <tr className="hover:bg-white/5 transition-colors">
                      <td className="py-0.5 px-0.5 text-white/90">Aroon Osc</td>
                      <td className="py-0.5 px-0.5 text-right text-white">{(data.technical_indicators.Aroon_Oscillator || 0).toFixed(0)}</td>
                      <td className="py-0.5 px-0.5 text-center">
                        <span className={`px-1 py-0.5 rounded ${
                          (data.technical_indicators.Aroon_Oscillator || 0) > 50 ? 'bg-green-500/20 text-green-300' :
                          (data.technical_indicators.Aroon_Oscillator || 0) < -50 ? 'bg-red-500/20 text-red-300' :
                          'bg-yellow-500/20 text-yellow-300'
                        }`}>
                          {(data.technical_indicators.Aroon_Oscillator || 0) > 50 ? 'Bull' :
                           (data.technical_indicators.Aroon_Oscillator || 0) < -50 ? 'Bear' : 'Side'}
                        </span>
                      </td>
                    </tr>

                    <tr className="hover:bg-white/5 transition-colors">
                      <td className="py-0.5 px-0.5 text-white/90">Ultimate Osc</td>
                      <td className="py-0.5 px-0.5 text-right text-white">{(data.technical_indicators.UO || 50).toFixed(0)}</td>
                      <td className="py-0.5 px-0.5 text-center">
                        <span className={`px-1 py-0.5 rounded ${
                          (data.technical_indicators.UO || 50) > 70 ? 'bg-red-500/20 text-red-300' :
                          (data.technical_indicators.UO || 50) < 30 ? 'bg-green-500/20 text-green-300' :
                          'bg-blue-500/20 text-blue-300'
                        }`}>
                          {(data.technical_indicators.UO || 50) > 70 ? 'OB' :
                           (data.technical_indicators.UO || 50) < 30 ? 'OS' : 'N'}
                        </span>
                      </td>
                    </tr>

                    <tr className="hover:bg-white/5 transition-colors">
                      <td className="py-0.5 px-0.5 text-white/90">ATR</td>
                      <td className="py-0.5 px-0.5 text-right text-white">{(data.technical_indicators.ATR || 1).toFixed(2)}</td>
                      <td className="py-0.5 px-0.5 text-center">
                        <span className={`px-1 py-0.5 rounded ${
                          (data.technical_indicators.ATR || 1) > data.current_price * 0.02 ? 'bg-red-500/20 text-red-300' :
                          (data.technical_indicators.ATR || 1) > data.current_price * 0.01 ? 'bg-yellow-500/20 text-yellow-300' :
                          'bg-green-500/20 text-green-300'
                        }`}>
                          {(data.technical_indicators.ATR || 1) > data.current_price * 0.02 ? 'High' :
                           (data.technical_indicators.ATR || 1) > data.current_price * 0.01 ? 'Med' : 'Low'}
                        </span>
                      </td>
                    </tr>

                    <tr className="hover:bg-white/5 transition-colors">
                      <td className="py-0.5 px-0.5 text-white/90">CMF</td>
                      <td className="py-0.5 px-0.5 text-right text-white">{(data.technical_indicators.CMF || 0).toFixed(3)}</td>
                      <td className="py-0.5 px-0.5 text-center">
                        <span className={`px-1 py-0.5 rounded ${
                          (data.technical_indicators.CMF || 0) > 0.1 ? 'bg-green-500/20 text-green-300' :
                          (data.technical_indicators.CMF || 0) < -0.1 ? 'bg-red-500/20 text-red-300' :
                          'bg-blue-500/20 text-blue-300'
                        }`}>
                          {(data.technical_indicators.CMF || 0) > 0.1 ? 'Buy' :
                           (data.technical_indicators.CMF || 0) < -0.1 ? 'Sell' : 'N'}
                        </span>
                      </td>
                    </tr>

                    <tr className="hover:bg-white/5 transition-colors">
                      <td className="py-0.5 px-0.5 text-white/90">Momentum</td>
                      <td className="py-0.5 px-0.5 text-right text-white">{(data.technical_indicators.Momentum || 0).toFixed(2)}</td>
                      <td className="py-0.5 px-0.5 text-center">
                        <span className={`px-1 py-0.5 rounded ${
                          (data.technical_indicators.Momentum || 0) > 0 ? 'bg-green-500/20 text-green-300' : 'bg-red-500/20 text-red-300'
                        }`}>
                          {(data.technical_indicators.Momentum || 0) > 0 ? 'Up' : 'Down'}
                        </span>
                      </td>
                    </tr>

                    <tr className="hover:bg-white/5 transition-colors">
                      <td className="py-0.5 px-0.5 text-white/90">Fisher</td>
                      <td className="py-0.5 px-0.5 text-right text-white">{(data.technical_indicators.Fisher || 0).toFixed(2)}</td>
                      <td className="py-0.5 px-0.5 text-center">
                        <span className={`px-1 py-0.5 rounded ${
                          (data.technical_indicators.Fisher || 0) > 1.5 ? 'bg-red-500/20 text-red-300' :
                          (data.technical_indicators.Fisher || 0) < -1.5 ? 'bg-green-500/20 text-green-300' :
                          'bg-blue-500/20 text-blue-300'
                        }`}>
                          {(data.technical_indicators.Fisher || 0) > 1.5 ? 'OB' :
                           (data.technical_indicators.Fisher || 0) < -1.5 ? 'OS' : 'N'}
                        </span>
                      </td>
                    </tr>

                    <tr className="hover:bg-white/5 transition-colors">
                      <td className="py-0.5 px-0.5 text-white/90">Awesome Osc</td>
                      <td className="py-0.5 px-0.5 text-right text-white">{(data.technical_indicators.AO || 0).toFixed(3)}</td>
                      <td className="py-0.5 px-0.5 text-center">
                        <span className={`px-1 py-0.5 rounded ${
                          (data.technical_indicators.AO || 0) > 0 ? 'bg-green-500/20 text-green-300' : 'bg-red-500/20 text-red-300'
                        }`}>
                          {(data.technical_indicators.AO || 0) > 0 ? 'Bull' : 'Bear'}
                        </span>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
          
          {/* Time-based Info */}
          <div className="border-t border-white/10 pt-3 mt-4">
            <div className="flex items-center justify-between mb-1">
              <div className="flex items-center space-x-2">
                <Clock className="w-3 h-3 text-orange-400" />
                <span className="text-orange-300 text-xs">
                  {data.prediction_timeframe || data.analysis_type || 'Trading'} outlook
                </span>
              </div>
              {data.hours_remaining !== undefined && (
                <span className="text-orange-200 text-xs">
                  {data.hours_remaining > 0 ? `${data.hours_remaining}h ` : ''}
                  {data.minutes_remaining}m left
                </span>
              )}
            </div>
            
            {data.prediction_target_date && (
              <div className="text-xs text-white/60">
                Target: {data.prediction_target_date} at {data.prediction_target_time}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
})

export default TradingInsights