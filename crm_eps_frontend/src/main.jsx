import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import './index.css'
import Layout from './shared/components/Layout.jsx'
import Login from './features/auth/Login.jsx'
import Dashboard from './features/dashboard/Dashboard.jsx'
import Clientes from './features/clientes/Clientes.jsx'
import Tramites from './features/tramites/Tramites.jsx'
import Calendario from './features/calendario/Calendario.jsx'
import Reportes from './features/reportes/Reportes.jsx'
import Administracion from './features/administracion/Administracion.jsx'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route element={<Layout />}>
          <Route path="/" element={<Dashboard />} />
          <Route path="/clientes" element={<Clientes />} />
          <Route path="/tramites" element={<Tramites />} />
          <Route path="/calendario" element={<Calendario />} />
          <Route path="/reportes" element={<Reportes />} />
          <Route path="/administracion" element={<Administracion />} />
        </Route>
        <Route path="*" element={<Navigate to="/" />} />
      </Routes>
    </BrowserRouter>
  </StrictMode>
)
