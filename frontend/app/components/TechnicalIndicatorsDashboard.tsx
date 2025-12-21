'use client'

import { useState, useMemo } from 'react'
import { TechnicalIndicators } from '../types/prediction'
import { 
  TrendingUp, 
  TrendingDown, 
  Activity,
  BarChart3,
  Zap,
  Target,
  Layers,
  Gauge,
  Waves,
  Filter,
  ChevronDown,
  ChevronUp,
  Eye,
  EyeOff
} from 'lucide-react'

interface TechnicalIndicatorsDashboardProps {
  indicators: TechnicalIndicators
  symbol: string
}

interface IndicatorGroup {
  name: string
  icon: React.ReactNode
  color: string
  indicators: Array<{
    key: keyof TechnicalIndicators
    name: string
    description: string
    getValue: (value: number) => string
    getSignal: (value: number, indicators: TechnicalIndicators) => {
      signal: 'BUY' | 'SELL' | 'NEUTRAL'
      strength: 'STRONG' | 'MODERATE' | 'WEAK'
      color: string
    }
  }>
}

export default function TechnicalIndicatorsDashboard({ indicators, symbol }: TechnicalIndicatorsDashboardProps) {
  const [expandedGroups, setExpandedGroups] = useState<Set<string>>(new Set(['Momentum Oscillators']))
  const [showAllIndicators, setShowAllIndicators] = useState(false)

  const toggleGroup = (groupName: string) => {
    const newExpanded = new Set(expandedGroups)
    if (newExpanded.has(groupName)) {
      newExpanded.delete(groupName)
    } else {
      newExpanded.add(groupName)
    }
    setExpandedGroups(newExpanded)
  }

  const indicatorGroups: IndicatorGroup[] = useMemo(() => [
    {
      name: 'Momentum Oscillators',
      icon: <Activity className="w-4 h-4" />,
      color: 'from-blue-500 to-cyan-500',
      indicators: [
        {
          key: 'RSI',
          name: 'Relative Strength Index',
          description: 'Measures overbought/oversold conditions',
          getValue: (value) => value.toFixed(1),
          getSignal: (value) => ({
            signal: value > 70 ? 'SELL' : value < 30 ? 'BUY' : 'NEUTRAL',
            strength: value > 80 || value < 20 ? 'STRONG' : value > 70 || value < 30 ? 'MODERATE' : 'WEAK',
            color: value > 70 ? 'text-red-400' : value < 30 ? 'text-green-400' : 'text-blue-400'
          })
        },
        {
          key: 'Stoch_K',
          name: 'Stochastic %K',
          description: 'Fast stochastic oscillator',
          getValue: (value) => value.toFixed(1),
          getSignal: (value) => ({
            signal: value > 80 ? 'SELL' : value < 20 ? 'BUY' : 'NEUTRAL',
            strength: value > 85 || value < 15 ? 'STRONG' : value > 80 || value < 20 ? 'MODERATE' : 'WEAK',
            color: value > 80 ? 'text-red-400' : value < 20 ? 'text-green-400' : 'text-blue-400'
          })
        },
        {
          key: 'Williams_R',
          name: 'Williams %R',
          description: 'Momentum oscillator similar to stochastic',
          getValue: (value) => value.toFixed(1),
          getSignal: (value) => ({
            signal: value > -20 ? 'SELL' : value < -80 ? 'BUY' : 'NEUTRAL',
            strength: value > -10 || value < -90 ? 'STRONG' : value > -20 || value < -80 ? 'MODERATE' : 'WEAK',
            color: value > -20 ? 'text-red-400' : value < -80 ? 'text-green-400' : 'text-blue-400'
          })
        },
        {
          key: 'CCI',
          name: 'Commodity Channel Index',
          description: 'Identifies cyclical trends',
          getValue: (value) => value.toFixed(1),
          getSignal: (value) => ({
            signal: value > 100 ? 'SELL' : value < -100 ? 'BUY' : 'NEUTRAL',
            strength: Math.abs(value) > 200 ? 'STRONG' : Math.abs(value) > 100 ? 'MODERATE' : 'WEAK',
            color: value > 100 ? 'text-red-400' : value < -100 ? 'text-green-400' : 'text-blue-400'
          })
        },
        {
          key: 'MFI',
          name: 'Money Flow Index',
          description: 'Volume-weighted RSI',
          getValue: (value) => value.toFixed(1),
          getSignal: (value) => ({
            signal: value > 80 ? 'SELL' : value < 20 ? 'BUY' : 'NEUTRAL',
            strength: value > 85 || value < 15 ? 'STRONG' : value > 80 || value < 20 ? 'MODERATE' : 'WEAK',
            color: value > 80 ? 'text-red-400' : value < 20 ? 'text-green-400' : 'text-blue-400'
          })
        },
        {
          key: 'UO',
          name: 'Ultimate Oscillator',
          description: 'Multi-timeframe momentum',
          getValue: (value) => value.toFixed(1),
          getSignal: (value) => ({
            signal: value > 70 ? 'SELL' : value < 30 ? 'BUY' : 'NEUTRAL',
            strength: value > 80 || value < 20 ? 'STRONG' : value > 70 || value < 30 ? 'MODERATE' : 'WEAK',
            color: value > 70 ? 'text-red-400' : value < 30 ? 'text-green-400' : 'text-blue-400'
          })
        }
      ]
    },
    {
      name: 'Trend Indicators',
      icon: <TrendingUp className="w-4 h-4" />,
      color: 'from-green-500 to-emerald-500',
      indicators: [
        {
          key: 'MACD',
          name: 'MACD Line',
          description: 'Moving Average Convergence Divergence',
          getValue: (value) => value.toFixed(3),
          getSignal: (value, indicators) => ({
            signal: value > indicators.MACD_Signal ? 'BUY' : 'SELL',
            strength: Math.abs(value - indicators.MACD_Signal) > 0.5 ? 'STRONG' : 'MODERATE',
            color: value > indicators.MACD_Signal ? 'text-green-400' : 'text-red-400'
          })
        },
        {
          key: 'ADX',
          name: 'Average Directional Index',
          description: 'Trend strength measurement',
          getValue: (value) => value.toFixed(1),
          getSignal: (value) => ({
            signal: 'NEUTRAL',
            strength: value > 25 ? 'STRONG' : value > 20 ? 'MODERATE' : 'WEAK',
            color: value > 25 ? 'text-green-400' : value > 20 ? 'text-yellow-400' : 'text-red-400'
          })
        },
        {
          key: 'PSAR',
          name: 'Parabolic SAR',
          description: 'Stop and reverse trend indicator',
          getValue: (value) => value.toFixed(2),
          getSignal: (value, indicators) => ({
            signal: value < indicators.Close_Open_Ratio ? 'BUY' : 'SELL',
            strength: 'MODERATE',
            color: value < indicators.Close_Open_Ratio ? 'text-green-400' : 'text-red-400'
          })
        },
        {
          key: 'Aroon_Oscillator',
          name: 'Aroon Oscillator',
          description: 'Trend direction and strength',
          getValue: (value) => value.toFixed(1),
          getSignal: (value) => ({
            signal: value > 50 ? 'BUY' : value < -50 ? 'SELL' : 'NEUTRAL',
            strength: Math.abs(value) > 70 ? 'STRONG' : Math.abs(value) > 50 ? 'MODERATE' : 'WEAK',
            color: value > 50 ? 'text-green-400' : value < -50 ? 'text-red-400' : 'text-blue-400'
          })
        }
      ]
    },
    {
      name: 'Volume Indicators',
      icon: <BarChart3 className="w-4 h-4" />,
      color: 'from-purple-500 to-pink-500',
      indicators: [
        {
          key: 'CMF',
          name: 'Chaikin Money Flow',
          description: 'Volume-weighted accumulation/distribution',
          getValue: (value) => value.toFixed(3),
          getSignal: (value) => ({
            signal: value > 0.1 ? 'BUY' : value < -0.1 ? 'SELL' : 'NEUTRAL',
            strength: Math.abs(value) > 0.2 ? 'STRONG' : Math.abs(value) > 0.1 ? 'MODERATE' : 'WEAK',
            color: value > 0.1 ? 'text-green-400' : value < -0.1 ? 'text-red-400' : 'text-blue-400'
          })
        },
        {
          key: 'AD_Oscillator',
          name: 'A/D Oscillator',
          description: 'Accumulation/Distribution momentum',
          getValue: (value) => value.toFixed(0),
          getSignal: (value) => ({
            signal: value > 0 ? 'BUY' : 'SELL',
            strength: Math.abs(value) > 1000 ? 'STRONG' : 'MODERATE',
            color: value > 0 ? 'text-green-400' : 'text-red-400'
          })
        },
        {
          key: 'Klinger',
          name: 'Klinger Oscillator',
          description: 'Volume-based momentum',
          getValue: (value) => value.toFixed(0),
          getSignal: (value) => ({
            signal: value > 0 ? 'BUY' : 'SELL',
            strength: Math.abs(value) > 500 ? 'STRONG' : 'MODERATE',
            color: value > 0 ? 'text-green-400' : 'text-red-400'
          })
        },
        {
          key: 'EOM',
          name: 'Ease of Movement',
          description: 'Price movement efficiency',
          getValue: (value) => value.toFixed(3),
          getSignal: (value) => ({
            signal: value > 0 ? 'BUY' : 'SELL',
            strength: Math.abs(value) > 0.1 ? 'STRONG' : 'MODERATE',
            color: value > 0 ? 'text-green-400' : 'text-red-400'
          })
        }
      ]
    },
    {
      name: 'Advanced Moving Averages',
      icon: <Waves className="w-4 h-4" />,
      color: 'from-orange-500 to-red-500',
      indicators: [
        {
          key: 'KAMA',
          name: 'Kaufman Adaptive MA',
          description: 'Efficiency-based adaptive average',
          getValue: (value) => value.toFixed(2),
          getSignal: (value, indicators) => ({
            signal: indicators.Close_Open_Ratio > value ? 'BUY' : 'SELL',
            strength: 'MODERATE',
            color: indicators.Close_Open_Ratio > value ? 'text-green-400' : 'text-red-400'
          })
        },
        {
          key: 'HMA',
          name: 'Hull Moving Average',
          description: 'Low-lag responsive average',
          getValue: (value) => value.toFixed(2),
          getSignal: (value, indicators) => ({
            signal: indicators.Close_Open_Ratio > value ? 'BUY' : 'SELL',
            strength: 'MODERATE',
            color: indicators.Close_Open_Ratio > value ? 'text-green-400' : 'text-red-400'
          })
        },
        {
          key: 'T3',
          name: 'T3 Moving Average',
          description: 'Triple exponential smoothing',
          getValue: (value) => value.toFixed(2),
          getSignal: (value, indicators) => ({
            signal: indicators.Close_Open_Ratio > value ? 'BUY' : 'SELL',
            strength: 'MODERATE',
            color: indicators.Close_Open_Ratio > value ? 'text-green-400' : 'text-red-400'
          })
        },
        {
          key: 'ZLEMA',
          name: 'Zero Lag EMA',
          description: 'Reduced lag exponential average',
          getValue: (value) => value.toFixed(2),
          getSignal: (value, indicators) => ({
            signal: indicators.Close_Open_Ratio > value ? 'BUY' : 'SELL',
            strength: 'MODERATE',
            color: indicators.Close_Open_Ratio > value ? 'text-green-400' : 'text-red-400'
          })
        }
      ]
    },
    {
      name: 'Ichimoku Cloud',
      icon: <Layers className="w-4 h-4" />,
      color: 'from-teal-500 to-cyan-500',
      indicators: [
        {
          key: 'Tenkan_Sen',
          name: 'Tenkan-sen (Conversion)',
          description: '9-period conversion line',
          getValue: (value) => value.toFixed(2),
          getSignal: (value, indicators) => ({
            signal: value > indicators.Kijun_Sen ? 'BUY' : 'SELL',
            strength: 'MODERATE',
            color: value > indicators.Kijun_Sen ? 'text-green-400' : 'text-red-400'
          })
        },
        {
          key: 'Kijun_Sen',
          name: 'Kijun-sen (Base)',
          description: '26-period base line',
          getValue: (value) => value.toFixed(2),
          getSignal: (value, indicators) => ({
            signal: indicators.Close_Open_Ratio > value ? 'BUY' : 'SELL',
            strength: 'MODERATE',
            color: indicators.Close_Open_Ratio > value ? 'text-green-400' : 'text-red-400'
          })
        },
        {
          key: 'Senkou_Span_A',
          name: 'Senkou Span A',
          description: 'Leading span A (cloud top/bottom)',
          getValue: (value) => value.toFixed(2),
          getSignal: (value, indicators) => ({
            signal: value > indicators.Senkou_Span_B ? 'BUY' : 'SELL',
            strength: 'MODERATE',
            color: value > indicators.Senkou_Span_B ? 'text-green-400' : 'text-red-400'
          })
        },
        {
          key: 'Senkou_Span_B',
          name: 'Senkou Span B',
          description: 'Leading span B (cloud top/bottom)',
          getValue: (value) => value.toFixed(2),
          getSignal: (value, indicators) => ({
            signal: indicators.Close_Open_Ratio > value ? 'BUY' : 'SELL',
            strength: 'MODERATE',
            color: indicators.Close_Open_Ratio > value ? 'text-green-400' : 'text-red-400'
          })
        }
      ]
    },
    {
      name: 'Ehlers Indicators',
      icon: <Zap className="w-4 h-4" />,
      color: 'from-yellow-500 to-orange-500',
      indicators: [
        {
          key: 'Fisher',
          name: 'Fisher Transform',
          description: 'Gaussian probability distribution',
          getValue: (value) => value.toFixed(3),
          getSignal: (value) => ({
            signal: value > 1.5 ? 'SELL' : value < -1.5 ? 'BUY' : 'NEUTRAL',
            strength: Math.abs(value) > 2 ? 'STRONG' : Math.abs(value) > 1.5 ? 'MODERATE' : 'WEAK',
            color: value > 1.5 ? 'text-red-400' : value < -1.5 ? 'text-green-400' : 'text-blue-400'
          })
        },
        {
          key: 'ITrend',
          name: 'Instantaneous Trendline',
          description: 'Real-time trend detection',
          getValue: (value) => value.toFixed(2),
          getSignal: (value, indicators) => ({
            signal: indicators.Close_Open_Ratio > value ? 'BUY' : 'SELL',
            strength: 'MODERATE',
            color: indicators.Close_Open_Ratio > value ? 'text-green-400' : 'text-red-400'
          })
        },
        {
          key: 'Cyber_Cycle',
          name: 'Cyber Cycle',
          description: 'Market cycle identification',
          getValue: (value) => value.toFixed(3),
          getSignal: (value) => ({
            signal: value > 0 ? 'BUY' : 'SELL',
            strength: Math.abs(value) > 0.5 ? 'STRONG' : 'MODERATE',
            color: value > 0 ? 'text-green-400' : 'text-red-400'
          })
        }
      ]
    }
  ], [])

  const visibleGroups = showAllIndicators ? indicatorGroups : indicatorGroups.slice(0, 3)

  return (
    <div className="glass-card holographic-border">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-gradient-to-r from-purple-500/20 to-pink-500/20 rounded-lg">
            <Gauge className="w-5 h-5 text-purple-400" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-white">Technical Indicators</h3>
            <p className="text-white/60 text-sm">{symbol} • {Object.keys(indicators).length} indicators</p>
          </div>
        </div>
        <button
          onClick={() => setShowAllIndicators(!showAllIndicators)}
          className="flex items-center space-x-2 px-3 py-1.5 bg-white/10 hover:bg-white/20 rounded-lg transition-colors"
        >
          {showAllIndicators ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
          <span className="text-sm text-white/80">
            {showAllIndicators ? 'Show Less' : 'Show All'}
          </span>
        </button>
      </div>

      <div className="space-y-4">
        {visibleGroups.map((group) => (
          <div key={group.name} className="border border-white/10 rounded-xl overflow-hidden">
            <button
              onClick={() => toggleGroup(group.name)}
              className="w-full flex items-center justify-between p-4 bg-gradient-to-r from-white/5 to-white/10 hover:from-white/10 hover:to-white/15 transition-all"
            >
              <div className="flex items-center space-x-3">
                <div className={`p-2 bg-gradient-to-r ${group.color}/20 rounded-lg`}>
                  {group.icon}
                </div>
                <div className="text-left">
                  <h4 className="text-white font-semibold">{group.name}</h4>
                  <p className="text-white/60 text-sm">{group.indicators.length} indicators</p>
                </div>
              </div>
              {expandedGroups.has(group.name) ? 
                <ChevronUp className="w-5 h-5 text-white/60" /> : 
                <ChevronDown className="w-5 h-5 text-white/60" />
              }
            </button>

            {expandedGroups.has(group.name) && (
              <div className="p-4 bg-black/20">
                <div className="grid gap-3">
                  {group.indicators.map((indicator) => {
                    const value = indicators[indicator.key] || 0
                    const signal = indicator.getSignal(value, indicators)
                    
                    return (
                      <div key={indicator.key} className="flex items-center justify-between p-3 bg-white/5 rounded-lg hover:bg-white/10 transition-colors">
                        <div className="flex-1">
                          <div className="flex items-center space-x-2 mb-1">
                            <h5 className="text-white font-medium text-sm">{indicator.name}</h5>
                            <span className={`px-2 py-0.5 rounded text-xs font-medium ${
                              signal.signal === 'BUY' ? 'bg-green-500/20 text-green-300' :
                              signal.signal === 'SELL' ? 'bg-red-500/20 text-red-300' :
                              'bg-blue-500/20 text-blue-300'
                            }`}>
                              {signal.signal}
                            </span>
                            <span className={`px-1.5 py-0.5 rounded text-xs ${
                              signal.strength === 'STRONG' ? 'bg-white/20 text-white' :
                              signal.strength === 'MODERATE' ? 'bg-white/10 text-white/80' :
                              'bg-white/5 text-white/60'
                            }`}>
                              {signal.strength}
                            </span>
                          </div>
                          <p className="text-white/60 text-xs">{indicator.description}</p>
                        </div>
                        <div className="text-right">
                          <div className={`text-lg font-bold ${signal.color}`}>
                            {indicator.getValue(value)}
                          </div>
                        </div>
                      </div>
                    )
                  })}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>

      {!showAllIndicators && indicatorGroups.length > 3 && (
        <div className="mt-4 text-center">
          <button
            onClick={() => setShowAllIndicators(true)}
            className="text-white/60 hover:text-white text-sm flex items-center space-x-2 mx-auto"
          >
            <span>Show {indicatorGroups.length - 3} more groups</span>
            <ChevronDown className="w-4 h-4" />
          </button>
        </div>
      )}
    </div>
  )
}