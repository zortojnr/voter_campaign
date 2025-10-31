import React, { useEffect, useState } from 'react'
import { getMessages, sendMessage } from '../services/api'

export default function Messages() {
  const [history, setHistory] = useState([])
  const [form, setForm] = useState({ channel: 'whatsapp', phone: '', message: '' })
  const [status, setStatus] = useState('')

  useEffect(() => {
    getMessages(50).then((r) => setHistory(r.messages)).catch((e) => setStatus(String(e)))
  }, [])

  const onSend = async (e) => {
    e.preventDefault()
    setStatus('Sending...')
    try {
      const res = await sendMessage(form)
      setStatus(res.ok ? 'Sent!' : 'Failed to send')
      const r = await getMessages(50)
      setHistory(r.messages)
    } catch (err) {
      setStatus(String(err))
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-semibold mb-4">Messages</h1>
      <form onSubmit={onSend} className="bg-white p-4 rounded shadow mb-6 grid grid-cols-1 md:grid-cols-4 gap-2">
        <select className="border p-2 rounded" value={form.channel} onChange={(e) => setForm({ ...form, channel: e.target.value })}>
          <option value="whatsapp">WhatsApp</option>
          <option value="sms_termii">SMS (Termii)</option>
          <option value="sms_twilio">SMS (Twilio)</option>
        </select>
        <input className="border p-2 rounded" placeholder="Phone" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
        <input className="border p-2 rounded md:col-span-2" placeholder="Message" value={form.message} onChange={(e) => setForm({ ...form, message: e.target.value })} />
        <button className="bg-blue-600 text-white rounded px-4 py-2">Send</button>
      </form>
      <div className="text-sm text-gray-600 mb-4">{status}</div>
      <div className="bg-white rounded shadow">
        <table className="w-full text-left">
          <thead>
            <tr className="border-b">
              <th className="p-2">When</th>
              <th className="p-2">Direction</th>
              <th className="p-2">Channel</th>
              <th className="p-2">To</th>
              <th className="p-2">From</th>
              <th className="p-2">Content</th>
              <th className="p-2">Status</th>
            </tr>
          </thead>
          <tbody>
            {history.map((m, i) => (
              <tr key={i} className="border-b">
                <td className="p-2">{new Date(m.created_at).toLocaleString()}</td>
                <td className="p-2">{m.direction}</td>
                <td className="p-2">{m.channel}</td>
                <td className="p-2">{m.to_phone}</td>
                <td className="p-2">{m.from_phone}</td>
                <td className="p-2">{m.content}</td>
                <td className="p-2">{m.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}