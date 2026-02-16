import React from 'react'
import DashboardSummary from './components/DashboardSummary'
import AlertPanel from './components/AlertPanel'
import DeviceMonitoring from './components/DeviceMonitoring'
import UsageChart from './components/UsageChart'
import './App.css'

function App() {
  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-blue-600 text-white shadow">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <h1 className="text-3xl font-bold">Smart Parking Monitoring System</h1>
          <p className="text-blue-100 mt-1">Real-time parking facility management & alerts</p>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-8">
        {/* Dashboard Summary */}
        <section>
          <h2 className="text-2xl font-bold mb-6">Dashboard Overview</h2>
          <DashboardSummary />
        </section>

        {/* Usage Chart */}
        <UsageChart />

        {/* Device Monitoring */}
        <DeviceMonitoring />

        {/* Alerts */}
        <AlertPanel />
      </main>

      {/* Footer */}
      <footer className="bg-gray-800 text-white mt-12">
        <div className="max-w-7xl mx-auto px-6 py-4 text-center">
          <p>&copy; 2026 Smart Parking Monitoring System. All rights reserved.</p>
        </div>
      </footer>
    </div>
  )
}

export default App
