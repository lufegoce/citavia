const estilos = {
  solicitado: 'bg-slate-200 text-slate-700',
  autorizado: 'bg-sky-100 text-sky-800',
  agendado: 'bg-pino-claro text-pino',
  cumplido: 'bg-emerald-100 text-emerald-800',
  vencido: 'bg-orange-100 text-alerta',
  cancelado: 'bg-slate-100 text-slate-400 line-through',
}

export default function EstadoBadge({ estado }) {
  return (
    <span className={`inline-block rounded-full px-2.5 py-0.5 text-xs font-medium capitalize ${estilos[estado] || ''}`}>
      {estado}
    </span>
  )
}
