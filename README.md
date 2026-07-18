# CRM EPS Medellín

Plataforma web para administrar la gestión de clientes ante EPS de Medellín, Colombia: citas médicas, exámenes, medicamentos y procedimientos, con historial, recordatorios multicanal y control por roles.

## Estructura

```
crm_eps_backend/    Django + DRF (API REST, JWT, admin)
crm_eps_frontend/   React + Vite + Tailwind CSS 4
docker-compose.yml  Despliegue con Postgres, backend, cron y frontend
```

## Desarrollo local

### Backend

```bash
cd crm_eps_backend/crm_eps
python -m venv venv && source venv/bin/activate   # en Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py cargar_eps            # EPS principales de Medellín
python manage.py parametros_iniciales  # configuración por defecto
python manage.py createsuperuser
python manage.py runserver             # http://localhost:8000
```

### Frontend

```bash
cd crm_eps_frontend
npm install
npm run dev   # http://localhost:5173 (proxy /api → :8000)
```

### Notificaciones

```bash
python manage.py enviar_notificaciones   # ejecutar cada minuto vía cron en producción
```

## Variables de entorno

Copia `.env.example` a `.env` y completa los valores (credenciales de Twilio, Telegram, SMTP, base de datos, `SECRET_KEY`, etc). En desarrollo local sin Docker, el backend usa SQLite y valores por defecto si `.env` no está presente.

## Despliegue con Docker

```bash
cp .env.example .env   # y completa los valores
docker compose up -d --build
```

Servicios:

- `db`: PostgreSQL 16
- `backend`: API Django servida con gunicorn (aplica migraciones al iniciar)
- `cron`: ejecuta `enviar_notificaciones` cada minuto
- `frontend`: build de Vite servido por nginx (proxy `/api` y `/media` al backend)

La aplicación queda disponible en `http://localhost` (frontend) y la API en `http://localhost:8000/api/`.

## Cumplimiento legal (Colombia)

Los datos de salud son datos sensibles bajo la Ley 1581 de 2012:

- Autorización expresa del titular antes de registrar sus datos (`autorizacion_datos`)
- Auditoría de accesos a datos de clientes (`AuditoriaAcceso`, solo lectura)
- HTTPS obligatorio en producción, contraseñas con hash, JWT de vida corta
- Principio de minimización de datos
