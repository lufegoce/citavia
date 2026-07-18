import { useEffect, useState } from 'react'
import { api } from '../../shared/api.js'
import EstadoBadge from '../../shared/components/EstadoBadge.jsx'

const ORDEN = ['solicitado', 'autorizado', 'agendado', 'cumplido', 'vencido', 'cancelado']

export default function Dashboard() {
  const [tablero, setTablero] = useState(null)
  const [porVencer, setPorVencer] = useState([])
  const [error, setError] = useState(null)

  useEffect(() => {
    Promise.all([api('/tramites/tablero/'), api('/tramites/por_vencer/')])
      .then(([t, v]) => { setTablero(t); setPorVencer(v.results ?? v) })
      .catch(e => setError(e.message))
  }, [])

  if (error) return <p className="text-alerta">{error}</p>

  return (
    <div>
      <h1 className="text-2xl font-bold mb-1">Tablero</h1>
      <p className="text-slate-500 text-sm mb-6">Estado general de la gestión</p>

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3 mb-8">
        {ORDEN.map(estado => (
          <div key={estado} className="bg-white rounded-xl border border-slate-200 p-4">
            <div className="display text-3xl font-semibold">{tablero?.[estado] ?? 0}</div>
            <EstadoBadge estado={estado} />
          </div>
        ))}
      </div>

      <h2 className="text-lg font-semibold mb-3">Por vencer (próximos 7 días)</h2>
      {porVencer.length === 0 ? (
        <p className="text-slate-400 text-sm">Sin trámites próximos a vencer. Todo al día.</p>
      ) : (
        <div className="bg-white rounded-xl border border-slate-200 divide-y divide-slate-100">
          {porVencer.map(t => (
            <div key={t.id} className="flex items-center justify-between p-4 gap-3">
              <div>
                <div className="font-medium">{t.cliente_nombre}</div>
                <div className="text-sm text-slate-500 capitalize">{t.tipo} · vence {t.fecha_limite}</div>
              </div>
              <EstadoBadge estado={t.estado} />
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
