import React, { useEffect, useState } from 'react'
import { parkingAPI } from '../services/api'
import { AlertCircle, Zap, Car, Activity } from 'lucide-react'

export default function DashboardSummary() {
  const [summary, setSummary] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchSummary()
    const interval = setInterval(fetchSummary, 10000) // Poll every 10 seconds
    return () => clearInterval(interval)
  }, [])

  const fetchSummary = async () => {
    try {
      setError(null)
      const response = await parkingAPI.getDashboardSummary()
      setSummary(response.data)
    } catch (err) {
      setError('Failed to load dashboard summary')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  if (loading && !summary) {
    return <div className="text-center py-8">Loading dashboard...</div>
  }

  if (error && !summary) {
    return <div className="text-red-500 py-8">{error}</div>
  }

  const summary_data = summary || {
    total_parking_events: 0,
    current_occupancy: 0,
    total_slots: 0,
    active_devices: 0,
    total_devices: 0,
    alerts_today: 0,
    critical_alerts: 0,
  }

  const occupancyPercent = summary_data.total_slots > 0
    ? ((summary_data.current_occupancy / summary_data.total_slots) * 100).toFixed(1)
    : 0

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      {/* Occupancy Card */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-gray-600 text-sm">Current Occupancy</p>
            <p className="text-2xl font-bold mt-2">{summary_data.current_occupancy}/{summary_data.total_slots}</p>
            <p className="text-green-600 text-xs mt-1">{occupancyPercent}%</p>
          </div>
          <Car className="w-10 h-10 text-blue-500" />
        </div>
      </div>

      {/* Parking Events Card */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-gray-600 text-sm">Parking Events</p>
            <p className="text-2xl font-bold mt-2">{summary_data.total_parking_events}</p>
            <p className="text-gray-500 text-xs mt-1">Today</p>
          </div>
          <Activity className="w-10 h-10 text-green-500" />
        </div>
      </div>

      {/* Active Devices Card */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-gray-600 text-sm">Active Devices</p>
            <p className="text-2xl font-bold mt-2">{summary_data.active_devices}/{summary_data.total_devices}</p>
            <p className="text-yellow-600 text-xs mt-1">Online</p>
          </div>
          <Zap className="w-10 h-10 text-yellow-500" />
        </div>
      </div>

      {/* Alerts Card */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-gray-600 text-sm">Active Alerts</p>
            <p className="text-2xl font-bold mt-2">{summary_data.critical_alerts}</p>
            <p className="text-red-600 text-xs mt-1">Critical</p>
          </div>
          <AlertCircle className="w-10 h-10 text-red-500" />
        </div>
      </div>
    </div>
  )
}
