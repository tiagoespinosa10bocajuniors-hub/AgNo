"""
Bot de Ventas - Clahe Eventos
Nucleo de logica de conversacion para todas las plataformas.
"""

import json
from datetime import datetime

CONFIG = {
    "empresa": "Clahe Eventos",
    "telefono": "+54 9 11 XXXX-XXXX",
    "email": "info@clahe-eventos.com",
    "instagram": "@clahe.eventos",
    "horario": "Lun-Vie 9 a 18 hs | Sab 9 a 14 hs",
    "moneda": "$",
}

TARIFAS = {
    "corporativo": {
        "nombre": "Eventos Corporativos",
        "desde": "150.000",
        "incluye": ["Coordinacion completa", "Decoracion tematica", "Sonido e iluminacion", "Fotografo (opcional)"],
    },
    "boda": {
        "nombre": "Bodas y 15 Anos",
        "desde": "500.000",
        "incluye": ["Planner dedicado", "Decoracion floral", "Coordinacion de proveedores", "Animacion y DJ"],
    },
    "fiesta": {
        "nombre": "Fiestas y Cumpleanos",
        "desde": "80.000",
        "incluye": ["Decoracion tematica", "Animador/a (opcional)", "Mesa dulce", "Globologia"],
    },
    "show": {
        "nombre": "Shows y Entretenimiento",
        "desde": "60.000",
        "incluye": ["Gestion de artistas", "Sonido e iluminacion", "Coordinacion en el evento"],
    },
}

# ------- helpers -------

def _contiene(texto, palabras):
    return any(p in texto for p in palabras)

def _es_frase_humano(texto):
    frases = ["hablar con alguien", "hablar con una persona", "hablar con un humano",
              "quiero llamar", "me llamen", "llamame", "pasame con", "quiero hablar con"]
    palabras_exactas = {"humano", "asesor", "vendedor"}
    if _contiene(texto, frases):
        return True
    return bool(palabras_exactas & set(texto.split()))

def _detectar_tipo(texto):
    if _contiene(texto, ["corporativo", "empresa", "conferencia", "teambuilding", "trabajo", "negocio"]):
        return "corporativo"
    if _contiene(texto, ["boda", "casamiento", "matrimonio", "quinceañera", "quinceanera", "quince"]) \
       or "15" in texto.split():
        return "boda"
    if _contiene(texto, ["fiesta", "cumpleaños", "cumpleanos", "cumple", "sorpresa", "infantil"]):
        return "fiesta"
    if _contiene(texto, ["show", "artista", "banda", "musica", "dj", "mago", "humor", "animacion"]):
        return "show"
    return None

def _detectar_faq(texto):
    if _contiene(texto, ["pago", "pagar", "cuotas", "transferencia", "efectivo", "tarjeta"]):
        return "pago"
    if _contiene(texto, ["cuando", "anticipacion", "antelacion", "reservar", "adelante"]):
        return "anticip"
    if _contiene(texto, ["donde", "zona", "viajan", "ciudad", "provincia"]):
        return "zona"
    if _contiene(texto, ["presupuesto", "precio", "costo", "cuanto sale", "valor"]):
        return "precio"
    return None

# ------- mensajes -------

def MSG_BIENVENIDA():
    return (
        "Hola! Bienvenido/a a {empresa}!\n\n"
        "Somos especialistas en hacer realidad tus eventos mas especiales.\n\n"
        "En que te puedo ayudar?\n\n"
        "1 - Ver servicios y precios\n"
        "2 - Pedir cotizacion personalizada\n"
        "3 - Agendar consulta gratuita\n"
        "4 - Preguntas frecuentes\n"
        "5 - Hablar con un asesor\n\n"
        "Respondé con el numero o escribi tu consulta."
    ).format(empresa=CONFIG["empresa"])

def MSG_SERVICIOS():
    lines = ["Nuestros Servicios - {empresa}\n".format(empresa=CONFIG["empresa"])]
    for tipo, info in TARIFAS.items():
        inc = " | ".join(info["incluye"])
        lines.append(
            "{nombre} - desde {m}{desde}\n"
            "Incluye: {inc}\n".format(
                nombre=info["nombre"], m=CONFIG["moneda"],
                desde=info["desde"], inc=inc
            )
        )
    lines.append("Tel: {tel} | Instagram: {ig}".format(tel=CONFIG["telefono"], ig=CONFIG["instagram"]))
    return "\n".join(lines)

def MSG_FAQ(clave):
    r = {
        "pago": (
            "Formas de pago:\n"
            "- Transferencia / Alias\n- Efectivo\n- Tarjeta\n- Mercado Pago\n\n"
            "Pedimos 30% de sena para reservar, resto 7 dias antes."
        ),
        "anticip": (
            "Cuando reservar:\n"
            "- Bodas/15 anos: 3-6 meses antes\n"
            "- Corporativos: 1-3 meses\n"
            "- Fiestas: 2-4 semanas\n"
            "- Shows: variable"
        ),
        "zona": "Trabajamos en Buenos Aires y alrededores. Viajamos al interior del pais (consultar costos).",
        "precio": "Los precios varian segun evento e invitados. Escribe 'cotizar' para un presupuesto personalizado.",
    }
    return r.get(clave, "")

def MSG_COTIZACION(datos):
    tipo = datos.get("tipo_evento", "fiesta")
    info = TARIFAS.get(tipo, TARIFAS["fiesta"])
    return (
        "COTIZACION ESTIMADA - {empresa}\n"
        "----------------------------------\n"
        "Cliente:   {nombre}\n"
        "Servicio:  {srv}\n"
        "Fecha:     {fecha}\n"
        "Invitados: {inv}\n"
        "----------------------------------\n"
        "PRECIO ESTIMADO DESDE: {m}{desde}\n\n"
        "(*) Precio orientativo. El final depende de servicios, ubicacion y disponibilidad.\n\n"
        "Un asesor te contactara en las proximas 24-48 hs habiles.\n\n"
        "Contacto directo:\n"
        "- WhatsApp: {tel}\n"
        "- Email: {email}\n"
        "- Instagram: {ig}\n\n"
        "Gracias por confiar en {empresa}!"
    ).format(
        empresa=CONFIG["empresa"],
        nombre=datos.get("nombre", ""),
        srv=info["nombre"],
        fecha=datos.get("fecha", "N/D"),
        inv=datos.get("invitados", "N/D"),
        m=CONFIG["moneda"],
        desde=info["desde"],
        tel=CONFIG["telefono"],
        email=CONFIG["email"],
        ig=CONFIG["instagram"],
    )

def MSG_HUMANO():
    return (
        "Te conecto con nuestro equipo!\n\n"
        "WhatsApp: {tel}\n"
        "Email: {email}\n"
        "Instagram: {ig}\n"
        "Horario: {h}\n\n"
        "En que mas puedo ayudarte?"
    ).format(
        tel=CONFIG["telefono"], email=CONFIG["email"],
        ig=CONFIG["instagram"], h=CONFIG["horario"]
    )

# ------- bot -------

class ClaheChatBot:

    def __init__(self):
        self._sesiones = {}

    def _sesion(self, sid):
        if sid not in self._sesiones:
            self._sesiones[sid] = {
                "estado": "inicio",
                "datos": {},
                "historia": [],
                "ts": datetime.now().isoformat(),
            }
        return self._sesiones[sid]

    def procesar_mensaje(self, session_id, mensaje):
        ses = self._sesion(session_id)
        msg = mensaje.strip()
        lower = msg.lower()
        ses["historia"].append({"rol": "usuario", "msg": msg})

        st = ses["estado"]
        dt = ses["datos"]
        resp = ""

        # Detectar humano en cualquier estado
        if _es_frase_humano(lower):
            resp = MSG_HUMANO()
            ses["estado"] = "menu"

        elif st == "inicio":
            resp = MSG_BIENVENIDA()
            ses["estado"] = "menu"

        elif st == "menu":
            faq = _detectar_faq(lower)
            tipo = _detectar_tipo(lower)
            if lower in ("1", "servicios", "precios", "ver servicios"):
                resp = MSG_SERVICIOS()
            elif lower in ("2", "cotizar", "cotizacion", "presupuesto") or faq == "precio":
                resp = "Perfecto! Armemos tu cotizacion.\n\nCual es tu nombre?"
                ses["estado"] = "nombre"
                ses["datos"] = {}
            elif lower in ("3", "consulta", "agendar", "reunion"):
                resp = "Consulta Gratuita con {e}\n\nCual es tu nombre?".format(e=CONFIG["empresa"])
                ses["estado"] = "nombre"
                ses["datos"] = {"modo": "consulta"}
            elif lower in ("4", "5", "faq", "preguntas", "dudas"):
                resp = (
                    "Preguntas frecuentes:\n"
                    "- pago: formas de pago\n"
                    "- anticipacion: cuando reservar\n"
                    "- zona: cobertura\n"
                    "- precio: info de costos\n\n"
                    "O escribi tu pregunta."
                )
                ses["estado"] = "faq"
            elif faq:
                r = MSG_FAQ(faq)
                resp = r + "\n\n¿Necesitas algo mas? Escribe 'cotizar' o 'consulta'." if r else MSG_BIENVENIDA()
            elif tipo:
                dt["tipo_evento"] = tipo
                info = TARIFAS[tipo]
                resp = (
                    "{n}: es una de nuestras especialidades!\n\n"
                    "Desde {m}{d}\n\n"
                    "Queres una cotizacion? Escribi 'si'."
                ).format(n=info["nombre"], m=CONFIG["moneda"], d=info["desde"])
            elif lower in ("si", "si", "dale", "ok") and dt.get("tipo_evento"):
                resp = "Genial! Cual es tu nombre?"
                ses["estado"] = "nombre"
            else:
                resp = MSG_BIENVENIDA()

        elif st == "faq":
            faq = _detectar_faq(lower)
            if faq:
                resp = MSG_FAQ(faq) + "\n\nEscribe 'menu' para volver al inicio."
            elif lower in ("menu", "inicio", "volver"):
                resp = MSG_BIENVENIDA()
                ses["estado"] = "menu"
            else:
                resp = "No encontre respuesta. Proba con: pago | anticipacion | zona | precio"

        elif st == "nombre":
            if len(msg) >= 2:
                dt["nombre"] = msg.title()
                if dt.get("modo") == "consulta":
                    resp = "Encantado/a, {n}! En que fecha aproximada queres el evento?".format(n=dt["nombre"])
                    ses["estado"] = "fecha"
                else:
                    resp = (
                        "Encantado/a, {n}!\n\n"
                        "Que tipo de evento estas planeando?\n\n"
                        "1 - Evento Corporativo\n"
                        "2 - Boda o 15 Anos\n"
                        "3 - Fiesta / Cumpleanos\n"
                        "4 - Show / Entretenimiento"
                    ).format(n=dt["nombre"])
                    ses["estado"] = "tipo"
            else:
                resp = "Por favor, escribi tu nombre."

        elif st == "tipo":
            mapa = {"1": "corporativo", "2": "boda", "3": "fiesta", "4": "show"}
            tipo = mapa.get(lower) or _detectar_tipo(lower)
            if tipo:
                dt["tipo_evento"] = tipo
                resp = "{n}: excelente eleccion!\n\nEn que fecha lo tenes en mente? (Ej: 'Diciembre 2025')".format(
                    n=TARIFAS[tipo]["nombre"]
                )
                ses["estado"] = "fecha"
            else:
                resp = "Por favor elegí: 1-Corporativo, 2-Boda, 3-Fiesta, 4-Show"

        elif st == "fecha":
            if len(msg) >= 3:
                dt["fecha"] = msg
                if dt.get("modo") == "consulta":
                    resp = "Anotado: {f}\n\nCual es el mejor numero para contactarte?".format(f=msg)
                    ses["estado"] = "contacto"
                else:
                    resp = "Perfecto, anotamos {f}.\n\nCuantos invitados aproximadamente tendrias?".format(f=msg)
                    ses["estado"] = "invitados"
            else:
                resp = "Por favor indica una fecha o mes aproximado."

        elif st == "invitados":
            dt["invitados"] = msg
            resp = "{n} anotado!\n\nTenes un presupuesto estimado? (Podes decir 'no se')".format(n=msg)
            ses["estado"] = "presupuesto"

        elif st == "presupuesto":
            dt["presupuesto"] = msg
            resp = "A que WhatsApp o email te enviamos la cotizacion?"
            ses["estado"] = "contacto"

        elif st == "contacto":
            dt["contacto"] = msg
            if dt.get("modo") == "consulta":
                resp = (
                    "Consulta registrada!\n\n"
                    "Nombre: {n}\nFecha: {f}\nContacto: {c}\n\n"
                    "Un asesor te contacta en 24-48 hs habiles.\n"
                    "Gracias por elegir {e}!"
                ).format(n=dt.get("nombre",""), f=dt.get("fecha",""), c=msg, e=CONFIG["empresa"])
            else:
                resp = MSG_COTIZACION(dt)
            ses["estado"] = "fin"

        elif st == "fin":
            if lower in ("menu", "inicio", "volver", "si"):
                resp = MSG_BIENVENIDA()
                ses["datos"] = {}
                ses["estado"] = "menu"
            else:
                resp = "Todo registrado! Escribe 'menu' para volver.\nContacto directo: {tel}".format(tel=CONFIG["telefono"])

        else:
            resp = MSG_BIENVENIDA()
            ses["estado"] = "menu"

        ses["historia"].append({"rol": "bot", "msg": resp})
        return {"texto": resp, "estado": ses["estado"], "datos_capturados": dict(dt)}

    def obtener_leads(self):
        return [
            {"session_id": sid, "ts": s["ts"], **s["datos"]}
            for sid, s in self._sesiones.items()
            if s["datos"].get("contacto")
        ]

    def exportar_leads_json(self, archivo="leads_clahe.json"):
        leads = self.obtener_leads()
        with open(archivo, "w", encoding="utf-8") as f:
            json.dump(leads, f, ensure_ascii=False, indent=2)
        print("Leads exportados: {n} -> {a}".format(n=len(leads), a=archivo))
        return leads


if __name__ == "__main__":
    print("BOT DEMO - Clahe Eventos (Ctrl+C para salir)")
    bot = ClaheChatBot()
    sid = "demo"
    r = bot.procesar_mensaje(sid, "hola")
    print("\nBOT:", r["texto"], "\n")
    while True:
        try:
            u = input("VOS: ").strip()
            if not u:
                continue
            r = bot.procesar_mensaje(sid, u)
            print("\nBOT:", r["texto"], "\n")
        except KeyboardInterrupt:
            print("\nHasta luego!")
            bot.exportar_leads_json()
            break
