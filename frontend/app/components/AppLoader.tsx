'use client'

import { useEffect, useState } from 'react'

interface AppLoaderProps {
  onComplete: () => void
}

export default function AppLoader({ onComplete }: AppLoaderProps) {
  const [progress, setProgress] = useState(0)
  const [currentStep, setCurrentStep] = useState(0)

  const steps = [
    'Initializing Neural Networks...',
    'Loading Market Data Streams...',
    'Calibrating AI Models...',
    'Establishing Secure Connection...',
    'System Ready'
  ]

  useEffect(() => {
    const interval = setInterval(() => {
      setProgress(prev => {
        const newProgress = prev + Math.random() * 15 + 5
        
        if (newProgress >= 100) {
          clearInterval(interval)
          setTimeout(onComplete, 500)
          return 100
        }
        
        // Update step based on progress
        const stepIndex = Math.floor((newProgress / 100) * steps.length)
        setCurrentStep(Math.min(stepIndex, steps.length - 1))
        
        return newProgress
      })
    }, 200)

    return () => clearInterval(interval)
  }, [onComplete, steps.length])

  return (
    <div className="fixed inset-0 bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center z-50">
      {/* Animated Background */}
      <div className="absolute inset-0">
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_50%,rgba(59,130,246,0.1),transparent_50%)]"></div>
        {Array.from({ length: 100 }).map((_, i) => (
          <div
            key={i}
            className="absolute w-1 h-1 bg-blue-400 rounded-full animate-pulse"
            style={{
              left: `${Math.random() * 100}%`,
              top: `${Math.random() * 100}%`,
              animationDelay: `${Math.random() * 3}s`,
              animationDuration: `${2 + Math.random() * 2}s`,
            }}
          />
        ))}
      </div>

      <div className="relative z-10 text-center max-w-md mx-auto px-6">
        {/* Logo/Title */}
        <div className="mb-8">
          <h1 className="text-6xl font-black gradient-text neon-text font-cyber mb-4">
            STOCK ORACLE
          </h1>
          <div className="w-32 h-1 bg-gradient-to-r from-blue-500 via-purple-500 to-cyan-500 mx-auto rounded-full"></div>
        </div>

        {/* Central Loading Animation */}
        <div className="relative w-32 h-32 mx-auto mb-8">
          {/* Outer Ring */}
          <div className="absolute inset-0 border-4 border-blue-500/30 rounded-full animate-pulse"></div>
          
          {/* Middle Ring */}
          <div className="absolute inset-4 border-2 border-purple-500/50 rounded-full animate-pulse" style={{ animationDelay: '0.5s' }}></div>
          
          {/* Inner Core */}
          <div className="absolute inset-8 bg-gradient-to-r from-blue-500 to-purple-500 rounded-full animate-pulse" style={{ animationDelay: '1s' }}></div>
          
          {/* Progress Ring */}
          <svg className="absolute inset-0 w-full h-full">
            <circle
              cx="64"
              cy="64"
              r="60"
              stroke="rgba(59, 130, 246, 0.2)"
              strokeWidth="4"
              fill="none"
            />
            <circle
              cx="64"
              cy="64"
              r="60"
              stroke="url(#progressGradient)"
              strokeWidth="4"
              fill="none"
              strokeLinecap="round"
              strokeDasharray={`${2 * Math.PI * 60}`}
              strokeDashoffset={`${2 * Math.PI * 60 * (1 - progress / 100)}`}
              className="transition-all duration-500"
            />
            <defs>
              <linearGradient id="progressGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stopColor="#3b82f6" />
                <stop offset="50%" stopColor="#8b5cf6" />
                <stop offset="100%" stopColor="#06b6d4" />
              </linearGradient>
            </defs>
          </svg>
        </div>

        {/* Progress Info */}
        <div className="mb-6">
          <div className="text-2xl font-bold text-white mb-2">
            {Math.round(progress)}%
          </div>
          <div className="text-white/60 text-sm animate-pulse">
            {steps[currentStep]}
          </div>
        </div>

        {/* Progress Bar */}
        <div className="w-full h-2 bg-white/10 rounded-full overflow-hidden">
          <div 
            className="h-full bg-gradient-to-r from-blue-500 via-purple-500 to-cyan-500 rounded-full transition-all duration-300"
            style={{ width: `${progress}%` }}
          ></div>
        </div>

        {/* Status Indicators */}
        <div className="flex justify-center space-x-4 mt-6">
          {['AI', 'ML', 'API'].map((label, index) => (
            <div key={label} className="flex items-center space-x-2">
              <div className={`w-2 h-2 rounded-full ${
                progress > (index + 1) * 25 ? 'bg-green-400' : 'bg-white/20'
              } animate-pulse`}></div>
              <span className="text-xs text-white/60">{label}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}