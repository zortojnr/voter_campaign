import React from 'react'

export default function Segments() {
  return (
    <div>
      <h1 className="text-2xl font-semibold mb-4">Segments</h1>
      <p className="text-gray-600">Segment management and KMeans configuration will appear here.</p>
      <ul className="mt-4 list-disc list-inside text-gray-700">
        <li>Configure KMeans cluster count</li>
        <li>Review cluster centroids</li>
        <li>Assign campaign strategies per segment</li>
      </ul>
    </div>
  )
}