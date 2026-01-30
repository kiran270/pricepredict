'use client'

import { useState } from 'react'
import Nifty50Dashboard from './Nifty50Dashboard'
import BankNiftyDashboard from './BankNiftyDashboard'
import Nifty500Dashboard from './Nifty500Dashboard'
import PennyStocksDashboard from './PennyStocksDashboard'
import BTSTDashboard from './BTSTDashboard'
import FundamentalsDashboard from './FundamentalsDashboard'

type TabType = 'nifty50' | 'banknifty' | 'nifty500' | 'pennystocks' | 'btst' | 'fundamentals'

const TradingDashboard = () => {
  const [activeTab, setActiveTab] = useState<TabType>('nifty50')

  const tabs = [
    { id: 'nifty50', label: 'Nifty 50', icon: '🇮🇳' },
    { id: 'banknifty', label: 'Bank Nifty', icon: '🏦' },
    { id: 'nifty500', label: 'Nifty 500', icon: '📊' },
    { id: 'pennystocks', label: 'Penny Stocks', icon: '💰' },
    { id: 'btst', label: 'BTST', icon: '🚀' },
    { id: 'fundamentals', label: 'Fundamentals', icon: '💎' }
  ]

  const renderContent = () => {
    switch (activeTab) {
      case 'nifty50':
        return <Nifty50Dashboard />
      case 'banknifty':
        return <BankNiftyDashboard />
      case 'nifty500':
        return <Nifty500Dashboard />
      case 'pennystocks':
        return <PennyStocksDashboard />
      case 'btst':
        return <BTSTDashboard />
      case 'fundamentals':
        return <FundamentalsDashboard />
      default:
        return <Nifty50Dashboard />
    }
  }

  return (
    <div className="glass-card h-full flex flex-col">
      {/* Tab Navigation */}
      <div className="flex border-b border-white/10">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id as TabType)}
            className={`flex items-center gap-2 px-6 py-4 text-sm font-medium transition-all duration-200 ${
              activeTab === tab.id
                ? 'text-white border-b-2 border-blue-500 bg-white/5'
                : 'text-white/60 hover:text-white/80 hover:bg-white/5'
            }`}
          >
            <span className="text-lg">{tab.icon}</span>
            {tab.label}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      <div className="flex-1 overflow-hidden">
        {renderContent()}
      </div>
    </div>
  )
}

export default TradingDashboard