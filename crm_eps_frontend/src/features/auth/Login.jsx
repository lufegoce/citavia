import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { login } from '../../shared/api.js'

export default function Login() {
  const [form, setForm] = useState({ username: '', password: '' })
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)
  const nav = useNavigate()

  async function onSubmit() {
    setLoading(true); setError(null)
    try { await login(form.username, form.password); nav('/') }
    catch (e) { setError(e.message) }
    finally { setLoading(false) }
  }

  return (
    <div className="min-h-screen grid place-items-center p-4">
      <div className="w-full max-w-sm bg-white rounded-2xl shadow-sm border border-slate-200 p-8">
        <h1 className="text-2xl font-bold">CRM EPS</h1>
        <p className="text-sm text-slate-500 mb-6">Citas, exámenes, medicamentos y procedimientos</p>
        <label className="block text-sm font-medium mb-1">Usuario</label>
        <input className="w-full border border-slate-300 rounded-lg px-3 py-2 mb-4 focus:outline-pino"
          value={form.username} onChange={e => setForm({ ...form, username: e.target.value })} />
        <label className="block text-sm font-medium mb-1">Contraseña</label>
        <input type="password" className="w-full border border-slate-300 rounded-lg px-3 py-2 mb-4 focus:outline-pino"
          value={form.password} onChange={e => setForm({ ...form, password: e.target.value })}
          onKeyDown={e => e.key === 'Enter' && onSubmit()} />
        {error && <p className="text-alerta text-sm mb-3">{error}</p>}
        <button onClick={onSubmit} disabled={loading}
          className="w-full bg-pino text-white rounded-lg py-2.5 font-medium hover:opacity-90 disabled:opacity-50">
          {loading ? 'Ingresando…' : 'Iniciar sesión'}
        </button>
      </div>
    </div>
  )
}
