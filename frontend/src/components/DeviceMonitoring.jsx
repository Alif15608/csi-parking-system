import React, { useEffect, useState } from 'react'
import { parkingAPI } from '../services/api'
import { Activity, AlertCircle, CheckCircle } from 'lucide-react'

export default function DeviceMonitoring() {
  const [devices, setDevices] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchDeviceStatus()
    const interval = setInterval(fetchDeviceStatus, 10000)
    return () => clearInterval(interval)
  }, [])

  const fetchDeviceStatus = async () => {
    try {
      const response = await parkingAPI.getDeviceStatus()
      setDevices(response.data)
    } catch (err) {
      console.error('Failed to fetch device status:', err)
    } finally {
      setLoading(false)
    }
  }

  const getStatusColor = (status) => {
    switch (status) {
      case 'OK':
        return 'bg-green-100 text-green-800 border-green-300'
      case 'WARNING':
        return 'bg-yellow-100 text-yellow-800 border-yellow-300'
      case 'OFFLINE':
        return 'bg-red-100 text-red-800 border-red-300'
      default:
        return 'bg-gray-100 text-gray-800 border-gray-300'
    }
  }

  const getStatusIcon = (status) => {
    switch (status) {
      case 'OK':
        return <CheckCircle className="w-4 h-4" />
      case 'WARNING':
        return <AlertCircle className="w-4 h-4" />
      case 'OFFLINE':
        return <AlertCircle className="w-4 h-4" />
      default:
        return <Activity className="w-4 h-4" />
    }
  }

  const getHealthColor = (score) => {
    if (score >= 80) return 'text-green-600'
    if (score >= 50) return 'text-yellow-600'
    return 'text-red-600'
  }

  return (
    <div className="mt-8">
      <h2 className="text-xl font-bold mb-4">Device Status</h2>

      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="bg-gray-100 border-b">
              <th className="text-left px-4 py-2">Device Code</th>
              <th className="text-left px-4 py-2">Zone</th>
              <th className="text-left px-4 py-2">Slot</th>
              <th className="text-left px-4 py-2">Status</th>
              <th className="text-left px-4 py-2">Health Score</th>
              <th className="text-left px-4 py-2">Last Seen</th>
              <th className="text-left px-4 py-2">Alerts</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr>
                <td colSpan="7" className="text-center py-4 text-gray-500">
                  Loading devices...
                </td>
              </tr>
            ) : devices.length === 0 ? (
              <tr>
                <td colSpan="7" className="text-center py-4 text-gray-500">
                  No devices found
                </td>
              </tr>
            ) : (
              devices.map((device) => (
                <tr key={device.device_code} className="border-b hover:bg-gray-50">
                  <td className="px-4 py-3 font-mono text-xs">{device.device_code}</td>
                  <td className="px-4 py-3">{device.zone}</td>
                  <td className="px-4 py-3">{device.slot}</td>
                  <td className="px-4 py-3">
                    <span className={`inline-flex items-center gap-1 px-2 py-1 rounded border ${getStatusColor(device.status)}`}>
                      {getStatusIcon(device.status)}
                      {device.status}
                    </span>
                  </td>
                  <td className={`px-4 py-3 font-bold ${getHealthColor(device.health_score)}`}>
                    {device.health_score}
                  </td>
                  <td className="px-4 py-3 text-xs">
                    {new Date(device.last_seen).toLocaleString()}
                  </td>
                  <td className="px-4 py-3">
                    {device.active_alerts > 0 ? (
                      <span className="bg-red-100 text-red-800 px-2 py-1 rounded text-xs">
                        {device.active_alerts}
                      </span>
                    ) : (
                      <span className="text-gray-400">-</span>
                    )}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
