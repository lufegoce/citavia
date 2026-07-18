"""
Despachador de notificaciones multicanal.
Canales: WhatsApp, SMS, llamada (Twilio) · Telegram (Bot API) · Email (SMTP de Django).

Configuración por variables de entorno:
  TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN
  TWILIO_PHONE_NUMBER         (SMS y llamadas, formato +57...)
  TWILIO_WHATSAPP_NUMBER      (ej. whatsapp:+14155238886)
  TELEGRAM_BOT_TOKEN          (bot de @BotFather)
  EMAIL_HOST, EMAIL_PORT, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD (settings de Django)
"""
import os
import requests
from django.core.mail import send_mail
from django.utils import timezone


class ErrorEnvio(Exception):
    pass


def _twilio_client():
    try:
        from twilio.rest import Client
    except ImportError:
        raise ErrorEnvio('Instala twilio: pip install twilio')
    sid, token = os.getenv('TWILIO_ACCOUNT_SID'), os.getenv('TWILIO_AUTH_TOKEN')
    if not sid or not token:
        raise ErrorEnvio('Faltan credenciales TWILIO_ACCOUNT_SID / TWILIO_AUTH_TOKEN')
    return Client(sid, token)


def enviar_sms(telefono, mensaje):
    _twilio_client().messages.create(
        to=telefono, from_=os.getenv('TWILIO_PHONE_NUMBER'), body=mensaje)


def enviar_whatsapp(telefono, mensaje):
    _twilio_client().messages.create(
        to=f'whatsapp:{telefono}',
        from_=os.getenv('TWILIO_WHATSAPP_NUMBER'), body=mensaje)


def enviar_llamada(telefono, mensaje):
    """Llamada con texto a voz en español."""
    twiml = f'<Response><Say language="es-MX" loop="2">{mensaje}</Say></Response>'
    _twilio_client().calls.create(
        to=telefono, from_=os.getenv('TWILIO_PHONE_NUMBER'), twiml=twiml)


def enviar_telegram(chat_id, mensaje):
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    if not token:
        raise ErrorEnvio('Falta TELEGRAM_BOT_TOKEN')
    r = requests.post(
        f'https://api.telegram.org/bot{token}/sendMessage',
        json={'chat_id': chat_id, 'text': mensaje}, timeout=15)
    if not r.ok:
        raise ErrorEnvio(f'Telegram: {r.text[:200]}')


def enviar_email(destinatario, mensaje, asunto='Recordatorio de su trámite de salud'):
    enviados = send_mail(asunto, mensaje, None, [destinatario], fail_silently=False)
    if not enviados:
        raise ErrorEnvio('El servidor SMTP no aceptó el mensaje')


def despachar(notificacion):
    """Envía una Notificacion por su canal. Lanza ErrorEnvio si falla."""
    cliente = notificacion.tramite.cliente
    canal, msj = notificacion.canal, notificacion.mensaje
    if canal == 'sms':
        enviar_sms(cliente.telefono, msj)
    elif canal == 'whatsapp':
        enviar_whatsapp(cliente.telefono, msj)
    elif canal == 'llamada':
        enviar_llamada(cliente.telefono, msj)
    elif canal == 'telegram':
        # chat_id del cliente: guárdalo en telefono o extiende Cliente con campo telegram_chat_id
        enviar_telegram(getattr(cliente, 'telegram_chat_id', None) or cliente.telefono, msj)
    elif canal == 'email':
        enviar_email(cliente.email, msj)
    else:
        raise ErrorEnvio(f'Canal desconocido: {canal}')
    notificacion.enviada = True
    notificacion.enviada_en = timezone.now()
    notificacion.error = ''
    notificacion.save()
