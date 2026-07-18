import { useEffect, useState, useCallback } from 'react'
import { api } from '../../shared/api.js'

const ROLES = [['admin', 'Administrador'], ['gestor', 'Gestor'], ['cliente', 'Cliente']]
const USUARIO_VACIO = { username: '', email: '', first_name: '', last_name: '',
  rol: 'gestor', telefono: '', is_active: true, password: '' }

export default function Administracion() {
  const [tab, setTab] = useState('usuarios')
  const [usuarios, setUsuarios] = useState([])
  const [parametros, setParametros] = useState([])
  const [formU, setFormU] = useState(null)
  const [paramEdit, setParamEdit] = useState({})
  const [busqueda, setBusqueda] = useState('')
  const [error, setError] = useState(null)
  const [aviso, setAviso] = useState(null)

  const cargarUsuarios = useCallback(() => {
    api(`/usuarios/?search=${encodeURIComponent(busqueda)}`)
      .then(d => setUsuarios(d.results ?? d)).catch(e => setError(e.message))
  }, [busqueda])

  useEffect(() => { cargarUsuarios() }, [cargarUsuarios])
  useEffect(() => {
    api('/parametros/').then(d => setParametros(d.results ?? d)).catch(e => setError(e.message))
  }, [])

  async function guardarUsuario() {
    setError(null); setAviso(null)
    try {
      const body = { ...formU }
      if (formU.id && !body.password) delete body.password
      await (formU.id ? api(`/usuarios/${formU.id}/`, { method: 'PATCH', body })
                      : api('/usuarios/', { method: 'POST', body }))
      setFormU(null); cargarUsuarios()
      setAviso('Usuario guardado correctamente.')
    } catch (e) { setError(e.message) }
  }

  async function alternarActivo(u) {
    setError(null)
    try {
      await api(`/usuarios/${u.id}/`, { method: 'PATCH', body: { is_active: !u.is_active } })
      cargarUsuarios()
    } catch (e) { setError(e.message) }
  }

  async function guardarParametro(p) {
    setError(null); setAviso(null)
    try {
      const valor = paramEdit[p.id] ?? p.valor
      await api(`/parametros/${p.id}/`, { method: 'PATCH', body: { valor } })
      setParametros(ps => ps.map(x => x.id === p.id ? { ...x, valor } : x))
      setParamEdit(pe => { const c = { ...pe }; delete c[p.id]; return c })
      setAviso(`Parámetro "${p.clave}" actualizado.`)
    } catch (e) { setError(e.message) }
  }

  const input = 'w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-pino'

  return (
    <div>
      <h1 className="text-2xl font-bold mb-1">Administración</h1>
      <p className="text-slate-500 text-sm mb-4">Usuarios, roles y configuración del sistema</p>

      <div className="flex gap-1 mb-5 border-b border-slate-200">
        {[['usuarios', 'Usuarios y roles'], ['config', 'Configuración']].map(([v, l]) => (
          <button key={v} onClick={() => { setTab(v); setError(null); setAviso(null) }}
            className={`px-4 py-2 text-sm font-medium border-b-2 -mb-px
              ${tab === v ? 'border-pino text-pino' : 'border-transparent text-slate-500 hover:text-tinta'}`}>
            {l}
          </button>
        ))}
      </div>

      {error && <p className="text-alerta text-sm mb-3">{error}</p>}
      {aviso && <p className="text-pino text-sm mb-3">{aviso}</p>}

      {tab === 'usuarios' && (
        <div>
          <div className="flex gap-2 mb-4 flex-wrap">
            <input placeholder="Buscar usuario, nombre o correo" className={`${input} max-w-sm`}
              value={busqueda} onChange={e => setBusqueda(e.target.value)} />
            <button onClick={() => setFormU(USUARIO_VACIO)}
              className="bg-pino text-white rounded-lg px-4 py-2 text-sm font-medium">Nuevo usuario</button>
          </div>

          {formU && (
            <div className="bg-white rounded-xl border border-slate-200 p-5 mb-5 grid md:grid-cols-2 gap-3">
              <input placeholder="Usuario (login)" className={input} value={formU.username}
                disabled={!!formU.id} onChange={e => setFormU({ ...formU, username: e.target.value })} />
              <input placeholder="Correo electrónico" className={input} value={formU.email}
                onChange={e => setFormU({ ...formU, email: e.target.value })} />
              <input placeholder="Nombres" className={input} value={formU.first_name}
                onChange={e => setFormU({ ...formU, first_name: e.target.value })} />
              <input placeholder="Apellidos" className={input} value={formU.last_name}
                onChange={e => setFormU({ ...formU, last_name: e.target.value })} />
              <select className={input} value={formU.rol} onChange={e => setFormU({ ...formU, rol: e.target.value })}>
                {ROLES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
              </select>
              <input placeholder="Teléfono" className={input} value={formU.telefono}
                onChange={e => setFormU({ ...formU, telefono: e.target.value })} />
              <input type="password" autoComplete="new-password" className={input}
                placeholder={formU.id ? 'Nueva contraseña (dejar vacío para no cambiar)' : 'Contraseña'}
                value={formU.password || ''} onChange={e => setFormU({ ...formU, password: e.target.value })} />
              <label className="flex items-center gap-2 text-sm">
                <input type="checkbox" checked={formU.is_active}
                  onChange={e => setFormU({ ...formU, is_active: e.target.checked })} />
                Usuario activo
              </label>
              <div className="md:col-span-2 flex gap-2">
                <button onClick={guardarUsuario} className="bg-pino text-white rounded-lg px-4 py-2 text-sm font-medium">Guardar usuario</button>
                <button onClick={() => setFormU(null)} className="text-slate-500 text-sm px-3">Cancelar</button>
              </div>
              <p className="md:col-span-2 text-xs text-slate-400">
                Roles: <b>Administrador</b> gestiona usuarios y configuración · <b>Gestor</b> opera clientes y trámites · <b>Cliente</b> solo consulta.
              </p>
            </div>
          )}

          <div className="bg-white rounded-xl border border-slate-200 divide-y divide-slate-100">
            {usuarios.map(u => (
              <div key={u.id} className="p-4 flex items-center justify-between gap-3 flex-wrap">
                <button onClick={() => setFormU({ ...u, password: '' })} className="text-left">
                  <div className="font-medium">{u.first_name || u.last_name ? `${u.first_name} ${u.last_name}` : u.username}
                    <span className="text-slate-400 font-normal"> · @{u.username}</span></div>
                  <div className="text-sm text-slate-500">{u.email || 'sin correo'}</div>
                </button>
                <div className="flex items-center gap-3">
                  <span className="text-xs rounded-full px-2.5 py-0.5 bg-pino-claro text-pino capitalize">{u.rol}</span>
                  <button onClick={() => alternarActivo(u)}
                    className={`text-xs rounded-full px-2.5 py-0.5 ${u.is_active
                      ? 'bg-emerald-100 text-emerald-800' : 'bg-slate-100 text-slate-400'}`}>
                    {u.is_active ? 'Activo' : 'Inactivo'}
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === 'config' && (
        <div className="bg-white rounded-xl border border-slate-200 divide-y divide-slate-100">
          {parametros.map(p => (
            <div key={p.id} className="p-4 grid md:grid-cols-[1fr_1fr_auto] gap-3 items-center">
              <div>
                <div className="font-medium text-sm">{p.clave}</div>
                <div className="text-xs text-slate-400">{p.descripcion}</div>
              </div>
              <input className={input} value={paramEdit[p.id] ?? p.valor}
                onChange={e => setParamEdit({ ...paramEdit, [p.id]: e.target.value })} />
              <button onClick={() => guardarParametro(p)}
                disabled={paramEdit[p.id] === undefined || paramEdit[p.id] === p.valor}
                className="bg-pino text-white rounded-lg px-4 py-2 text-sm font-medium disabled:opacity-40">
                Guardar
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
