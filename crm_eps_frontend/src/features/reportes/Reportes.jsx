import { useEffect, useState, useCallback } from 'react'
import { api } from '../../shared/api.js'
import EstadoBadge from '../../shared/components/EstadoBadge.jsx'

const TIPOS = ['cita', 'examen', 'medicamento', 'procedimiento']
const ESTADOS = ['solicitado', 'autorizado', 'agendado', 'vencido']
const HORIZONTES = [[7, 'Próximos 7 días'], [15, 'Próximos 15 días'],
  [30, 'Próximos 30 días'], [60, 'Próximos 60 días'], [0, 'Todas las fechas futuras']]

export default function Reportes() {
  const [filas, setFilas] = useState([])
  const [clientes, setClientes] = useState([])
  const [epsList, setEpsList] = useState([])
  const [filtro, setFiltro] = useState({ cliente: '', eps: '', tipo: '', estado: '', dias: 30 })
  const [cargando, setCargando] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    api('/clientes/?page_size=500').then(d => setClientes(d.results ?? d)).catch(() => {})
    api('/eps/').then(d => setEpsList(d.results ?? d)).catch(() => {})
  }, [])

  const consultar = useCallback(() => {
    setCargando(true); setError(null)
    const q = new URLSearchParams(Object.fromEntries(
      Object.entries(filtro).filter(([, v]) => v !== '' && v !== null)))
    api(`/tramites/reporte/?${q}`)
      .then(setFilas).catch(e => setError(e.message)).finally(() => setCargando(false))
  }, [filtro])

  useEffect(() => { consultar() }, [consultar])

  function exportarCsv() {
    const cab = ['Cliente', 'Documento', 'Teléfono', 'EPS', 'Tipo', 'Estado', 'Prioridad', 'Fecha', 'Días restantes']
    const cuerpo = filas.map(f => [f.cliente, f.documento, f.telefono, f.eps,
      f.tipo, f.estado, f.prioridad, f.fecha, f.dias_restantes])
    const csv = [cab, ...cuerpo]
      .map(r => r.map(c => `"${String(c ?? '').replaceAll('"', '""')}"`).join(';')).join('\n')
    const blob = new Blob(['\ufeff' + csv], { type: 'text/csv;charset=utf-8' })
    const a = document.createElement('a')
    a.href = URL.createObjectURL(blob)
    a.download = `reporte_proximos_eventos_${new Date().toISOString().slice(0, 10)}.csv`
    a.click()
    URL.revokeObjectURL(a.href)
  }

  const input = 'border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-pino bg-white'
  const urgencia = d => d <= 3 ? 'text-alerta font-semibold' : d <= 7 ? 'text-amber-600 font-medium' : 'text-slate-500'

  return (
    <div>
      <div className="flex items-center justify-between mb-1 gap-3 flex-wrap">
        <h1 className="text-2xl font-bold">Reportes</h1>
        <button onClick={exportarCsv} disabled={filas.length === 0}
          className="border border-pino text-pino rounded-lg px-4 py-2 text-sm font-medium hover:bg-pino-claro disabled:opacity-40">
          Descargar CSV
        </button>
      </div>
      <p className="text-slate-500 text-sm mb-4">Clientes con fechas próximas de citas, exámenes, medicamentos y procedimientos</p>

      <div className="flex gap-2 mb-4 flex-wrap">
        <select className={input} value={filtro.cliente} onChange={e => setFiltro({ ...filtro, cliente: e.target.value })}>
          <option value="">Todos los clientes</option>
          {clientes.map(c => <option key={c.id} value={c.id}>{c.nombres} {c.apellidos}</option>)}
        </select>
        <select className={input} value={filtro.eps} onChange={e => setFiltro({ ...filtro, eps: e.target.value })}>
          <option value="">Todas las EPS</option>
          {epsList.map(e => <option key={e.id} value={e.id}>{e.nombre}</option>)}
        </select>
        <select className={input} value={filtro.tipo} onChange={e => setFiltro({ ...filtro, tipo: e.target.value })}>
          <option value="">Todos los tipos</option>
          {TIPOS.map(t => <option key={t} value={t} className="capitalize">{t}</option>)}
        </select>
        <select className={input} value={filtro.estado} onChange={e => setFiltro({ ...filtro, estado: e.target.value })}>
          <option value="">Estados activos</option>
          {ESTADOS.map(t => <option key={t} value={t}>{t}</option>)}
        </select>
        <select className={input} value={filtro.dias} onChange={e => setFiltro({ ...filtro, dias: Number(e.target.value) })}>
          {HORIZONTES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
        </select>
      </div>
      {error && <p className="text-alerta text-sm mb-3">{error}</p>}

      <div className="bg-white rounded-xl border border-slate-200 overflow-x-auto">
        {cargando ? <p className="p-4 text-sm text-slate-400">Consultando…</p> :
          filas.length === 0 ? <p className="p-4 text-sm text-slate-400">Sin eventos próximos con estos filtros.</p> : (
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-xs text-slate-500 border-b border-slate-100 bg-arena">
                  <th className="p-3">Cliente</th>
                  <th className="p-3 hidden md:table-cell">EPS</th>
                  <th className="p-3">Tipo</th>
                  <th className="p-3 hidden md:table-cell">Estado</th>
                  <th className="p-3">Fecha</th>
                  <th className="p-3">Faltan</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filas.map(f => (
                  <tr key={`${f.tramite_id}`} className="hover:bg-arena">
                    <td className="p-3">
                      <div className="font-medium">{f.cliente}</div>
                      <div className="text-xs text-slate-400">{f.documento}{f.telefono ? ` · ${f.telefono}` : ''}</div>
                    </td>
                    <td className="p-3 hidden md:table-cell text-slate-500">{f.eps || '—'}</td>
                    <td className="p-3 capitalize">{f.tipo}</td>
                    <td className="p-3 hidden md:table-cell"><EstadoBadge estado={f.estado} /></td>
                    <td className="p-3">{f.fecha}</td>
                    <td className={`p-3 ${urgencia(f.dias_restantes)}`}>
                      {f.dias_restantes === 0 ? 'Hoy' : `${f.dias_restantes} d`}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
      </div>
    </div>
  )
}
