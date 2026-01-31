'use client'

import { useState } from 'react'
import HeroSection from '@/components/HeroSection'
import PredictionForm from '@/components/PredictionForm'
import ResultsDashboard from '@/components/ResultsDashboard'
import { PredictionData, PredictionResult } from '@/types'

export default function Home() {
  const [showForm, setShowForm] = useState(false)
  const [prediction, setPrediction] = useState<PredictionResult | null>(null)

  const handleStartPrediction = () => {
    setShowForm(true)
  }

  const handlePredictionComplete = (result: PredictionResult) => {
    setPrediction(result)
  }

  const handleReset = () => {
    setShowForm(false)
    setPrediction(null)
  }

  return (
    <main className="min-h-screen gradient-bg overflow-hidden">
      {!showForm && !prediction && (
        <HeroSection onGetStarted={handleStartPrediction} />
      )}
      
      {showForm && !prediction && (
        <PredictionForm onComplete={handlePredictionComplete} />
      )}
      
      {prediction && (
        <ResultsDashboard result={prediction} onReset={handleReset} />
      )}
    </main>
  )
}
