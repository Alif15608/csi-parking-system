import React, { useEffect, useState } from 'react'
import { parkingAPI } from '../services/api'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, BarChart, Bar } from 'recharts'

export default function UsageChart() {
  const [zones, setZones] = useState([])
  const [selectedZone, setSelectedZone] = useState(null)
  const [chartData, setChartData] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchZones()
  }, [])

  const fetchZones = async () => {
    try {
      const response = await parkingAPI.getZones()
      if (response.data.length > 0) {
        setZones(response.data)
        setSelectedZone(response.data[0].name)
      }
    } catch (err) {
      console.error('Failed to fetch zones:', err)
    }
  }

  useEffect(() => {
    if (selectedZone) {
      fetchHourlyData()
    }
  }, [selectedZone])

  const fetchHourlyData = async () => {
    setLoading(true)
    try {
      const response = await parkingAPI.getHourlyUsage(selectedZone)
      const data = Object.entries(response.data.hourly_usage).map(([hour, count]) => ({
        time: hour,
        usage: count,
      }))
      setChartData(data)
    } catch (err) {
      console.error('Failed to fetch hourly data:', err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="mt-8 bg-white rounded-lg shadow p-6">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-bold">Hourly Usage Chart</h2>
        {zones.length > 0 && (
          <select
            value={selectedZone || ''}
            onChange={(e) => setSelectedZone(e.target.value)}
            className="px-3 py-2 border border-gray-300 rounded-lg"
          >
            {zones.map((zone) => (
              <option key={zone.id} value={zone.name}>
                {zone.name}
              </option>
            ))}
          </select>
        )}
      </div>

      {loading ? (
        <p className="text-center py-8 text-gray-500">Loading chart data...</p>
      ) : chartData.length === 0 ? (
        <p className="text-center py-8 text-gray-500">No data available</p>
      ) : (
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="time" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="usage" fill="#3b82f6" name="Parking Events" />
          </BarChart>
        </ResponsiveContainer>
      )}
    </div>
  )
}
