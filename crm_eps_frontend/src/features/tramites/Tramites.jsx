import { useEffect, useState, useCallback } from 'react'
import { api, apiUpload } from '../../shared/api.js'
import EstadoBadge from '../../shared/components/EstadoBadge.jsx'

const TIPOS = ['cita', 'examen', 'medicamento', 'procedimiento']
const CON_DOCUMENTOS = ['examen', 'medicamento', 'procedimiento']
const TIPOS_DOC = [['resultado', 'Resultado'], ['formula', 'Fórmula médica'],
  ['autorizacion', 'Autorización'], ['orden', 'Orden médica'], ['otro', 'Otro']]
const ESTADOS = ['solicitado', 'autorizado', 'agendado', 'cumplido', 'vencido', 'cancelado']

const DETALLE_VACIO = {
  cita: { especialidad: '', ips_nombre: '', fecha_hora: '', modalidad: 'presencial' },
  examen: { nombre_examen: '', codigo_cups: '', ips_nombre: '', fecha_toma: '' },
  medicamento: { nombre_medicamento: '', codigo_mipres: '', cantidad: '', farmacia_entrega: '', fecha_entrega: '' },
  procedimiento: { nombre_procedimiento: '', codigo_cups: '', ips_nombre: '', fecha_programada: '' },
}

export default function Tramites() {
  const [tramites, setTramites] = useState([])
  const [clientes, setClientes] = useState([])
  const [filtro, setFiltro] = useState({ tipo: '', estado: '' })
  const [form, setForm] = useState(null)
  const [error, setError] = useState(null)

  const cargar = useCallback(() => {
    const q = new URLSearchParams(Object.fromEntries(Object.entries(filtro).filter(([, v]) => v)))
    api(`/tramites/?${q}`).then(d => setTramites(d.results ?? d)).catch(e => setError(e.message))
  }, [filtro])

  useEffect(() => { cargar() }, [cargar])
  useEffect(() => { api('/clientes/').then(d => setClientes(d.results ?? d)).catch(() => {}) }, [])

  function nuevo() {
    setForm({ cliente: '', tipo: 'cita', prioridad: 'media', estado: 'solicitado',
      fecha_limite: '', descripcion: '', detalle: { ...DETALLE_VACIO.cita } })
  }

  async function guardar() {
    setError(null)
    try {
      const detalle = Object.fromEntries(Object.entries(form.detalle).filter(([, v]) => v !== ''))
      const body = { cliente: form.cliente, tipo: form.tipo, prioridad: form.prioridad,
        estado: form.estado, descripcion: form.descripcion,
        fecha_limite: form.fecha_limite || null, [form.tipo]: detalle }
      await (form.id ? api(`/tramites/${form.id}/`, { method: 'PATCH', body }) : api('/tramites/', { method: 'POST', body }))
      setForm(null); cargar()
    } catch (e) { setError(e.message) }
  }

  function editar(t) {
    setForm({ ...t, detalle: { ...DETALLE_VACIO[t.tipo], ...(t[t.tipo] || {}) } })
  }

  async function subirPdf(e) {
    const archivo = e.target.files?.[0]
    if (!archivo) return
    if (!archivo.name.toLowerCase().endsWith('.pdf')) { setError('Solo se permiten archivos PDF.'); return }
    setError(null)
    const fd = new FormData()
    fd.append('tramite', form.id)
    fd.append('archivo', archivo)
    fd.append('nombre', archivo.name)
    fd.append('tipo_documento', form.tipoDoc || 'otro')
    try {
      const doc = await apiUpload('/documentos/', fd)
      setForm(f => ({ ...f, documentos: [doc, ...(f.documentos || [])] }))
    } catch (err) { setError(err.message) }
    e.target.value = ''
  }

  const input = 'w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-pino'
  const setD = (k, v) => setForm(f => ({ ...f, detalle: { ...f.detalle, [k]: v } }))

  return (
    <div>
      <div className="flex items-center justify-between mb-4 gap-3 flex-wrap">
        <h1 className="text-2xl font-bold">Trámites</h1>
        <button onClick={nuevo} className="bg-pino text-white rounded-lg px-4 py-2 text-sm font-medium">Nuevo trámite</button>
      </div>

      <div className="flex gap-2 mb-4 flex-wrap">
        <select className={`${input} w-auto`} value={filtro.tipo} onChange={e => setFiltro({ ...filtro, tipo: e.target.value })}>
          <option value="">Todos los tipos</option>
          {TIPOS.map(t => <option key={t} value={t} className="capitalize">{t}</option>)}
        </select>
        <select className={`${input} w-auto`} value={filtro.estado} onChange={e => setFiltro({ ...filtro, estado: e.target.value })}>
          <option value="">Todos los estados</option>
          {ESTADOS.map(t => <option key={t} value={t}>{t}</option>)}
        </select>
      </div>
      {error && <p className="text-alerta text-sm mb-3">{error}</p>}

      {form && (
        <div className="bg-white rounded-xl border border-slate-200 p-5 mb-6 grid md:grid-cols-2 gap-3">
          <select className={input} value={form.cliente} onChange={e => setForm({ ...form, cliente: e.target.value })}>
            <option value="">Cliente…</option>
            {clientes.map(c => <option key={c.id} value={c.id}>{c.nombres} {c.apellidos}</option>)}
          </select>
          <select className={input} value={form.tipo} disabled={!!form.id}
            onChange={e => setForm({ ...form, tipo: e.target.value, detalle: { ...DETALLE_VACIO[e.target.value] } })}>
            {TIPOS.map(t => <option key={t} value={t}>{t}</option>)}
          </select>
          <select className={input} value={form.estado} onChange={e => setForm({ ...form, estado: e.target.value })}>
            {ESTADOS.map(t => <option key={t} value={t}>{t}</option>)}
          </select>
          <div className="flex items-center gap-2">
            <span className="text-sm text-slate-500 shrink-0">Vence</span>
            <input type="date" className={input} value={form.fecha_limite || ''}
              onChange={e => setForm({ ...form, fecha_limite: e.target.value })} />
          </div>

          {Object.keys(form.detalle).map(k => (
            <input key={k} placeholder={k.replaceAll('_', ' ')} className={`${input} capitalize`}
              type={k.startsWith('fecha') ? 'datetime-local' : 'text'}
              value={form.detalle[k] ?? ''} onChange={e => setD(k, e.target.value)} />
          ))}

          {CON_DOCUMENTOS.includes(form.tipo) && (
            <div className="md:col-span-2 border border-dashed border-slate-300 rounded-lg p-4">
              <div className="text-sm font-medium mb-2">Documentos PDF</div>
              {form.id ? (
                <>
                  <div className="flex gap-2 items-center flex-wrap mb-3">
                    <select className={`${input} w-auto`} value={form.tipoDoc || 'otro'}
                      onChange={e => setForm({ ...form, tipoDoc: e.target.value })}>
                      {TIPOS_DOC.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
                    </select>
                    <label className="bg-pino-claro text-pino rounded-lg px-4 py-2 text-sm font-medium cursor-pointer">
                      Adjuntar PDF
                      <input type="file" accept="application/pdf" className="hidden" onChange={subirPdf} />
                    </label>
                    <span className="text-xs text-slate-400">Máx. 10 MB</span>
                  </div>
                  {(form.documentos || []).length === 0
                    ? <p className="text-sm text-slate-400">Sin documentos adjuntos.</p>
                    : (form.documentos || []).map(d => (
                        <a key={d.id} href={d.archivo_url || d.archivo} target="_blank" rel="noreferrer"
                          className="block text-sm text-pino hover:underline py-0.5">
                          📄 {d.nombre || 'Documento'} · <span className="text-slate-400 capitalize">{d.tipo_documento}</span>
                        </a>
                      ))}
                </>
              ) : (
                <p className="text-sm text-slate-400">Guarda el trámite primero para poder adjuntar documentos.</p>
              )}
            </div>
          )}

          <textarea placeholder="Descripción u observaciones" className={`${input} md:col-span-2`} rows={2}
            value={form.descripcion || ''} onChange={e => setForm({ ...form, descripcion: e.target.value })} />
          <div className="md:col-span-2 flex gap-2">
            <button onClick={guardar} className="bg-pino text-white rounded-lg px-4 py-2 text-sm font-medium">Guardar trámite</button>
            <button onClick={() => setForm(null)} className="text-slate-500 text-sm px-3">Cancelar</button>
          </div>
        </div>
      )}

      <div className="bg-white rounded-xl border border-slate-200 divide-y divide-slate-100">
        {tramites.length === 0 && <p className="p-4 text-sm text-slate-400">Sin trámites con este filtro.</p>}
        {tramites.map(t => (
          <button key={t.id} onClick={() => editar(t)}
            className="w-full text-left p-4 hover:bg-arena flex justify-between items-center gap-3">
            <div>
              <div className="font-medium">{t.cliente_nombre}</div>
              <div className="text-sm text-slate-500 capitalize">
                {t.tipo}{t.fecha_limite ? ` · vence ${t.fecha_limite}` : ''} · prioridad {t.prioridad}
              </div>
            </div>
            <EstadoBadge estado={t.estado} />
          </button>
        ))}
      </div>
    </div>
  )
}
