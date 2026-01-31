export interface PredictionData {
  date: string
  dayName: string
  isWeekend: boolean
  isHoliday: boolean
  weather: 'Sunny' | 'Cloudy' | 'Rainy' | 'Stormy'
  temperature: number
  mealType: 'Breakfast' | 'Lunch' | 'Dinner' | 'Snacks'
  attendance: number
  reservations: number
  eventType: 'None' | 'Festival' | 'Sports' | 'Cultural' | 'Exam' | 'Other'
}

export interface MenuItem {
  name: string
  category: string
  servings: number
  popularity: number
  confidence?: number
  cost?: number
  prepTime?: number
  ingredients?: string[]
}

export interface WasteData {
  withoutAI: number
  withAI: number
  reductionPercent: number
  savingsKg: number
  co2Saved: number
  waterSaved?: number
  costSaved: number
}

export interface Recommendation {
  icon: string
  title: string
  advice: string
  priority?: string
}

export interface PredictionResult {
  inputs: PredictionData
  predictedCrowd: number
  crowdAdjustment: number
  confidence: number
  topItems: MenuItem[]
  wasteData: WasteData
  recommendations: Recommendation[]
  cookingGuide?: any
  environmentalImpact?: any
}
