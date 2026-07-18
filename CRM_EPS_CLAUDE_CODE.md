# CRM EPS Medellín — Especificación completa para Claude Code

> **Instrucción para Claude Code:** Construye este proyecto completo siguiendo esta especificación al pie de la letra. Crea la estructura, instala dependencias, genera migraciones, verifica que todo compile y deja el sistema listo para ejecutar. Trabaja por fases en el orden indicado y valida cada fase antes de continuar.

---

## 1. Objetivo del sistema

Plataforma web tipo CRM para administrar la información de clientes respecto a procesos de gestión ante EPS de Medellín, Colombia:

- **Citas** médicas (presencial / telemedicina)
- **Exámenes** (con código CUPS y URL de resultados)
- **Medicamentos** (con código MIPRES, cantidad, farmacia de entrega)
- **Procedimientos** (con preparación e instrucciones)

Cada gestión es un **trámite** con ciclo de vida: `solicitado → autorizado → agendado → cumplido` (o `vencido` / `cancelado`), con historial de cambios, fecha límite y recordatorios multicanal.

**Roles:** `admin`, `gestor`, `cliente` (portal de consulta).

---

## 2. Stack tecnológico (usar versiones más recientes estables)

| Capa | Tecnología |
|---|---|
| Backend | Python 3.12+, Django 6+, Django REST Framework, SimpleJWT, django-filter |
| Base de datos | PostgreSQL 16+ (SQLite solo en desarrollo) |
| Frontend | React 19+, Vite 7+, Tailwind CSS 4+ (plugin `@tailwindcss/vite`), React Router 7+ |
| Notificaciones | Twilio (WhatsApp, SMS, llamada con TTS en español), Telegram Bot API, SMTP (email) |
| Despliegue | Docker + docker-compose, gunicorn, nginx |

---

## 3. Estructura del proyecto

```
crm-eps/
├── backend/
│   ├── crm_eps/                 # settings, urls
│   ├── gestion/
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── admin.py
│   │   ├── servicios/notificaciones.py
│   │   └── management/commands/enviar_notificaciones.py
│   ├── requirements.txt
│   └── manage.py
├── frontend/
│   ├── src/
│   │   ├── api.js               # cliente fetch con JWT + refresh automático
│   │   ├── main.jsx             # rutas
│   │   ├── components/          # Layout.jsx, EstadoBadge.jsx
│   │   └── pages/               # Login, Dashboard, Clientes, Tramites
│   ├── vite.config.js           # proxy /api → http://localhost:8000
│   └── index.html
├── docker-compose.yml
└── README.md
```

---

## 4. Modelo de datos (Django models)

### Usuario (extiende AbstractUser)
- `rol`: choices `admin | gestor | cliente`
- `telefono`

### EPS
- `nombre`, `nit`, `telefono`, `canal_pqrs`

### Cliente
**Datos de la cédula:**
- `tipo_documento`: `CC | TI | CE | PA | RC | PT`
- `numero_documento` — único junto con tipo_documento
- `nombres`, `apellidos`
- `fecha_expedicion`, `lugar_expedicion`
- `fecha_nacimiento`, `lugar_nacimiento`
- `sexo`: `M | F` · `grupo_sanguineo`: `O+ O- A+ A- B+ B- AB+ AB-` · `estatura_cm`

**Datos demográficos y de contacto:**
- `estado_civil`: `soltero | casado | union_libre | separado | viudo`
- `ocupacion` · `nivel_educativo`: `ninguno | primaria | secundaria | tecnico | universitario | posgrado`
- `telefono`, `email`, `direccion`
- `municipio` (default 'Medellín'), `comuna`, `barrio`, `zona`: `urbana | rural`, `estrato`: 1–6

**Afiliación:**
- `eps` (FK), `regimen`: `contributivo | subsidiado`
- `autorizacion_datos` (Boolean, **obligatorio True para crear** — Ley 1581/2012), `fecha_autorizacion`
- `usuario` (OneToOne opcional, para acceso al portal)
- `telegram_chat_id` (opcional, para notificaciones Telegram)

### Tramite (entidad central)
- `cliente` (FK), `gestor` (FK Usuario)
- `tipo`: `cita | examen | medicamento | procedimiento`
- `descripcion`, `prioridad`: `baja | media | alta | urgente`
- `estado`: `solicitado | autorizado | agendado | cumplido | vencido | cancelado`
- `fecha_solicitud` (auto), `fecha_limite`
- **Al cambiar estado, crear registro automático en TramiteHistorial** (override de `save()`)

### Detalles OneToOne con Tramite (según tipo)
- **Cita:** especialidad, profesional, ips_nombre, fecha_hora, modalidad (`presencial | telemedicina`)
- **Examen:** nombre_examen, codigo_cups, ips_nombre, fecha_toma, resultado_url
- **Medicamento:** nombre_medicamento, codigo_mipres, cantidad, frecuencia, farmacia_entrega, fecha_entrega
- **Procedimiento:** nombre_procedimiento, codigo_cups, ips_nombre, fecha_programada, requiere_preparacion, instrucciones

### TramiteHistorial
- tramite (FK), estado_anterior, estado_nuevo, observacion, usuario, fecha

### Notificacion
- tramite (FK), `canal`: `whatsapp | sms | telegram | email | llamada`
- mensaje, programada (datetime), enviada (bool), enviada_en, `intentos` (máx 3), `error`

### DocumentoTramite (adjuntos PDF)
- `tramite` (FK) — **solo permitido si el trámite es de tipo `examen`, `medicamento` o `procedimiento`** (validar en modelo y serializer)
- `archivo`: FileField `upload_to='documentos/%Y/%m/'` con validador: extensión .pdf y máximo 10 MB
- `nombre`, `tipo_documento`: `resultado | formula | autorizacion | orden | otro`
- `subido_por` (FK Usuario, asignado automáticamente), `fecha` (auto)
- Configurar `MEDIA_URL='/media/'` y `MEDIA_ROOT`; servir media en desarrollo; en producción vía nginx

### ParametroSistema (configuración)
- `clave` (única), `valor`, `descripcion`, `actualizado_en`, `actualizado_por`
- Método de clase `obtener(clave, defecto)` para leer configuración desde el código
- Comando `python manage.py parametros_iniciales` crea: nombre_entidad, dias_alerta_vencimiento (7), horizonte_reporte_defecto (30), canal_notificacion_defecto (whatsapp), mensaje_recordatorio (plantilla con {nombre}, {tipo}, {fecha})

### AuditoriaAcceso (cumplimiento datos sensibles)
- usuario, cliente, accion, entidad, detalle (JSONB), ip, fecha
- **Solo lectura en el admin** (sin add/delete)

---

## 5. API REST (DRF)

Autenticación JWT (`/api/token/`, `/api/token/refresh/`), permiso por defecto `IsAuthenticated`, paginación 25, `LANGUAGE_CODE='es-co'`, `TIME_ZONE='America/Bogota'`.

**Permisos por rol** (módulo `gestion/permisos.py`):
- `EsAdmin`: solo rol `admin` o superusuario — aplica a `/api/usuarios/` y `/api/parametros/`
- `PermisoPorRol`: `admin` y `gestor` acceso completo; `cliente` solo lectura (métodos seguros) — aplica a eps, clientes, trámites, notificaciones y documentos

| Método | Ruta | Notas |
|---|---|---|
| POST | `/api/token/` | Login JWT (access 8h, refresh 7d) |
| CRUD | `/api/eps/` | Catálogo |
| CRUD | `/api/clientes/` | search: nombres, apellidos, documento, email · filtros: eps, regimen · **valida autorizacion_datos** · registra AuditoriaAcceso en retrieve |
| CRUD | `/api/tramites/` | filtros: tipo, estado, prioridad, cliente, gestor · ordering: fecha_limite, creado_en · serializer anida el detalle según `tipo` (crear trámite + detalle en un solo POST) |
| GET | `/api/tramites/por_vencer/` | fecha_limite ≤ hoy+7 días, estados activos |
| GET | `/api/tramites/tablero/` | `{estado: total}` para dashboard |
| GET | `/api/tramites/reporte/?cliente=&eps=&tipo=&estado=&dias=` | Reporte de próximos eventos: filtra por cliente, EPS, tipo, estado y horizonte en días (default 30, 0 = sin límite; sin filtro de estado excluye cumplidos/cancelados). Devuelve filas ordenadas por fecha con cliente, documento, teléfono, eps, tipo, estado, prioridad, fecha del evento y dias_restantes. La fecha se toma del detalle según tipo, o de fecha_limite si no hay |
| GET | `/api/tramites/calendario/?anio=&mes=` | Eventos del mes: id, tipo, estado, cliente, fecha (según tipo: cita.fecha_hora, examen.fecha_toma, procedimiento.fecha_programada, medicamento.fecha_entrega) y fecha_limite |
| CRUD | `/api/notificaciones/` | filtros: enviada, canal |
| GET | `/api/me/` | Datos del usuario autenticado: id, username, rol, nombre, es_admin |
| CRUD | `/api/usuarios/` | **Solo rol admin.** Gestión de usuarios: crear con contraseña (hasheada con set_password), editar rol/datos, cambiar contraseña opcionalmente en update. DELETE **desactiva** en lugar de eliminar (conserva auditoría). search: username, email, nombres · filtros: rol, is_active |
| CRUD | `/api/parametros/` | **Solo rol admin.** Configuración clave-valor del sistema, registra quién actualizó |
| CRUD | `/api/documentos/` | subida multipart de PDF · filtros: tramite, tipo_documento · el serializer expone `archivo_url` absoluta · valida tipo de trámite permitido |

**Ejemplo POST /api/tramites/:**
```json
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

**Admin de Django completo:** Tramite con inlines de los 4 detalles + documentos PDF + historial readonly; Cliente con filtros y búsqueda.

---

## 6. Notificaciones multicanal

Módulo `gestion/servicios/notificaciones.py` con despachador `despachar(notificacion)`:

| Canal | Proveedor | Detalle |
|---|---|---|
| whatsapp | Twilio | `from_` = TWILIO_WHATSAPP_NUMBER |
| sms | Twilio | `from_` = TWILIO_PHONE_NUMBER |
| llamada | Twilio Voice | TwiML `<Say language="es-MX" loop="2">` (texto a voz) |
| telegram | Bot API | POST `https://api.telegram.org/bot{token}/sendMessage` con chat_id del cliente |
| email | SMTP Django | `send_mail` con asunto "Recordatorio de su trámite de salud" |

**Comando** `python manage.py enviar_notificaciones`:
- Toma notificaciones con `enviada=False`, `programada <= ahora`, `intentos < 3`
- En fallo: incrementa `intentos`, guarda `error`
- Programar con cron cada minuto: `* * * * * cd /app && python manage.py enviar_notificaciones`

**Variables de entorno:**
```
TWILIO_ACCOUNT_SID=
TWILIO_AUTH_TOKEN=
TWILIO_PHONE_NUMBER=+57...
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
TELEGRAM_BOT_TOKEN=
EMAIL_HOST= / EMAIL_PORT= / EMAIL_HOST_USER= / EMAIL_HOST_PASSWORD=
DB_NAME= / DB_USER= / DB_PASSWORD= / DB_HOST=
SECRET_KEY= / DEBUG=False / ALLOWED_HOSTS=
```

`requirements.txt`: Django, djangorestframework, djangorestframework-simplejwt, django-filter, psycopg[binary], gunicorn, python-dotenv, twilio, requests

---

## 7. Frontend

**Diseño:** fondo `#f7f6f3` (arena), texto `#0d2b2b` (tinta), acento `#0f5c5a` (pino) con variante clara `#e3f0ef`, alerta `#b4552d`. Tipografías: Sora (títulos) + Inter (cuerpo), Google Fonts. Definir como tokens `@theme` de Tailwind 4. Interfaz 100% en español, responsiva (sidebar en escritorio, barra inferior en móvil).

**Páginas:**

1. **Login** (`/login`): usuario + contraseña → JWT en localStorage, refresh automático en 401
2. **Tablero** (`/`): 6 tarjetas con conteo por estado (desde `/tramites/tablero/`) + lista "Por vencer (próximos 7 días)"
3. **Clientes** (`/clientes`): búsqueda en vivo, lista, formulario crear/editar con checkbox obligatorio "Autoriza tratamiento de datos (Ley 1581 de 2012)"
4. **Trámites** (`/tramites`): filtros por tipo y estado, formulario dinámico — los campos de detalle cambian según el tipo seleccionado; badge de color por estado. **Para exámenes, medicamentos y procedimientos**: sección "Documentos PDF" con selector de tipo de documento, botón "Adjuntar PDF" (input file accept=application/pdf, validación de extensión, máx. 10 MB, subida con FormData mediante helper `apiUpload`) y lista de adjuntos con enlace para abrirlos. Si el trámite aún no está guardado, mostrar "Guarda el trámite primero para poder adjuntar documentos." 

5. **Calendario** (`/calendario`): vista mensual (lunes a domingo, español) con navegación de mes, punto de color por tipo de evento (cita=pino, examen=azul, medicamento=ámbar, procedimiento=violeta), leyenda, día actual resaltado; al tocar un día muestra la lista de eventos con hora y acceso al trámite. Datos desde `/api/tramites/calendario/`. El formulario de clientes se organiza en tres secciones: "Datos de la cédula", "Datos demográficos y de contacto" y "Afiliación", con selects para todos los campos de choices y date pickers para fechas.

6. **Reportes** (`/reportes`): consulta de clientes con fechas próximas de citas, exámenes, medicamentos y procedimientos. Filtros combinables: cliente, EPS, tipo, estado y horizonte (7/15/30/60 días o todas las fechas futuras). Tabla ordenada por fecha con columna "Faltan" (días restantes, en rojo si ≤3, ámbar si ≤7, "Hoy" si es 0) y botón **Descargar CSV** (separador `;`, BOM UTF-8 para Excel). Datos desde `/api/tramites/reporte/`.

7. **Administración** (`/administracion`) — **visible solo para rol admin** (el login guarda `/api/me/` en localStorage y el Layout agrega el enlace según `es_admin`). Dos pestañas:
   - *Usuarios y roles:* búsqueda, creación y edición de usuarios (login, correo, nombres, rol admin/gestor/cliente, teléfono, contraseña opcional al editar), interruptor Activo/Inactivo con un clic, y leyenda explicando qué puede hacer cada rol
   - *Configuración:* lista editable de parámetros del sistema (clave, descripción, valor) con guardado individual

**Componentes:** `Layout` (sidebar + logout), `EstadoBadge` (color por estado: solicitado gris, autorizado azul, agendado verde-pino, cumplido esmeralda, vencido naranja, cancelado tachado).

**Cliente API** (`src/api.js`): wrapper de fetch que añade `Authorization: Bearer`, reintenta con refresh token en 401 y redirige a /login si expira.

---

## 8. Comandos de ejecución

```bash
# Backend
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver          # http://localhost:8000

# Frontend
cd frontend
npm install
npm run dev                          # http://localhost:5173 (proxy /api → :8000)

# Notificaciones (cron o manual)
python manage.py enviar_notificaciones
```

**Datos semilla:** crear un comando `python manage.py cargar_eps` que inserte las EPS principales que operan en Medellín (p. ej. EPS Sura, Salud Total, Nueva EPS, Coosalud, Savia Salud) — verificar lista vigente.

---

## 9. Docker (producción)

`docker-compose.yml` con 4 servicios:
- `db`: postgres:16 con volumen
- `backend`: gunicorn `crm_eps.wsgi`, depende de db, corre migrate al iniciar
- `cron`: mismo contenedor backend ejecutando `enviar_notificaciones` cada minuto (supercronic o loop con sleep 60)
- `frontend`: build de Vite servido por nginx, con proxy `/api` al backend

---

## 10. Cumplimiento legal (Colombia — no omitir)

Los datos de salud son **datos sensibles** (Ley 1581 de 2012):

1. Autorización expresa del titular antes de registrar datos (campo `autorizacion_datos` validado en API y formulario)
2. Auditoría de accesos (`AuditoriaAcceso`, inmutable desde el admin)
3. HTTPS obligatorio en producción; contraseñas con hash de Django; JWT de vida corta
4. Política de tratamiento de datos publicada y registro de la base de datos en el RNBD ante la SIC
5. Principio de minimización: solo capturar los datos listados en el modelo

---

## 11. Orden de trabajo para Claude Code

1. **Fase 1 — Backend:** estructura Django, modelos, migraciones, admin. Validar: `python manage.py check`
2. **Fase 2 — API:** serializers (con creación anidada de detalle por tipo), viewsets, rutas, JWT. Validar con curl o tests
3. **Fase 3 — Notificaciones:** servicio multicanal + comando + campo intentos/error. Validar: comando corre sin pendientes
4. **Fase 4 — Frontend:** Vite + React + Tailwind 4, las 4 páginas, cliente API. Validar: `npm run build` sin errores
5. **Fase 5 — Docker y semillas:** docker-compose, comando cargar_eps, README final
6. **Fase 6 — Pruebas:** crear superusuario, 2 clientes de prueba, 1 trámite de cada tipo, verificar tablero y por_vencer

Al terminar cada fase, reporta qué se creó y el resultado de la validación.
