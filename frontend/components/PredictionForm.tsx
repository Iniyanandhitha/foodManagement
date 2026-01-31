'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { Calendar, Cloud, CloudRain, CloudSnow, Sun, Utensils, Users, PartyPopper, ArrowRight, Loader2 } from 'lucide-react'
import { Button } from './ui/button'
import { Input } from './ui/input'
import { Label } from './ui/label'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card'
import { PredictionData, PredictionResult } from '@/types'
import toast from 'react-hot-toast'

interface PredictionFormProps {
  onComplete: (result: PredictionResult) => void
}

export default function PredictionForm({ onComplete }: PredictionFormProps) {
  const [step, setStep] = useState(1)
  const [loading, setLoading] = useState(false)
  const [formData, setFormData] = useState<Partial<PredictionData>>({
    date: new Date().toISOString().split('T')[0],
    weather: 'Sunny',
    temperature: 25,
    mealType: 'Lunch',
    attendance: 400,
    reservations: 200,
    eventType: 'None',
    isHoliday: false,
    isWeekend: false
  })

  const handleSubmit = async () => {
    setLoading(true)
    
    try {
      // Call the real ML API
      const response = await fetch('http://localhost:5000/api/predict', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData)
      })

      if (!response.ok) {
        throw new Error('API request failed')
      }

      const apiResult = await response.json()
      
      // DEBUG: Log the full API response
      console.log('🔗 API Response from backend:', apiResult)
      console.log('🤖 ML Model used:', apiResult.data?.ml_model_used)
      console.log('👥 Predicted attendance:', apiResult.data?.crowd_prediction?.predicted_attendance)

      if (!apiResult.success) {
        throw new Error(apiResult.error || 'Prediction failed')
      }

      // Transform API response to match frontend format
      const result: PredictionResult = {
        inputs: formData as PredictionData,
        predictedCrowd: apiResult.data.crowd_prediction.predicted_attendance,
        crowdAdjustment: apiResult.data.crowd_prediction.adjustment,
        confidence: apiResult.data.crowd_prediction.confidence,
        topItems: apiResult.data.top_items.map((item: any) => ({
          name: item.name,
          category: item.category,
          servings: item.optimized_servings,
          popularity: Math.round(item.popularity * 100),
          confidence: item.confidence,
          cost: item.total_cost,
          prepTime: item.prep_time_minutes,
          ingredients: item.ingredients
        })),
        wasteData: {
          withoutAI: apiResult.data.waste_analysis.without_ai.amount_kg,
          withAI: apiResult.data.waste_analysis.with_ai.amount_kg,
          reductionPercent: apiResult.data.waste_analysis.reduction.percentage,
          savingsKg: apiResult.data.waste_analysis.reduction.amount_kg,
          co2Saved: apiResult.data.environmental_impact.co2_saved_kg,
          waterSaved: apiResult.data.environmental_impact.water_saved_liters,
          costSaved: apiResult.data.environmental_impact.cost_saved
        },
        recommendations: apiResult.data.recommendations.map((rec: any) => ({
          icon: rec.icon,
          title: rec.message,
          advice: rec.action,
          priority: rec.priority
        })),
        cookingGuide: apiResult.data.cooking_guide,
        environmentalImpact: apiResult.data.environmental_impact
      }
      
      toast.success('✅ Real ML prediction generated!')
      onComplete(result)
    } catch (error) {
      console.error('Prediction error:', error)
      toast.error('Failed to connect to ML API. Make sure the server is running on port 5000.')
    } finally {
      setLoading(false)
    }
  }

  const weatherOptions = [
    { value: 'Sunny', icon: Sun, label: 'Sunny ☀️', color: 'from-yellow-500 to-orange-500' },
    { value: 'Cloudy', icon: Cloud, label: 'Cloudy ☁️', color: 'from-gray-400 to-gray-600' },
    { value: 'Rainy', icon: CloudRain, label: 'Rainy 🌧️', color: 'from-blue-400 to-blue-600' },
    { value: 'Stormy', icon: CloudSnow, label: 'Stormy ⛈️', color: 'from-purple-500 to-indigo-600' }
  ]

  const mealOptions = [
    { value: 'Breakfast', emoji: '🌅', label: 'Breakfast', time: '7AM - 10AM' },
    { value: 'Lunch', emoji: '🍛', label: 'Lunch', time: '12PM - 3PM' },
    { value: 'Dinner', emoji: '🌙', label: 'Dinner', time: '6PM - 9PM' },
    { value: 'Snacks', emoji: '🍪', label: 'Snacks', time: '4PM - 6PM' }
  ]

  const eventOptions = [
    { value: 'None', emoji: '✖️', label: 'No Event' },
    { value: 'Festival', emoji: '🎉', label: 'Festival' },
    { value: 'Sports', emoji: '🏆', label: 'Sports Day' },
    { value: 'Cultural', emoji: '🎭', label: 'Cultural Event' },
    { value: 'Exam', emoji: '📚', label: 'Exam Period' },
    { value: 'Other', emoji: '🎊', label: 'Other Event' }
  ]

  return (
    <div className="min-h-screen flex items-center justify-center p-4 relative overflow-hidden">
      {/* Animated background grid */}
      <div className="absolute inset-0 grid-pattern opacity-20"></div>
      
      <motion.div
        initial={{ opacity: 0, y: 50 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="w-full max-w-4xl relative z-10"
      >
        <Card className="glass border-white/20">
          <CardHeader>
            <motion.div
              initial={{ scale: 0.9 }}
              animate={{ scale: 1 }}
              transition={{ duration: 0.3 }}
            >
              <CardTitle className="text-4xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
                Predict Today's Demand
              </CardTitle>
              <CardDescription className="text-lg text-white/70 mt-2">
                Enter today's conditions to get AI-powered crowd and menu predictions
              </CardDescription>
            </motion.div>

            {/* Progress indicator */}
            <div className="flex gap-2 mt-6">
              {[1, 2, 3, 4].map((s) => (
                <div
                  key={s}
                  className={`h-2 flex-1 rounded-full transition-all duration-300 ${
                    s <= step ? 'bg-gradient-to-r from-blue-500 to-purple-500' : 'bg-white/10'
                  }`}
                />
              ))}
            </div>
          </CardHeader>

          <CardContent className="space-y-8">
            {/* Step 1: Date & Holiday */}
            {step === 1 && (
              <motion.div
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -20 }}
                className="space-y-6"
              >
                <div className="space-y-3">
                  <Label htmlFor="date" className="text-lg flex items-center gap-2">
                    <Calendar className="w-5 h-5" />
                    Select Date
                  </Label>
                  <Input
                    id="date"
                    type="date"
                    value={formData.date}
                    onChange={(e) => {
                      const date = new Date(e.target.value)
                      setFormData({
                        ...formData,
                        date: e.target.value,
                        dayName: date.toLocaleDateString('en-US', { weekday: 'long' }),
                        isWeekend: date.getDay() === 0 || date.getDay() === 6
                      })
                    }}
                    className="text-lg h-12 glass border-white/20"
                  />
                </div>

                <div className="space-y-3">
                  <Label className="text-lg">Is it a holiday?</Label>
                  <div className="grid grid-cols-2 gap-4">
                    <motion.button
                      whileHover={{ scale: 1.02 }}
                      whileTap={{ scale: 0.98 }}
                      onClick={() => setFormData({ ...formData, isHoliday: false })}
                      className={`p-4 rounded-xl border-2 transition-all ${
                        !formData.isHoliday
                          ? 'border-blue-500 bg-blue-500/20 neon-glow'
                          : 'border-white/20 bg-white/5'
                      }`}
                    >
                      <div className="text-2xl mb-2">🏢</div>
                      <div className="font-semibold">Regular Day</div>
                    </motion.button>
                    <motion.button
                      whileHover={{ scale: 1.02 }}
                      whileTap={{ scale: 0.98 }}
                      onClick={() => setFormData({ ...formData, isHoliday: true })}
                      className={`p-4 rounded-xl border-2 transition-all ${
                        formData.isHoliday
                          ? 'border-purple-500 bg-purple-500/20 neon-glow'
                          : 'border-white/20 bg-white/5'
                      }`}
                    >
                      <div className="text-2xl mb-2">🎊</div>
                      <div className="font-semibold">Holiday</div>
                    </motion.button>
                  </div>
                </div>
              </motion.div>
            )}

            {/* Step 2: Weather & Temperature */}
            {step === 2 && (
              <motion.div
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -20 }}
                className="space-y-6"
              >
                <div className="space-y-3">
                  <Label className="text-lg">Weather Conditions</Label>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                    {weatherOptions.map((option) => {
                      const Icon = option.icon
                      return (
                        <motion.button
                          key={option.value}
                          whileHover={{ scale: 1.05, y: -5 }}
                          whileTap={{ scale: 0.95 }}
                          onClick={() => setFormData({ ...formData, weather: option.value as any })}
                          className={`p-4 rounded-xl border-2 transition-all ${
                            formData.weather === option.value
                              ? `border-blue-500 bg-gradient-to-br ${option.color} neon-glow`
                              : 'border-white/20 bg-white/5'
                          }`}
                        >
                          <Icon className="w-8 h-8 mx-auto mb-2" />
                          <div className="text-sm font-semibold">{option.label}</div>
                        </motion.button>
                      )
                    })}
                  </div>
                </div>

                <div className="space-y-3">
                  <Label htmlFor="temperature" className="text-lg">
                    Temperature: {formData.temperature}°C
                  </Label>
                  <input
                    id="temperature"
                    type="range"
                    min="15"
                    max="45"
                    value={formData.temperature}
                    onChange={(e) => setFormData({ ...formData, temperature: parseInt(e.target.value) })}
                    className="w-full h-3 bg-gradient-to-r from-blue-500 via-green-500 to-red-500 rounded-lg appearance-none cursor-pointer"
                  />
                  <div className="flex justify-between text-sm text-white/60">
                    <span>15°C (Cool)</span>
                    <span>30°C (Warm)</span>
                    <span>45°C (Hot)</span>
                  </div>
                </div>
              </motion.div>
            )}

            {/* Step 3: Meal Type & Attendance */}
            {step === 3 && (
              <motion.div
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -20 }}
                className="space-y-6"
              >
                <div className="space-y-3">
                  <Label className="text-lg flex items-center gap-2">
                    <Utensils className="w-5 h-5" />
                    Meal Type
                  </Label>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                    {mealOptions.map((option) => (
                      <motion.button
                        key={option.value}
                        whileHover={{ scale: 1.05 }}
                        whileTap={{ scale: 0.95 }}
                        onClick={() => setFormData({ ...formData, mealType: option.value as any })}
                        className={`p-4 rounded-xl border-2 transition-all ${
                          formData.mealType === option.value
                            ? 'border-blue-500 bg-blue-500/20 neon-glow'
                            : 'border-white/20 bg-white/5'
                        }`}
                      >
                        <div className="text-3xl mb-2">{option.emoji}</div>
                        <div className="font-semibold text-sm">{option.label}</div>
                        <div className="text-xs text-white/60">{option.time}</div>
                      </motion.button>
                    ))}
                  </div>
                </div>

                <div className="grid md:grid-cols-2 gap-6">
                  <div className="space-y-3">
                    <Label htmlFor="attendance" className="text-lg flex items-center gap-2">
                      <Users className="w-5 h-5" />
                      Expected Attendance
                    </Label>
                    <Input
                      id="attendance"
                      type="number"
                      min="100"
                      max="800"
                      value={formData.attendance}
                      onChange={(e) => setFormData({ ...formData, attendance: parseInt(e.target.value) })}
                      className="text-lg h-12 glass border-white/20"
                    />
                  </div>

                  <div className="space-y-3">
                    <Label htmlFor="reservations" className="text-lg">
                      Reservations
                    </Label>
                    <Input
                      id="reservations"
                      type="number"
                      min="0"
                      max={formData.attendance}
                      value={formData.reservations}
                      onChange={(e) => setFormData({ ...formData, reservations: parseInt(e.target.value) })}
                      className="text-lg h-12 glass border-white/20"
                    />
                  </div>
                </div>
              </motion.div>
            )}

            {/* Step 4: Event Type */}
            {step === 4 && (
              <motion.div
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -20 }}
                className="space-y-6"
              >
                <div className="space-y-3">
                  <Label className="text-lg flex items-center gap-2">
                    <PartyPopper className="w-5 h-5" />
                    Special Event
                  </Label>
                  <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                    {eventOptions.map((option) => (
                      <motion.button
                        key={option.value}
                        whileHover={{ scale: 1.05 }}
                        whileTap={{ scale: 0.95 }}
                        onClick={() => setFormData({ ...formData, eventType: option.value as any })}
                        className={`p-4 rounded-xl border-2 transition-all ${
                          formData.eventType === option.value
                            ? 'border-purple-500 bg-purple-500/20 neon-glow'
                            : 'border-white/20 bg-white/5'
                        }`}
                      >
                        <div className="text-3xl mb-2">{option.emoji}</div>
                        <div className="font-semibold text-sm">{option.label}</div>
                      </motion.button>
                    ))}
                  </div>
                </div>

                {/* Summary Card */}
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.2 }}
                  className="glass p-6 rounded-xl border border-white/20"
                >
                  <h3 className="text-xl font-bold mb-4 text-blue-400">Summary</h3>
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div>
                      <span className="text-white/60">Date:</span>
                      <div className="font-semibold">{formData.date}</div>
                    </div>
                    <div>
                      <span className="text-white/60">Weather:</span>
                      <div className="font-semibold">{formData.weather} {formData.temperature}°C</div>
                    </div>
                    <div>
                      <span className="text-white/60">Meal:</span>
                      <div className="font-semibold">{formData.mealType}</div>
                    </div>
                    <div>
                      <span className="text-white/60">Attendance:</span>
                      <div className="font-semibold">{formData.attendance} people</div>
                    </div>
                    <div>
                      <span className="text-white/60">Event:</span>
                      <div className="font-semibold">{formData.eventType}</div>
                    </div>
                    <div>
                      <span className="text-white/60">Holiday:</span>
                      <div className="font-semibold">{formData.isHoliday ? 'Yes' : 'No'}</div>
                    </div>
                  </div>
                </motion.div>
              </motion.div>
            )}

            {/* Navigation Buttons */}
            <div className="flex justify-between pt-6 border-t border-white/10">
              {step > 1 && (
                <Button
                  variant="outline"
                  onClick={() => setStep(step - 1)}
                  className="border-white/20"
                  disabled={loading}
                >
                  Previous
                </Button>
              )}
              
              <div className="ml-auto">
                {step < 4 ? (
                  <Button
                    onClick={() => setStep(step + 1)}
                    className="bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700"
                  >
                    Next
                    <ArrowRight className="w-4 h-4 ml-2" />
                  </Button>
                ) : (
                  <Button
                    onClick={handleSubmit}
                    disabled={loading}
                    className="bg-gradient-to-r from-green-600 to-blue-600 hover:from-green-700 hover:to-blue-700 neon-glow"
                  >
                    {loading ? (
                      <>
                        <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                        Predicting...
                      </>
                    ) : (
                      <>
                        Generate Prediction
                        <ArrowRight className="w-4 h-4 ml-2" />
                      </>
                    )}
                  </Button>
                )}
              </div>
            </div>
          </CardContent>
        </Card>
      </motion.div>
    </div>
  )
}
