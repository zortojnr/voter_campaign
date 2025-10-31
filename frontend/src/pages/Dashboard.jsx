import React, { useEffect, useState } from 'react'
import { getSummary } from '../services/api'

export default function Dashboard() {
  const [summary, setSummary] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    getSummary().then(setSummary).catch(setError)
  }, [])

  return (
    <div>
      <h1 className="text-2xl font-semibold mb-4">Dashboard</h1>
      {error && <div className="text-red-600">{String(error)}</div>}
      {!summary ? (
        <div>Loading...</div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="p-4 bg-white rounded shadow">
            <div className="text-gray-500">Total Signals</div>
            <div className="text-3xl font-bold">{summary.total_signals}</div>
          </div>
          <div className="p-4 bg-white rounded shadow">
            <div className="text-gray-500">Avg Sentiment</div>
            <div className="text-3xl font-bold">{summary.avg_sentiment.toFixed(2)}</div>
          </div>
          <div className="p-4 bg-white rounded shadow">
            <div className="text-gray-500">Avg Persuasion</div>
            <div className="text-3xl font-bold">{summary.avg_persuasion.toFixed(0)}</div>
          </div>
        </div>
      )}

      {summary?.segments && (
        <div className="mt-6">
          <h2 className="text-xl font-semibold mb-2">Segments</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {Object.entries(summary.segments).map(([label, count]) => (
              <div key={label} className="p-4 bg-white rounded shadow flex justify-between">
                <span className="capitalize">{label}</span>
                <span className="font-semibold">{count}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}