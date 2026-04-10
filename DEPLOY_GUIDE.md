# GUIA DEPLOY — Clahe Eventos Bot (100% Real)

## Lo que vas a tener al final
- Bot corriendo 24/7 en internet (Render.com)
- WhatsApp real con numero propio (Twilio)
- Landing page online (Netlify)
- Panel de leads en /admin/leads

---

## PASO 1 — GitHub (5 min)

1. Entra a https://github.com y crea una cuenta gratis
2. Crea un repositorio nuevo: "clahe-eventos-bot" (publico o privado)
3. Subi estos archivos al repo:
   - bot_clahe_eventos.py
   - whatsapp_server.py
   - requirements.txt
   - Procfile

Podes subir los archivos directo desde el boton "Upload files" en GitHub.

---

## PASO 2 — Render.com (10 min)

1. Entra a https://render.com y registrate con tu cuenta de GitHub
2. Click en "New +" → "Web Service"
3. Conecta tu repo "clahe-eventos-bot"
4. Configura:
   - Name: clahe-eventos-bot
   - Runtime: Python 3
   - Build Command: pip install -r requirements.txt
   - Start Command: gunicorn whatsapp_server:app --bind 0.0.0.0:$PORT
   - Plan: Free

5. En "Environment Variables" agrega:
   - ADMIN_TOKEN = (una palabra secreta tuya, ej: mitoken2024)

6. Click "Create Web Service"
7. Espera 3-5 min, te da una URL tipo: https://clahe-eventos-bot.onrender.com

Verificacion: entra a https://clahe-eventos-bot.onrender.com/health — tiene que decir "status: ok"

---

## PASO 3 — Twilio WhatsApp (15 min)

### 3.1 Crear cuenta
1. Entra a https://www.twilio.com/try-twilio
2. Registrate gratis (te dan credito de prueba)
3. En el dashboard copia:
   - Account SID (empieza con AC...)
   - Auth Token

### 3.2 Activar sandbox de WhatsApp
1. En el menu izquierdo: Messaging → Try it out → Send a WhatsApp message
2. Te aparece un numero de Twilio (ej: +1 415 523 8886)
3. Desde tu WhatsApp personal, manda el mensaje que te indica (ej: "join silver-lion")
   → YA PODRAS RECIBIR MENSAJES DEL BOT EN TU WHATSAPP
4. En "Sandbox Configuration" pega tu URL de Render:
   - When a message comes in: https://clahe-eventos-bot.onrender.com/webhook/twilio
   - Method: HTTP POST
5. Click Save

### 3.3 Agregar credenciales a Render
En Render → tu servicio → Environment → agrega:
- TWILIO_ACCOUNT_SID = AC...tu_sid...
- TWILIO_AUTH_TOKEN  = tu_auth_token
- TWILIO_WHATSAPP_NUMBER = whatsapp:+14155238886

El servicio se reinicia automaticamente. Listo.

### 3.4 Probar
Manda "hola" al numero de Twilio por WhatsApp.
El bot te tiene que responder automaticamente.

---

## PASO 4 — Landing Page online (5 min)

1. Entra a https://www.netlify.com y crea cuenta gratis
2. Arrasta el archivo clahe_landing.html a la zona de deploy
3. Netlify te da una URL tipo: https://clahe-eventos.netlify.app
4. (Opcional) En Site settings puedes personalizar el subdominio

---

## PASO 5 — WhatsApp numero propio (cuando quieras escalar)

El sandbox de Twilio solo funciona con numeros que manden el mensaje de activacion.
Para un numero de WhatsApp real sin restricciones:

Opcion A — Twilio de pago:
- Compra un numero en Twilio (~$1 USD/mes)
- Solicita acceso a WhatsApp Business en Twilio Console
- El costo por mensaje es ~$0.005 USD

Opcion B — Meta WhatsApp Business API (gratis hasta 1000 conversaciones/mes):
- Crea una cuenta en https://business.facebook.com
- Agrega tu numero de telefono real
- Configura el webhook a: https://clahe-eventos-bot.onrender.com/webhook/meta
- Agrega a Render: META_VERIFY_TOKEN, META_ACCESS_TOKEN, META_PHONE_NUMBER_ID

---

## PANEL DE LEADS

Una vez deployado, podes ver los leads en:
- https://clahe-eventos-bot.onrender.com/admin/leads?token=TU_ADMIN_TOKEN
- https://clahe-eventos-bot.onrender.com/admin/stats?token=TU_ADMIN_TOKEN
- https://clahe-eventos-bot.onrender.com/admin/export?token=TU_ADMIN_TOKEN

---

## COSTO TOTAL

| Servicio       | Costo        |
|----------------|-------------|
| Render.com     | GRATIS       |
| Netlify        | GRATIS       |
| Twilio sandbox | GRATIS       |
| Twilio numero  | ~$1 USD/mes  |
| Dominio propio | ~$10 USD/ano |

Para comercializar: podes ofrecer este servicio a negocios por $50-200 USD/mes.

---

## ARCHIVOS EN TU CARPETA

- bot_clahe_eventos.py   — Logica del bot
- whatsapp_server.py     — Servidor web
- requirements.txt       — Dependencias Python
- Procfile               — Instrucciones para Render
- clahe_landing.html     — Landing page (subir a Netlify)
- .env.example           — Variables de entorno de ejemplo
