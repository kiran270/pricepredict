'use client'

interface LoadingAnimationProps {
  message?: string
}

export default function LoadingAnimation({ message = "Processing..." }: LoadingAnimationProps) {
  return (
    <div className="flex flex-col items-center justify-center p-8">
      {/* Neural Network Animation */}
      <div className="relative w-24 h-24 mb-6">
        {/* Central Core */}
        <div className="absolute inset-0 bg-gradient-to-r from-blue-500 to-purple-500 rounded-full animate-pulse"></div>
        
        {/* Static Particles */}
        {Array.from({ length: 8 }).map((_, i) => (
          <div
            key={i}
            className="absolute w-3 h-3 bg-gradient-to-r from-cyan-400 to-blue-500 rounded-full animate-pulse"
            style={{
              top: `${50 + 30 * Math.sin((i * Math.PI * 2) / 8)}%`,
              left: `${50 + 30 * Math.cos((i * Math.PI * 2) / 8)}%`,
              transform: 'translate(-50%, -50%)',
              animationDelay: `${i * 0.2}s`,
            }}
          />
        ))}
        
        {/* Pulse Rings */}
        <div className="absolute inset-0 border-2 border-blue-400/30 rounded-full animate-ping"></div>
        <div className="absolute inset-2 border border-purple-400/20 rounded-full animate-ping" style={{ animationDelay: '0.5s' }}></div>
      </div>
      
      {/* Loading Text */}
      <div className="text-center">
        <h3 className="text-xl font-bold text-white mb-2 animate-pulse">
          {message}
        </h3>
        <div className="flex items-center space-x-1">
          {Array.from({ length: 3 }).map((_, i) => (
            <div
              key={i}
              className="w-2 h-2 bg-blue-400 rounded-full animate-bounce"
              style={{ animationDelay: `${i * 0.2}s` }}
            />
          ))}
        </div>
      </div>
      
      {/* Progress Bar */}
      <div className="w-64 h-1 bg-white/10 rounded-full mt-6 overflow-hidden">
        <div className="h-full bg-gradient-to-r from-blue-500 via-purple-500 to-cyan-500 rounded-full animate-pulse"></div>
      </div>
      

    </div>
  )
}