'use client'

import { useEffect, useState } from 'react'
import { Activity } from 'lucide-react'

interface PerformanceMetrics {
  loadTime: number
  renderTime: number
  apiResponseTime: number
  memoryUsage: number
}

export default function PerformanceMonitor() {
  const [metrics, setMetrics] = useState<PerformanceMetrics | null>(null)
  const [showMetrics, setShowMetrics] = useState(false)

  useEffect(() => {
    // Monitor performance metrics
    const observer = new PerformanceObserver((list) => {
      const entries = list.getEntries()
      
      entries.forEach((entry) => {
        if (entry.entryType === 'navigation') {
          const navEntry = entry as PerformanceNavigationTiming
          setMetrics(prev => ({
            ...prev,
            loadTime: navEntry.loadEventEnd - navEntry.loadEventStart,
            renderTime: navEntry.domContentLoadedEventEnd - navEntry.domContentLoadedEventStart,
            apiResponseTime: 0,
            memoryUsage: (performance as any).memory?.usedJSHeapSize / 1024 / 1024 || 0
          }))
        }
      })
    })

    observer.observe({ entryTypes: ['navigation', 'measure'] })

    // Monitor memory usage
    const memoryInterval = setInterval(() => {
      if ((performance as any).memory) {
        setMetrics(prev => prev ? {
          ...prev,
          memoryUsage: (performance as any).memory.usedJSHeapSize / 1024 / 1024
        } : null)
      }
    }, 5000)

    return () => {
      observer.disconnect()
      clearInterval(memoryInterval)
    }
  }, [])

  if (!metrics) return null

  return (
    <div className="fixed bottom-4 right-4 z-50">
      <button
        onClick={() => setShowMetrics(!showMetrics)}
        className="p-2 bg-black/50 backdrop-blur-md border border-white/20 rounded-lg text-white hover:bg-white/10 transition-all"
        title="Performance Metrics"
      >
        <Activity size={16} />
      </button>
      
      {showMetrics && (
        <div className="absolute bottom-12 right-0 w-64 p-4 bg-black/80 backdrop-blur-md border border-white/20 rounded-xl text-white text-sm">
          <h4 className="font-bold mb-2 text-green-400">Performance Metrics</h4>
          <div className="space-y-1">
            <div className="flex justify-between">
              <span>Load Time:</span>
              <span className={metrics.loadTime > 3000 ? 'text-red-400' : 'text-green-400'}>
                {metrics.loadTime.toFixed(0)}ms
              </span>
            </div>
            <div className="flex justify-between">
              <span>Render Time:</span>
              <span className={metrics.renderTime > 1000 ? 'text-red-400' : 'text-green-400'}>
                {metrics.renderTime.toFixed(0)}ms
              </span>
            </div>
            <div className="flex justify-between">
              <span>Memory Usage:</span>
              <span className={metrics.memoryUsage > 100 ? 'text-red-400' : 'text-green-400'}>
                {metrics.memoryUsage.toFixed(1)}MB
              </span>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}