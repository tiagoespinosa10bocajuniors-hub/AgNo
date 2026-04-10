"""
Servidor WhatsApp — Clahe Eventos
Integracion Twilio + Meta WhatsApp Business API
Deploy en Render.com
"""

import os
import json
from datetime import datetime
from flask import Flask, request, Response, jsonify
from bot_clahe_eventos import ClaheChatBot

# Config desde variables de entorno
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN  = os.getenv("TWILIO_AUTH_TOKEN", "")
TWILIO_WA_NUMBER   = os.getenv("TWILIO_WHATSAPP_NUMBER", "whatsapp:+14155238886")
META_VERIFY_TOKEN  = os.getenv("META_VERIFY_TOKEN", "clahe_verify_2024")
META_ACCESS_TOKEN  = os.getenv("META_ACCESS_TOKEN", "")
META_PHONE_ID      = os.getenv("META_PHONE_NUMBER_ID", "")
ADMIN_TOKEN        = os.getenv("ADMIN_TOKEN", "admin123")

app = Flask(__name__)
bot = ClaheChatBot()


# TWILIO — WhatsApp
@app.route("/webhook/twilio", methods=["POST"])
def twilio_webhook():
    try:
        from twilio.twiml.messaging_response import MessagingResponse
    except ImportError:
        return "twilio not installed", 500

    incoming   = request.form.get("Body", "").strip()
    sender     = request.form.get("From", "")
    session_id = sender.replace("whatsapp:", "")

    print(f"[TWILIO] {sender}: {incoming}")
    resultado = bot.procesar_mensaje(session_id, incoming)
    texto = resultado.get("texto", "Error procesando mensaje.")

    resp = MessagingResponse()
    resp.message(texto)
    return Response(str(resp), mimetype="text/xml")


# META — Verificacion
@app.route("/webhook/meta", methods=["GET"])
def meta_verify():
    mode      = request.args.get("hub.mode")
    token     = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if mode == "subscribe" and token == META_VERIFY_TOKEN:
        print("[META] Webhook verificado OK")
        return challenge, 200
    return "Forbidden", 403


# META — Recibir mensajes
@app.route("/webhook/meta", methods=["POST"])
def meta_webhook():
    data = request.get_json(silent=True) or {}
    try:
        msg    = data["entry"][0]["changes"][0]["value"]["messages"][0]
        texto  = msg["text"]["body"]
        sender = msg["from"]
    except (KeyError, IndexError, TypeError):
        return jsonify({"status": "no_message"}), 200

    print(f"[META] {sender}: {texto}")
    resultado = bot.procesar_mensaje(sender, texto)
    _meta_send(sender, resultado.get("texto", ""))
    return jsonify({"status": "ok"}), 200


def _meta_send(to, text):
    if not META_ACCESS_TOKEN or not META_PHONE_ID:
        print("[META] Sin credenciales")
        return
    import requests as req
    url = f"https://graph.facebook.com/v19.0/{META_PHONE_ID}/messages"
    r = req.post(url,
        headers={"Authorization": f"Bearer {META_ACCESS_TOKEN}", "Content-Type": "application/json"},
        json={"messaging_product": "whatsapp", "to": to, "type": "text", "text": {"body": text}},
        timeout=10)
    print(f"[META] {r.status_code}")


# ADMIN
def _check_admin():
    token = request.headers.get("X-Admin-Token") or request.args.get("token")
    return token == ADMIN_TOKEN

@app.route("/admin/leads")
def admin_leads():
    if not _check_admin(): return jsonify({"error": "Unauthorized"}), 401
    leads = bot.obtener_leads()
    return jsonify({"total": len(leads), "leads": leads})

@app.route("/admin/export")
def admin_export():
    if not _check_admin(): return jsonify({"error": "Unauthorized"}), 401
    leads = bot.obtener_leads()
    filename = f"leads_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    return Response(
        json.dumps(leads, ensure_ascii=False, indent=2),
        mimetype="application/json",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@app.route("/admin/stats")
def admin_stats():
    if not _check_admin(): return jsonify({"error": "Unauthorized"}), 401
    leads = bot.obtener_leads()
    tipos = {}
    for l in leads:
        t = l.get("tipo_evento", "desconocido")
        tipos[t] = tipos.get(t, 0) + 1
    return jsonify({"total_leads": len(leads), "por_tipo": tipos, "uptime": "online"})


# HEALTH CHECK
@app.route("/")
@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "servicio": "Clahe Eventos Bot",
        "version": "2.0",
        "endpoints": {
            "twilio":  "POST /webhook/twilio",
            "meta":    "POST /webhook/meta",
            "leads":   "GET  /admin/leads?token=TU_TOKEN",
            "export":  "GET  /admin/export?token=TU_TOKEN",
            "stats":   "GET  /admin/stats?token=TU_TOKEN",
        }
    })


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    print(f"Servidor Clahe Eventos en puerto {port}")
    app.run(host="0.0.0.0", port=port, debug=False)
