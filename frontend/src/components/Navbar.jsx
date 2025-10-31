import React from 'react'
import { Link, useLocation } from 'react-router-dom'

export default function Navbar() {
  const { pathname } = useLocation()
  const link = (to, label) => (
    <Link to={to} className={`px-3 py-2 rounded ${pathname === to ? 'bg-blue-600 text-white' : 'text-blue-600 hover:bg-blue-50'}`}>{label}</Link>
  )
  return (
    <nav className="border-b bg-white">
      <div className="max-w-6xl mx-auto p-4 flex items-center justify-between">
        <div className="font-bold">AI Voter Engine</div>
        <div className="space-x-2">
          {link('/', 'Dashboard')}
          {link('/segments', 'Segments')}
          {link('/messages', 'Messages')}
        </div>
      </div>
    </nav>
  )
}