# CRM EPS Medellín — Backend

API REST para gestión de clientes de EPS: citas, exámenes, medicamentos y procedimientos.

**Stack:** Django 6 + Django REST Framework + JWT + PostgreSQL

## Instalación

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Por defecto usa SQLite (desarrollo). Para producción, configura PostgreSQL en `crm_eps/settings.py` con las variables de entorno `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`.

## Endpoints principales

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/api/token/` | Login (JWT) |
| GET/POST | `/api/clientes/` | Clientes (búsqueda: `?search=`, filtros: `?eps=&regimen=`) |
| GET/POST | `/api/tramites/` | Trámites (filtros: `?tipo=&estado=&cliente=`) |
| GET | `/api/tramites/por_vencer/` | Trámites con fecha límite ≤ 7 días |
| GET | `/api/tramites/tablero/` | Conteo por estado (dashboard) |
| GET/POST | `/api/notificaciones/` | Recordatorios programados |
| — | `/admin/` | Panel administrativo completo |

## Crear un trámite (ejemplo)

```json
POST /api/tramites/
{
  "cliente": 1,
  "tipo": "cita",
  "prioridad": "alta",
  "fecha_limite": "2026-08-15",
  "cita": {
    "especialidad": "Cardiología",
    "ips_nombre": "Clínica Las Américas",
    "modalidad": "presencial"
  }
}
```

## Cumplimiento Ley 1581/2012

- Campo `autorizacion_datos` obligatorio al crear clientes
- Tabla `AuditoriaAcceso` registra consultas a datos de clientes (solo lectura en admin)
- Recuerda: política de tratamiento de datos + registro en RNBD ante la SIC
