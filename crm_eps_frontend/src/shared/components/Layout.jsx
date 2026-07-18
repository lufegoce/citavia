import { Outlet, NavLink, useNavigate } from 'react-router-dom'
import { setTokens, usuarioActual } from '../api.js'

const base = [
  { to: '/', label: 'Tablero' },
  { to: '/clientes', label: 'Clientes' },
  { to: '/tramites', label: 'Trámites' },
  { to: '/calendario', label: 'Calendario' },
  { to: '/reportes', label: 'Reportes' },
]

export default function Layout() {
  const nav = useNavigate()
  const yo = usuarioActual()
  const links = yo?.es_admin ? [...base, { to: '/administracion', label: 'Administración' }] : base
  return (
    <div className="min-h-screen md:flex">
      <aside className="bg-tinta text-white md:w-56 md:min-h-screen flex md:flex-col items-center md:items-stretch justify-between p-4 md:p-6">
        <div>
          <div className="display font-bold text-lg leading-tight">CRM EPS</div>
          <div className="text-white/50 text-xs mb-0 md:mb-8">Gestión de salud · Medellín</div>
          <nav className="hidden md:flex flex-col gap-1">
            {links.map(l => (
              <NavLink key={l.to} to={l.to} end={l.to === '/'}
                className={({ isActive }) =>
                  `rounded-lg px-3 py-2 text-sm ${isActive ? 'bg-pino text-white' : 'text-white/70 hover:bg-white/10'}`}>
                {l.label}
              </NavLink>
            ))}
          </nav>
        </div>
        <div className="flex md:flex-col gap-2">
          <nav className="flex md:hidden gap-1">
            {links.map(l => (
              <NavLink key={l.to} to={l.to} end={l.to === '/'}
                className={({ isActive }) =>
                  `rounded-lg px-3 py-2 text-sm ${isActive ? 'bg-pino' : 'text-white/70'}`}>
                {l.label}
              </NavLink>
            ))}
          </nav>
          <button onClick={() => { setTokens(null); localStorage.removeItem('yo'); nav('/login') }}
            className="text-white/60 hover:text-white text-sm px-3 py-2">
            Cerrar sesión
          </button>
        </div>
      </aside>
      <main className="flex-1 p-4 md:p-8 max-w-6xl">
        <Outlet />
      </main>
    </div>
  )
}
