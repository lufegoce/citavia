import { useEffect, useState, useCallback } from 'react'
import { api } from '../../shared/api.js'

const VACIO = { tipo_documento: 'CC', numero_documento: '', nombres: '', apellidos: '',
  fecha_expedicion: '', lugar_expedicion: '', fecha_nacimiento: '', lugar_nacimiento: '',
  sexo: '', grupo_sanguineo: '', estatura_cm: '', estado_civil: '', ocupacion: '',
  nivel_educativo: '', telefono: '', email: '', direccion: '', municipio: 'Medellín',
  comuna: '', barrio: '', zona: '', estrato: '',
  regimen: 'contributivo', eps: '', autorizacion_datos: false }

const OPCIONES = {
  sexo: [['M', 'Masculino'], ['F', 'Femenino']],
  grupo_sanguineo: ['O+', 'O-', 'A+', 'A-', 'B+', 'B-', 'AB+', 'AB-'].map(g => [g, g]),
  estado_civil: [['soltero', 'Soltero/a'], ['casado', 'Casado/a'], ['union_libre', 'Unión libre'],
    ['separado', 'Separado/a'], ['viudo', 'Viudo/a']],
  nivel_educativo: [['ninguno', 'Ninguno'], ['primaria', 'Primaria'], ['secundaria', 'Secundaria'],
    ['tecnico', 'Técnico/Tecnólogo'], ['universitario', 'Universitario'], ['posgrado', 'Posgrado']],
  zona: [['urbana', 'Urbana'], ['rural', 'Rural']],
  estrato: [1, 2, 3, 4, 5, 6].map(n => [n, `Estrato ${n}`]),
}

function Campo({ label, children }) {
  return (
    <div>
      <span className="block text-xs text-slate-400 mb-0.5">{label}</span>
      {children}
    </div>
  )
}

function Select({ campo, placeholder, form, setForm, input }) {
  return (
    <select className={input} value={form[campo] ?? ''}
      onChange={e => setForm({ ...form, [campo]: e.target.value })}>
      <option value="">{placeholder}…</option>
      {OPCIONES[campo].map(([v, l]) => <option key={v} value={v}>{l}</option>)}
    </select>
  )
}

export default function Clientes() {
  const [clientes, setClientes] = useState([])
  const [epsList, setEpsList] = useState([])
  const [busqueda, setBusqueda] = useState('')
  const [form, setForm] = useState(null)
  const [error, setError] = useState(null)

  const cargar = useCallback(() => {
    api(`/clientes/?search=${encodeURIComponent(busqueda)}`)
      .then(d => setClientes(d.results ?? d)).catch(e => setError(e.message))
  }, [busqueda])

  useEffect(() => { cargar() }, [cargar])
  useEffect(() => { api('/eps/').then(d => setEpsList(d.results ?? d)).catch(() => {}) }, [])

  async function guardar() {
    setError(null)
    try {
      const body = { ...form, eps: form.eps || null,
        fecha_autorizacion: form.autorizacion_datos ? new Date().toISOString() : null }
      for (const k of ['fecha_expedicion', 'fecha_nacimiento', 'estatura_cm', 'estrato'])
        if (body[k] === '') body[k] = null
      await (form.id ? api(`/clientes/${form.id}/`, { method: 'PATCH', body }) : api('/clientes/', { method: 'POST', body }))
      setForm(null); cargar()
    } catch (e) { setError(e.message) }
  }

  const input = 'w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-pino'

  return (
    <div>
      <div className="flex items-center justify-between mb-4 gap-3 flex-wrap">
        <h1 className="text-2xl font-bold">Clientes</h1>
        <button onClick={() => setForm(VACIO)} className="bg-pino text-white rounded-lg px-4 py-2 text-sm font-medium">
          Nuevo cliente
        </button>
      </div>
      <input placeholder="Buscar por nombre, documento o correo" className={`${input} mb-4 max-w-md`}
        value={busqueda} onChange={e => setBusqueda(e.target.value)} />
      {error && <p className="text-alerta text-sm mb-3">{error}</p>}

      {form && (
        <div className="bg-white rounded-xl border border-slate-200 p-5 mb-6">
          <h3 className="font-semibold text-sm text-pino uppercase tracking-wide mb-3">Datos de la cédula</h3>
          <div className="grid md:grid-cols-3 gap-3 mb-5">
            <div className="flex gap-2">
              <select className={input} style={{ maxWidth: 80 }} value={form.tipo_documento}
                onChange={e => setForm({ ...form, tipo_documento: e.target.value })}>
                {['CC', 'TI', 'CE', 'PA', 'RC', 'PT'].map(t => <option key={t}>{t}</option>)}
              </select>
              <input placeholder="Número de documento" className={input} value={form.numero_documento}
                onChange={e => setForm({ ...form, numero_documento: e.target.value })} />
            </div>
            <input placeholder="Nombres" className={input} value={form.nombres}
              onChange={e => setForm({ ...form, nombres: e.target.value })} />
            <input placeholder="Apellidos" className={input} value={form.apellidos}
              onChange={e => setForm({ ...form, apellidos: e.target.value })} />
            <Campo label="Fecha de expedición"><input type="date" className={input} value={form.fecha_expedicion || ''}
              onChange={e => setForm({ ...form, fecha_expedicion: e.target.value })} /></Campo>
            <input placeholder="Lugar de expedición" className={input} value={form.lugar_expedicion || ''}
              onChange={e => setForm({ ...form, lugar_expedicion: e.target.value })} />
            <Campo label="Fecha de nacimiento"><input type="date" className={input} value={form.fecha_nacimiento || ''}
              onChange={e => setForm({ ...form, fecha_nacimiento: e.target.value })} /></Campo>
            <input placeholder="Lugar de nacimiento" className={input} value={form.lugar_nacimiento || ''}
              onChange={e => setForm({ ...form, lugar_nacimiento: e.target.value })} />
            <Select campo="sexo" placeholder="Sexo" form={form} setForm={setForm} input={input} />
            <Select campo="grupo_sanguineo" placeholder="Grupo sanguíneo (RH)" form={form} setForm={setForm} input={input} />
            <input type="number" placeholder="Estatura (cm)" className={input} value={form.estatura_cm || ''}
              onChange={e => setForm({ ...form, estatura_cm: e.target.value })} />
          </div>

          <h3 className="font-semibold text-sm text-pino uppercase tracking-wide mb-3">Datos demográficos y de contacto</h3>
          <div className="grid md:grid-cols-3 gap-3 mb-5">
            <Select campo="estado_civil" placeholder="Estado civil" form={form} setForm={setForm} input={input} />
            <input placeholder="Ocupación" className={input} value={form.ocupacion || ''}
              onChange={e => setForm({ ...form, ocupacion: e.target.value })} />
            <Select campo="nivel_educativo" placeholder="Nivel educativo" form={form} setForm={setForm} input={input} />
            <input placeholder="Teléfono" className={input} value={form.telefono || ''}
              onChange={e => setForm({ ...form, telefono: e.target.value })} />
            <input placeholder="Correo electrónico" className={input} value={form.email || ''}
              onChange={e => setForm({ ...form, email: e.target.value })} />
            <input placeholder="Dirección" className={input} value={form.direccion || ''}
              onChange={e => setForm({ ...form, direccion: e.target.value })} />
            <input placeholder="Municipio" className={input} value={form.municipio || ''}
              onChange={e => setForm({ ...form, municipio: e.target.value })} />
            <input placeholder="Comuna" className={input} value={form.comuna || ''}
              onChange={e => setForm({ ...form, comuna: e.target.value })} />
            <input placeholder="Barrio" className={input} value={form.barrio || ''}
              onChange={e => setForm({ ...form, barrio: e.target.value })} />
            <Select campo="zona" placeholder="Zona" form={form} setForm={setForm} input={input} />
            <Select campo="estrato" placeholder="Estrato" form={form} setForm={setForm} input={input} />
          </div>

          <h3 className="font-semibold text-sm text-pino uppercase tracking-wide mb-3">Afiliación</h3>
          <div className="grid md:grid-cols-3 gap-3 mb-4">
            <select className={input} value={form.eps} onChange={e => setForm({ ...form, eps: e.target.value })}>
              <option value="">EPS…</option>
              {epsList.map(e => <option key={e.id} value={e.id}>{e.nombre}</option>)}
            </select>
            <select className={input} value={form.regimen} onChange={e => setForm({ ...form, regimen: e.target.value })}>
              <option value="contributivo">Contributivo</option>
              <option value="subsidiado">Subsidiado</option>
            </select>
          </div>
          <label className="flex items-center gap-2 text-sm mb-4">
            <input type="checkbox" checked={form.autorizacion_datos}
              onChange={e => setForm({ ...form, autorizacion_datos: e.target.checked })} />
            Autoriza tratamiento de datos (Ley 1581 de 2012)
          </label>
          <div className="flex gap-2">
            <button onClick={guardar} className="bg-pino text-white rounded-lg px-4 py-2 text-sm font-medium">Guardar cliente</button>
            <button onClick={() => setForm(null)} className="text-slate-500 text-sm px-3">Cancelar</button>
          </div>
        </div>
      )}

      <div className="bg-white rounded-xl border border-slate-200 divide-y divide-slate-100">
        {clientes.length === 0 && <p className="p-4 text-sm text-slate-400">Sin clientes aún. Crea el primero.</p>}
        {clientes.map(c => (
          <button key={c.id} onClick={() => setForm(c)}
            className="w-full text-left p-4 hover:bg-arena flex justify-between items-center gap-3">
            <div>
              <div className="font-medium">{c.nombres} {c.apellidos}</div>
              <div className="text-sm text-slate-500">{c.tipo_documento} {c.numero_documento} · {c.eps_nombre || 'Sin EPS'}</div>
            </div>
            <span className="text-xs text-slate-400 capitalize">{c.regimen}</span>
          </button>
        ))}
      </div>
    </div>
  )
}
