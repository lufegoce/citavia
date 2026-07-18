import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../../shared/api.js'

const MESES = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio',
  'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre']
const DIAS = ['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom']
const COLOR_TIPO = {
  cita: 'bg-pino text-white',
  examen: 'bg-sky-600 text-white',
  medicamento: 'bg-amber-500 text-white',
  procedimiento: 'bg-violet-600 text-white',
}

export default function Calendario() {
  const hoy = new Date()
  const [anio, setAnio] = useState(hoy.getFullYear())
  const [mes, setMes] = useState(hoy.getMonth() + 1)
  const [eventos, setEventos] = useState([])
  const [diaSel, setDiaSel] = useState(null)
  const [error, setError] = useState(null)
  const nav = useNavigate()

  useEffect(() => {
    setDiaSel(null)
    api(`/tramites/calendario/?anio=${anio}&mes=${mes}`)
      .then(setEventos).catch(e => setError(e.message))
  }, [anio, mes])

  function cambiar(delta) {
    let m = mes + delta, a = anio
    if (m < 1) { m = 12; a-- }
    if (m > 12) { m = 1; a++ }
    setMes(m); setAnio(a)
  }

  const porDia = {}
  for (const ev of eventos) {
    const f = ev.fecha || ev.fecha_limite
    if (!f) continue
    const d = parseInt(f.slice(8, 10), 10)
    ;(porDia[d] ??= []).push(ev)
  }

  const primerDia = (new Date(anio, mes - 1, 1).getDay() + 6) % 7  // lunes = 0
  const diasMes = new Date(anio, mes, 0).getDate()
  const celdas = [...Array(primerDia).fill(null), ...Array.from({ length: diasMes }, (_, i) => i + 1)]
  const esHoy = d => d === hoy.getDate() && mes === hoy.getMonth() + 1 && anio === hoy.getFullYear()

  return (
    <div>
      <div className="flex items-center justify-between mb-4 flex-wrap gap-2">
        <h1 className="text-2xl font-bold">Calendario</h1>
        <div className="flex items-center gap-2">
          <button onClick={() => cambiar(-1)} className="border border-slate-300 rounded-lg w-9 h-9 hover:bg-white">‹</button>
          <span className="display font-semibold w-40 text-center">{MESES[mes - 1]} {anio}</span>
          <button onClick={() => cambiar(1)} className="border border-slate-300 rounded-lg w-9 h-9 hover:bg-white">›</button>
        </div>
      </div>
      {error && <p className="text-alerta text-sm mb-3">{error}</p>}

      <div className="flex flex-wrap gap-3 mb-3 text-xs">
        {Object.entries(COLOR_TIPO).map(([t, c]) => (
          <span key={t} className="flex items-center gap-1.5 capitalize">
            <span className={`w-3 h-3 rounded-full inline-block ${c.split(' ')[0]}`} /> {t}
          </span>
        ))}
      </div>

      <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
        <div className="grid grid-cols-7 border-b border-slate-100 bg-arena">
          {DIAS.map(d => <div key={d} className="p-2 text-center text-xs font-medium text-slate-500">{d}</div>)}
        </div>
        <div className="grid grid-cols-7">
          {celdas.map((d, i) => (
            <button key={i} disabled={!d} onClick={() => setDiaSel(d)}
              className={`min-h-16 md:min-h-24 border-b border-r border-slate-100 p-1.5 text-left align-top
                ${d ? 'hover:bg-arena' : 'bg-slate-50'} ${diaSel === d ? 'ring-2 ring-pino ring-inset' : ''}`}>
              {d && (
                <>
                  <span className={`text-xs font-medium ${esHoy(d) ? 'bg-pino text-white rounded-full px-1.5 py-0.5' : 'text-slate-500'}`}>{d}</span>
                  <div className="mt-1 flex flex-wrap gap-1">
                    {(porDia[d] || []).slice(0, 3).map(ev => (
                      <span key={ev.id} className={`w-2 h-2 rounded-full ${COLOR_TIPO[ev.tipo]?.split(' ')[0]}`} />
                    ))}
                    {(porDia[d] || []).length > 3 && <span className="text-[10px] text-slate-400">+{porDia[d].length - 3}</span>}
                  </div>
                </>
              )}
            </button>
          ))}
        </div>
      </div>

      {diaSel && (
        <div className="mt-4">
          <h2 className="font-semibold mb-2">{diaSel} de {MESES[mes - 1]}</h2>
          {(porDia[diaSel] || []).length === 0
            ? <p className="text-sm text-slate-400">Sin eventos este día.</p>
            : (
              <div className="bg-white rounded-xl border border-slate-200 divide-y divide-slate-100">
                {porDia[diaSel].map(ev => (
                  <button key={ev.id} onClick={() => nav('/tramites')}
                    className="w-full text-left p-3 hover:bg-arena flex items-center gap-3">
                    <span className={`text-xs rounded-full px-2 py-0.5 capitalize ${COLOR_TIPO[ev.tipo]}`}>{ev.tipo}</span>
                    <span className="text-sm font-medium">{ev.cliente}</span>
                    {ev.fecha?.length > 10 && <span className="text-xs text-slate-400 ml-auto">{ev.fecha.slice(11, 16)}</span>}
                  </button>
                ))}
              </div>
            )}
        </div>
      )}
    </div>
  )
}
