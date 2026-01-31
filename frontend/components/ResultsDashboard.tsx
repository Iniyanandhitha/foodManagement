'use client'

import { motion } from 'framer-motion'
import { TrendingDown, TrendingUp, Award, Leaf, DollarSign, Droplets, AlertCircle, RotateCcw, Download } from 'lucide-react'
import { Button } from './ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card'
import { PredictionResult } from '@/types'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts'

interface ResultsDashboardProps {
  result: PredictionResult
  onReset: () => void
}

export default function ResultsDashboard({ result, onReset }: ResultsDashboardProps) {
  const crowdDiff = result.predictedCrowd - result.inputs.attendance
  const crowdPercent = ((crowdDiff / result.inputs.attendance) * 100).toFixed(1)

  const chartData = result.topItems.map((item, index) => ({
    name: item.name,
    servings: item.servings,
    popularity: item.popularity
  }))

  const wasteChartData = [
    { name: 'Without AI', value: result.wasteData.withoutAI, color: '#ef4444' },
    { name: 'With AI', value: result.wasteData.withAI, color: '#22c55e' }
  ]

  const COLORS = ['#3b82f6', '#a855f7', '#ec4899', '#f59e0b', '#10b981']

  return (
    <div className="min-h-screen p-4 md:p-8 overflow-auto">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="flex justify-between items-center"
        >
          <div>
            <h1 className="text-4xl md:text-5xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
              Prediction Results
            </h1>
            <p className="text-white/70 mt-2">
              {result.inputs.date} • {result.inputs.mealType} • {result.inputs.weather}
            </p>
          </div>
          <div className="flex gap-3">
            <Button variant="outline" className="border-white/20">
              <Download className="w-4 h-4 mr-2" />
              Export
            </Button>
            <Button onClick={onReset} className="bg-gradient-to-r from-blue-600 to-purple-600">
              <RotateCcw className="w-4 h-4 mr-2" />
              New Prediction
            </Button>
          </div>
        </motion.div>

        {/* Crowd Prediction Card */}
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.1 }}
        >
          <Card className="glass border-white/20 overflow-hidden">
            <div className="bg-gradient-to-r from-blue-600/20 to-purple-600/20 p-6">
              <CardTitle className="text-2xl flex items-center gap-3">
                <Users className="w-8 h-8" />
                Crowd Prediction
              </CardTitle>
            </div>
            <CardContent className="p-6">
              <div className="grid md:grid-cols-3 gap-6">
                <div className="text-center p-6 rounded-xl bg-white/5">
                  <div className="text-white/60 mb-2">Expected</div>
                  <div className="text-4xl font-bold">{result.inputs.attendance}</div>
                  <div className="text-sm text-white/60 mt-1">people</div>
                </div>
                
                <div className="text-center p-6 rounded-xl bg-gradient-to-br from-blue-600/30 to-purple-600/30 neon-glow">
                  <div className="text-white/80 mb-2">AI Predicted</div>
                  <motion.div
                    initial={{ scale: 0 }}
                    animate={{ scale: 1 }}
                    transition={{ type: "spring", delay: 0.3 }}
                    className="text-5xl font-bold text-blue-400"
                  >
                    {result.predictedCrowd}
                  </motion.div>
                  <div className="text-sm text-white/80 mt-1">people</div>
                </div>

                <div className="text-center p-6 rounded-xl bg-white/5">
                  <div className="text-white/60 mb-2">Adjustment</div>
                  <div className={`text-4xl font-bold flex items-center justify-center gap-2 ${
                    crowdDiff > 0 ? 'text-green-400' : 'text-orange-400'
                  }`}>
                    {crowdDiff > 0 ? <TrendingUp className="w-8 h-8" /> : <TrendingDown className="w-8 h-8" />}
                    {crowdPercent}%
                  </div>
                  <div className="text-sm text-white/60 mt-1">
                    {crowdDiff > 0 ? 'increase' : 'decrease'}
                  </div>
                </div>
              </div>

              {/* Confidence Score */}
              <div className="mt-6">
                <div className="flex justify-between mb-2">
                  <span className="text-white/80">Confidence Score</span>
                  <span className="font-bold text-blue-400">{result.confidence}%</span>
                </div>
                <div className="h-3 bg-white/10 rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${result.confidence}%` }}
                    transition={{ duration: 1, delay: 0.5 }}
                    className="h-full bg-gradient-to-r from-blue-500 to-purple-500 rounded-full"
                  />
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>

        {/* Top Items Grid */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
        >
          <Card className="glass border-white/20">
            <CardHeader>
              <CardTitle className="text-2xl flex items-center gap-3">
                <Award className="w-7 h-7 text-yellow-500" />
                Top 5 Predicted Menu Items
              </CardTitle>
              <CardDescription>Most popular items for today</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {result.topItems.map((item, index) => {
                  const medal = index === 0 ? '🥇' : index === 1 ? '🥈' : index === 2 ? '🥉' : `${index + 1}.`
                  return (
                    <motion.div
                      key={item.name}
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: 0.3 + index * 0.1 }}
                      className="flex items-center gap-4 p-4 rounded-xl bg-white/5 hover:bg-white/10 transition-all"
                    >
                      <div className="text-3xl w-12 text-center">{medal}</div>
                      <div className="flex-1">
                        <div className="font-bold text-lg">{item.name}</div>
                        <div className="text-sm text-white/60">{item.category}</div>
                      </div>
                      <div className="text-right">
                        <div className="text-2xl font-bold text-blue-400">{item.servings}</div>
                        <div className="text-xs text-white/60">servings</div>
                      </div>
                      <div className="text-right">
                        <div className="flex gap-1">
                          {[...Array(5)].map((_, i) => (
                            <span key={i} className={i < Math.floor(item.popularity / 20) ? 'text-yellow-500' : 'text-white/20'}>
                              ★
                            </span>
                          ))}
                        </div>
                        <div className="text-xs text-white/60">{item.popularity}%</div>
                      </div>
                    </motion.div>
                  )
                })}
              </div>

              {/* Chart */}
              <div className="mt-8 h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
                    <XAxis dataKey="name" stroke="rgba(255,255,255,0.6)" />
                    <YAxis stroke="rgba(255,255,255,0.6)" />
                    <Tooltip
                      contentStyle={{ backgroundColor: 'rgba(0,0,0,0.8)', border: '1px solid rgba(255,255,255,0.2)' }}
                    />
                    <Bar dataKey="servings" fill="#3b82f6" radius={[8, 8, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>
        </motion.div>

        {/* Waste Reduction & Environmental Impact */}
        <div className="grid md:grid-cols-2 gap-6">
          {/* Waste Reduction */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
          >
            <Card className="glass border-white/20 h-full">
              <CardHeader>
                <CardTitle className="text-xl flex items-center gap-3">
                  <TrendingDown className="w-6 h-6 text-green-500" />
                  Waste Reduction
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-6">
                  <div className="flex justify-center">
                    <div className="relative w-48 h-48">
                      <svg className="transform -rotate-90" width="192" height="192">
                        <circle
                          cx="96"
                          cy="96"
                          r="88"
                          stroke="rgba(255,255,255,0.1)"
                          strokeWidth="16"
                          fill="none"
                        />
                        <motion.circle
                          cx="96"
                          cy="96"
                          r="88"
                          stroke="url(#gradient)"
                          strokeWidth="16"
                          fill="none"
                          strokeLinecap="round"
                          initial={{ strokeDasharray: "0 552" }}
                          animate={{ strokeDasharray: `${(result.wasteData.reductionPercent / 100) * 552} 552` }}
                          transition={{ duration: 1.5, delay: 0.5 }}
                        />
                        <defs>
                          <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="100%">
                            <stop offset="0%" stopColor="#22c55e" />
                            <stop offset="100%" stopColor="#10b981" />
                          </linearGradient>
                        </defs>
                      </svg>
                      <div className="absolute inset-0 flex items-center justify-center flex-col">
                        <div className="text-4xl font-bold text-green-400">
                          {result.wasteData.reductionPercent.toFixed(1)}%
                        </div>
                        <div className="text-sm text-white/60">reduction</div>
                      </div>
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-4">
                    <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/30">
                      <div className="text-sm text-white/60">Without AI</div>
                      <div className="text-2xl font-bold text-red-400">{result.wasteData.withoutAI} kg</div>
                    </div>
                    <div className="p-4 rounded-xl bg-green-500/10 border border-green-500/30">
                      <div className="text-sm text-white/60">With AI</div>
                      <div className="text-2xl font-bold text-green-400">{result.wasteData.withAI} kg</div>
                    </div>
                  </div>

                  <div className="p-4 rounded-xl bg-gradient-to-r from-green-600/20 to-blue-600/20 border border-green-500/30">
                    <div className="text-sm text-white/60">Saved Today</div>
                    <div className="text-3xl font-bold text-green-400">{result.wasteData.savingsKg.toFixed(1)} kg</div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </motion.div>

          {/* Environmental Impact */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
          >
            <Card className="glass border-white/20 h-full">
              <CardHeader>
                <CardTitle className="text-xl flex items-center gap-3">
                  <Leaf className="w-6 h-6 text-green-500" />
                  Environmental Impact
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <motion.div
                    whileHover={{ scale: 1.02 }}
                    className="p-4 rounded-xl bg-gradient-to-r from-green-600/20 to-emerald-600/20 border border-green-500/30"
                  >
                    <div className="flex items-center gap-3 mb-2">
                      <Leaf className="w-5 h-5 text-green-400" />
                      <span className="text-sm text-white/80">CO₂ Emissions Saved</span>
                    </div>
                    <div className="text-3xl font-bold text-green-400">{result.wasteData.co2Saved.toFixed(1)} kg</div>
                    <div className="text-xs text-white/60 mt-1">
                      Equivalent to {(result.wasteData.co2Saved / 0.404).toFixed(0)} km driven
                    </div>
                  </motion.div>

                  <motion.div
                    whileHover={{ scale: 1.02 }}
                    className="p-4 rounded-xl bg-gradient-to-r from-blue-600/20 to-cyan-600/20 border border-blue-500/30"
                  >
                    <div className="flex items-center gap-3 mb-2">
                      <Droplets className="w-5 h-5 text-blue-400" />
                      <span className="text-sm text-white/80">Water Footprint Saved</span>
                    </div>
                    <div className="text-3xl font-bold text-blue-400">
                      {(result.wasteData.savingsKg * 1000).toFixed(0)} L
                    </div>
                    <div className="text-xs text-white/60 mt-1">
                      Enough for {(result.wasteData.savingsKg * 5).toFixed(0)} person-days
                    </div>
                  </motion.div>

                  <motion.div
                    whileHover={{ scale: 1.02 }}
                    className="p-4 rounded-xl bg-gradient-to-r from-yellow-600/20 to-orange-600/20 border border-yellow-500/30"
                  >
                    <div className="flex items-center gap-3 mb-2">
                      <DollarSign className="w-5 h-5 text-yellow-400" />
                      <span className="text-sm text-white/80">Cost Savings</span>
                    </div>
                    <div className="text-3xl font-bold text-yellow-400">
                      ₹{result.wasteData.costSaved.toLocaleString()}
                    </div>
                    <div className="text-xs text-white/60 mt-1">
                      Annual projection: ₹{(result.wasteData.costSaved * 365).toLocaleString()}
                    </div>
                  </motion.div>
                </div>
              </CardContent>
            </Card>
          </motion.div>
        </div>

        {/* Recommendations */}
        {result.recommendations.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.5 }}
          >
            <Card className="glass border-white/20">
              <CardHeader>
                <CardTitle className="text-xl flex items-center gap-3">
                  <AlertCircle className="w-6 h-6 text-blue-400" />
                  Smart Recommendations
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid md:grid-cols-2 gap-4">
                  {result.recommendations.map((rec, index) => (
                    <motion.div
                      key={index}
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: 0.6 + index * 0.1 }}
                      className="p-4 rounded-xl bg-white/5 border border-blue-500/30 hover:bg-white/10 transition-all"
                    >
                      <div className="flex items-start gap-3">
                        <span className="text-2xl">{rec.icon}</span>
                        <div>
                          <div className="font-bold text-blue-400 mb-1">{rec.title}</div>
                          <div className="text-sm text-white/70">{rec.advice}</div>
                        </div>
                      </div>
                    </motion.div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </motion.div>
        )}
      </div>
    </div>
  )
}

// Import Users icon
function Users({ className }: { className?: string }) {
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className}>
      <path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2" />
      <circle cx="9" cy="7" r="4" />
      <path d="M22 21v-2a4 4 0 0 0-3-3.87" />
      <path d="M16 3.13a4 4 0 0 1 0 7.75" />
    </svg>
  )
}
