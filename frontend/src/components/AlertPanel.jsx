// import React, { useEffect, useState } from 'react'
// import { parkingAPI } from '../services/api'
// import { AlertCircle, CheckCircle } from 'lucide-react'

// export default function AlertPanel() {
//   const [alerts, setAlerts] = useState([])
//   const [loading, setLoading] = useState(true)
//   const [severity, setSeverity] = useState(null)

//   useEffect(() => {
//     fetchAlerts()
//     const interval = setInterval(fetchAlerts, 10000)
//     return () => clearInterval(interval)
//   }, [severity])

//   const fetchAlerts = async () => {
//     try {
//       let response
//       if (severity) {
//         response = await parkingAPI.getAlertsByServe(severity)
//       } else {
//         response = await parkingAPI.getAlerts()
//       }
//       setAlerts(response.data)
//     } catch (err) {
//       console.error('Failed to fetch alerts:', err)
//     } finally {
//       setLoading(false)
//     }
//   }

//   const handleAcknowledge = async (alertId) => {
//     try {
//       await parkingAPI.acknowledgeAlert(alertId)
//       fetchAlerts()
//     } catch (err) {
//       console.error('Failed to acknowledge alert:', err)
//     }
//   }

//   const getSeverityColor = (severity) => {
//     switch (severity) {
//       case 'CRITICAL':
//         return 'bg-red-100 border-red-300 text-red-800'
//       case 'WARNING':
//         return 'bg-yellow-100 border-yellow-300 text-yellow-800'
//       case 'INFO':
//         return 'bg-blue-100 border-blue-300 text-blue-800'
//       default:
//         return 'bg-gray-100 border-gray-300 text-gray-800'
//     }
//   }

//   const getAlertTypeLabel = (type) => {
//     const labels = {
//       DEVICE_OFFLINE: 'Device Offline',
//       HIGH_POWER: 'High Power Usage',
//       INVALID_DATA: 'Invalid Data',
//       DATA_ANOMALY: 'Data Anomaly',
//     }
//     return labels[type] || type
//   }

//   return (
//     <div className="mt-8">
//       <div className="flex items-center justify-between mb-4">
//         <h2 className="text-xl font-bold">Active Alerts</h2>
//         <div className="flex gap-2">
//           {['CRITICAL', 'WARNING', 'INFO'].map((sev) => (
//             <button
//               key={sev}
//               onClick={() => setSeverity(severity === sev ? null : sev)}
//               className={`px-3 py-1 rounded text-sm ${
//                 severity === sev
//                   ? 'bg-blue-500 text-white'
//                   : 'bg-gray-200 text-gray-700'
//               }`}
//             >
//               {sev}
//             </button>
//           ))}
//         </div>
//       </div>

//       <div className="space-y-2">
//         {loading ? (
//           <p className="text-center py-4 text-gray-500">Loading alerts...</p>
//         ) : alerts.length === 0 ? (
//           <p className="text-center py-4 text-gray-500">No alerts</p>
//         ) : (
//           alerts.map((alert) => (
//             <div
//               key={alert.id}
//               className={`border rounded-lg p-4 ${getSeverityColor(alert.severity)}`}
//             >
//               <div className="flex items-start justify-between">
//                 <div className="flex items-start gap-3">
//                   <AlertCircle className="w-5 h-5 mt-0.5" />
//                   <div>
//                     <p className="font-semibold">{getAlertTypeLabel(alert.alert_type)}</p>
//                     <p className="text-sm mt-1">{alert.message}</p>
//                     <p className="text-xs mt-2 opacity-75">
//                       Device: {alert.device_code} | {new Date(alert.timestamp).toLocaleString()}
//                     </p>
//                   </div>
//                 </div>
//                 {!alert.is_acknowledged && (
//                   <button
//                     onClick={() => handleAcknowledge(alert.id)}
//                     className="text-xs font-semibold ml-4 px-2 py-1 hover:opacity-75"
//                   >
//                     Acknowledge
//                   </button>
//                 )}
//                 {alert.is_acknowledged && <CheckCircle className="w-5 h-5" />}
//               </div>
//             </div>
//           ))
//         )}
//       </div>
//     </div>
//   )
// }


import React, { useEffect, useState } from 'react'
import { parkingAPI } from '../services/api'
import { AlertCircle, CheckCircle } from 'lucide-react'

export default function AlertPanel() {
  const [alerts, setAlerts] = useState([])
  const [loading, setLoading] = useState(true)
  const [severity, setSeverity] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchAlerts()
    const interval = setInterval(fetchAlerts, 10000)
    return () => clearInterval(interval)
  }, [severity])

  const fetchAlerts = async () => {
    try {
      setError(null)
      let response
      if (severity) {
        response = await parkingAPI.getAlertsByServe(severity)
      } else {
        response = await parkingAPI.getAlerts()
      }
      
      // FIX: Ensure response.data is always an array
      console.log('Alerts API response:', response.data) // Debug log
      
      // Handle different response structures
      if (Array.isArray(response.data)) {
        setAlerts(response.data)
      } else if (response.data?.results && Array.isArray(response.data.results)) {
        // If using DRF pagination
        setAlerts(response.data.results)
      } else if (response.data && typeof response.data === 'object') {
        // If it's an object but not an array, check if it has alerts property
        if (response.data.alerts && Array.isArray(response.data.alerts)) {
          setAlerts(response.data.alerts)
        } else {
          // Default to empty array for any other object
          console.warn('Unexpected alerts data structure:', response.data)
          setAlerts([])
        }
      } else {
        // Default to empty array
        setAlerts([])
      }
    } catch (err) {
      console.error('Failed to fetch alerts:', err)
      setError('Failed to load alerts. Please try again.')
      setAlerts([]) // Ensure alerts is an array even on error
    } finally {
      setLoading(false)
    }
  }

  const handleAcknowledge = async (alertId) => {
    try {
      await parkingAPI.acknowledgeAlert(alertId)
      fetchAlerts()
    } catch (err) {
      console.error('Failed to acknowledge alert:', err)
      setError('Failed to acknowledge alert. Please try again.')
    }
  }

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'CRITICAL':
        return 'bg-red-100 border-red-300 text-red-800'
      case 'WARNING':
        return 'bg-yellow-100 border-yellow-300 text-yellow-800'
      case 'INFO':
        return 'bg-blue-100 border-blue-300 text-blue-800'
      default:
        return 'bg-gray-100 border-gray-300 text-gray-800'
    }
  }

  const getSeverityIcon = (severity) => {
    switch (severity) {
      case 'CRITICAL':
        return '🔴'
      case 'WARNING':
        return '🟡'
      case 'INFO':
        return '🔵'
      default:
        return '⚪'
    }
  }

  const getAlertTypeLabel = (type) => {
    const labels = {
      DEVICE_OFFLINE: 'Device Offline',
      HIGH_POWER: 'High Power Usage',
      INVALID_DATA: 'Invalid Data',
      DATA_ANOMALY: 'Data Anomaly',
    }
    return labels[type] || type || 'Unknown Alert'
  }

  // Ensure alerts is an array before rendering
  const alertsArray = Array.isArray(alerts) ? alerts : []

  if (loading && alertsArray.length === 0) {
    return (
      <div className="mt-8">
        <h2 className="text-xl font-bold mb-4">Active Alerts</h2>
        <div className="flex justify-center items-center py-8">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500"></div>
        </div>
      </div>
    )
  }

  return (
    <div className="mt-8">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-bold">Active Alerts</h2>
        <div className="flex gap-2">
          {['CRITICAL', 'WARNING', 'INFO'].map((sev) => (
            <button
              key={sev}
              onClick={() => setSeverity(severity === sev ? null : sev)}
              className={`px-3 py-1 rounded text-sm font-medium transition-colors ${
                severity === sev
                  ? 'bg-blue-500 text-white hover:bg-blue-600'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              {getSeverityIcon(sev)} {sev}
            </button>
          ))}
        </div>
      </div>

      {error && (
        <div className="mb-4 p-3 bg-red-100 border border-red-400 text-red-700 rounded">
          {error}
        </div>
      )}

      <div className="space-y-2">
        {alertsArray.length === 0 ? (
          <div className="text-center py-8 bg-gray-50 rounded-lg border-2 border-dashed border-gray-300">
            <CheckCircle className="w-12 h-12 mx-auto text-gray-400 mb-3" />
            <p className="text-gray-500 font-medium">No Active Alerts</p>
            <p className="text-sm text-gray-400 mt-1">
              {severity ? `No ${severity} alerts found` : 'All systems are operating normally'}
            </p>
          </div>
        ) : (
          alertsArray.map((alert) => (
            <div
              key={alert.id || Math.random().toString()}
              className={`border rounded-lg p-4 ${getSeverityColor(alert.severity)}`}
            >
              <div className="flex items-start justify-between">
                <div className="flex items-start gap-3 flex-1">
                  <AlertCircle className="w-5 h-5 mt-0.5 flex-shrink-0" />
                  <div className="flex-1">
                    <div className="flex items-center gap-2">
                      <span className="font-semibold">{getAlertTypeLabel(alert.alert_type)}</span>
                      <span className="text-xs px-2 py-0.5 rounded-full bg-white bg-opacity-50">
                        {alert.severity}
                      </span>
                    </div>
                    <p className="text-sm mt-1">{alert.message || 'No message provided'}</p>
                    <div className="flex items-center gap-4 mt-2 text-xs opacity-75">
                      <span>Device: {alert.device_code || alert.device || 'Unknown'}</span>
                      <span>•</span>
                      <span>{alert.timestamp ? new Date(alert.timestamp).toLocaleString() : 'No timestamp'}</span>
                    </div>
                  </div>
                </div>
                <div className="flex items-center ml-4">
                  {!alert.is_acknowledged ? (
                    <button
                      onClick={() => handleAcknowledge(alert.id)}
                      className="text-xs font-semibold px-3 py-1.5 bg-white bg-opacity-50 rounded hover:bg-opacity-75 transition-colors"
                    >
                      Acknowledge
                    </button>
                  ) : (
                    <div className="flex items-center text-xs">
                      <CheckCircle className="w-4 h-4 mr-1" />
                      <span>Acknowledged</span>
                    </div>
                  )}
                </div>
              </div>
            </div>
          ))
        )}
      </div>

      {alertsArray.length > 0 && (
        <div className="mt-4 text-xs text-gray-500 text-right">
          Showing {alertsArray.length} alert{alertsArray.length !== 1 ? 's' : ''}
          {severity && ` (filtered by ${severity})`}
        </div>
      )}
    </div>
  )
}