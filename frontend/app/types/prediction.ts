export interface TechnicalIndicators {
  RSI: number
  EMA_20: number
  EMA_50: number
  MACD: number
  MACD_Signal: number
  MACD_Histogram: number
  BB_Upper: number
  BB_Middle: number
  BB_Lower: number
  Volume_SMA: number
  Price_Change: number
  High_Low_Ratio: number
  Close_Open_Ratio: number
  Volatility: number
  Support: number
  Resistance: number
  Stoch_K: number
  Stoch_D: number
  Williams_R: number
  CCI: number
  ATR: number
  ADX: number
  MFI: number
  PSAR: number
  UO: number
  ROC: number
  Momentum: number
  Aroon_Up: number
  Aroon_Down: number
  Aroon_Oscillator: number
  CMF: number
  RVI: number
  DPO: number
  TRIX: number
  
  // New Advanced Indicators
  // Keltner Channels
  KC_Upper: number
  KC_Middle: number
  KC_Lower: number
  
  // Donchian Channels
  DC_Upper: number
  DC_Lower: number
  
  // Ichimoku Cloud
  Tenkan_Sen: number
  Kijun_Sen: number
  Senkou_Span_A: number
  Senkou_Span_B: number
  Chikou_Span: number
  
  // Elder Ray
  Bull_Power: number
  Bear_Power: number
  
  // Advanced Oscillators
  CMO: number
  KST: number
  PVT: number
  EOM: number
  VPCI: number
  NVI: number
  PVI: number
  AD_Oscillator: number
  Klinger: number
  Mass_Index: number
  Coppock: number
  VI_Plus: number
  VI_Minus: number
  BOP: number
  PPO: number
  STC: number
  AO: number
  AC: number
  Gator_Upper: number
  Gator_Lower: number
  
  // Advanced Moving Averages
  FRAMA: number
  KAMA: number
  ZLEMA: number
  HMA: number
  T3: number
  TRIMA: number
  VIDYA: number
  McGinley: number
  JMA: number
  Laguerre: number
  
  // Ehlers Indicators
  Fisher: number
  ITrend: number
  Cyber_Cycle: number
  Rainbow: number
  
  // Additional Indicators
  RMI: number
  IMI: number
  PSY: number
}

export interface OHLCData {
  Date: string
  Open: number
  High: number
  Low: number
  Close: number
  Volume: number
  VWAP?: number
  MFI?: number
  OBV?: number
  AD_Line?: number
  Buying_Pressure?: number
  Selling_Pressure?: number
  Institutional_Activity?: number
}

export interface ChartData {
  ohlc: OHLCData[]
  indicators: TechnicalIndicators[]
}

export interface OrderFlowAnalysis {
  volume_profile: {
    poc_price: number
    val_price: number
    vah_price: number
    current_vs_poc: string
    in_value_area: boolean
  }
  microstructure: {
    avg_spread_proxy: number
    price_impact_correlation: number
    reversal_rate: number
    market_efficiency: string
  }
  flow_classification: {
    institutional_buying_days: number
    institutional_selling_days: number
    retail_activity_days: number
    institutional_ratio: number
    net_institutional_flow: string
    large_block_frequency: number
    flow_classification: string
  }
  liquidity: {
    liquidity_score: number
    liquidity_rating: string
    volume_volatility: number
    liquidity_stress: string
  }
  flow_momentum: {
    vwap_momentum: number
    mfi_momentum: number
    obv_momentum: number
    ad_momentum: number
    flow_direction: string
    flow_strength: number
  }
}

export interface TradingStrategy {
  type: string
  hold_time: string
  risk_level: string
  recommended_stop_loss: string
  recommended_take_profit: string
}

export interface TradingMetrics {
  technicalScore: number
  scoreBreakdown: {
    // Original indicators
    rsi: number
    macd: number
    ema: number
    stochastic: number
    williams: number
    cci: number
    adx: number
    mfi: number
    uo: number
    roc: number
    aroon: number
    cmf: number
    rvi: number
    bollinger: number
    volatility: number
    momentum: number
    
    // New advanced indicators
    cmo: number
    kst: number
    stc: number
    ao: number
    ac: number
    fisher: number
    vortex: number
    bop: number
    ppo: number
    klinger: number
    eom: number
    mass_index: number
    coppock: number
    rmi: number
    imi: number
    psy: number
    advanced_ma: number
    ichimoku: number
    keltner: number
    donchian: number
    elder_ray: number
  }
  riskLevel: string
  positionSize: number
  stopLoss: number
  takeProfit: number
  riskReward: number
}

export interface TargetPrice {
  price: number
  probability: number
  distance_pct: number
  method: string
}

export interface TargetPrices {
  conservative?: TargetPrice
  moderate?: TargetPrice
  aggressive?: TargetPrice
}

export interface RiskReward {
  reward_amount: number
  risk_amount: number
  risk_reward_ratio: number
  stop_loss_price: number
  stop_loss_pct: number
}

export interface TargetPriceAnalysis {
  current_price: number
  prediction_direction: string
  confidence: number
  technical_score: number
  target_prices: TargetPrices
  individual_methods: any
  risk_reward_analysis: { [key: string]: RiskReward }
  recommendation: {
    strength: string
    technical_score: number
    confidence: number
    primary_target?: TargetPrice
    summary: string
  }
}

export interface BinaryTradeAnalysis {
  recommendation: 'CALL' | 'PUT'
  confidence_level: 'HIGH' | 'MEDIUM' | 'LOW'
  win_probability: number
  entry_price: number
  strike_price: number
  expiry_time: string
  expected_move_pct: number
  technical_summary: {
    trend_strength: number
    momentum: 'STRONG' | 'MODERATE' | 'WEAK'
    volatility: 'HIGH' | 'MEDIUM' | 'LOW'
    rsi_signal: 'BUY' | 'SELL' | 'NEUTRAL'
    macd_signal: 'BUY' | 'SELL' | 'NEUTRAL'
    support_resistance: 'NEAR_SUPPORT' | 'NEAR_RESISTANCE' | 'NEUTRAL'
  }
  key_factors: string[]
  risk_warning: string
  max_loss: number
  max_profit: number
}

export interface PredictionData {
  symbol: string
  analysis_type?: string
  direction: 'UP' | 'DOWN'
  confidence: number
  current_price: number
  technical_indicators: TechnicalIndicators
  chart_data: ChartData
  order_flow_analysis?: OrderFlowAnalysis
  binary_trade_analysis?: BinaryTradeAnalysis
  trading_metrics?: TradingMetrics
  target_prices?: TargetPriceAnalysis
  interval?: string
  prediction_target_date?: string
  prediction_target_time?: string
  prediction_target_datetime?: string
  hours_remaining?: number
  minutes_remaining?: number
  prediction_timeframe?: string
  trading_strategy?: TradingStrategy
}

export interface SearchResult {
  symbol: string
  name: string
}