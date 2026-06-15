from flask import Flask, render_template, request, session, redirect, make_response               #IMPORTAMOS FLASK
from preguntas import PREGUNTAS, PUNTUACION_MAXIMA, UMBRAL_VERDE, UMBRAL_AMARILLO  #IMPORTAMOS LAS PREGUNTAS Y LAS PUNTUACIONES CON LAS QUE TRABAJAMOS

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from io import BytesIO
from datetime import datetime

# CREAMOS LA APLICACIÓN Y LE DIREMOS EN QUÉ CARPETA ESTAMOS TRABAJANDO 

app = Flask(__name__)
app.secret_key = "semaforo_dossier_2026" #CONTRASEÑA QUE VAMOS A PONER DE FORMA INTERNA

#************************************************************

@app.route("/") #ESTA FUNCIÓN LE DICE A FLASK QUE CUANDO EL CIUDADANO ENTRE EN LA DIRECCIÓN PRINCIPAL DE LA APP SE EJECUTE LA FUNCIÓN INICIO
def inicio():
   
   session.pop('nivel', None) # Se limpia el nivel de riesgo al volver al inicio para que no aparezca en el dossier si no se ha pasado por semáforo
   return render_template("inicio.html") #BUSCA EN LA CARPETA TEMPLATES EL ARCHIVO HTML INICIO Y LO PONDRÁ EN EL NAVEGADOR

#********************************************************************************************************************

@app.route("/iniciar")                               # al pulsar el botón iniciar cuestionario, en navegador irá a la dirección iniciar y flask ejecutará la función
def iniciar():                                       # definimos la función iniciar
    session["puntuacion"] = 0                        # session será una memoria temporal de la app, creamos una puntuación para cada sesión y lo iniciamos a cero
    session["pregunta_actual"] = 1                   # creamos una variable para saber en qué pregunta estamos y la iniciamos en la primera pregunta
    session["senales"] = []                          # aquí guardamos las respuestas de sí o no estoy seguro
    return render_template("cuestionario.html",      # devolvemos la página del cuestionario y mandamos los datos
                           pregunta=PREGUNTAS[0],    # la pregunta 0 es la primera porque las listas en python empiezan en cero
                           total=len(PREGUNTAS))     # número total de preguntas (recorrido de las preguntas)

#**********************************************************************************************************
# PARTE CENTRAL DEL ALGORITMO - VAMOS A PROCESAR LAS RESPUESTAS DADAS POR EL USUARIO

@app.route("/responder", methods=["POST"])                    # POST es un método privado que es más seguro para enviar datos, o sea las respuestas
def responder():                                              # función responder - definimos
    respuesta = request.form["respuesta"]                           # Flask abrirá el sobre de POST y extraerá la respuesta según lo pulsado por el ciudadano
    numero = session["pregunta_actual"]                             # indicamos el número de la pregunta en el que vamos
    pregunta = PREGUNTAS[numero - 1]                                # recorremos las preguntas

    # Sumamos los puntos según la respuesta dada
    if respuesta == "si":
        session["puntuacion"] += pregunta["valor_si"]
        session["senales"].append(pregunta["texto"])
    elif respuesta == "nose":
        session["puntuacion"] += pregunta["valor_nose"]
        session["senales"].append(pregunta["texto"])

    # Avanzamos a la siguiente pregunta
    session["pregunta_actual"] += 1

    # ¿Quedan más preguntas?    ----- Si quedan seguimos con la siguiente, si no quedan devuelve el resultado al fondo con redirect
    if session["pregunta_actual"] <= len(PREGUNTAS):
        siguiente = PREGUNTAS[session["pregunta_actual"] - 1]
        return render_template("cuestionario.html",
                               pregunta=siguiente,
                               total=len(PREGUNTAS))
    else:
        return redirect("/resultado")
    
# ************************************************************************************************************
# ahora SE CREA LA FUNCIÓN QUE VA A DEVOLVER EL RESULTADO DEL ALGORITMO 

@app.route("/resultado")
def resultado():
    puntuacion = session["puntuacion"]                                      # Aquí se recupera la puntuación final acumulada en el cuestionario
    senales = session["senales"]                                            # Recupera la lista de señales con las que advertiremos al usuario

    # Calcula el nivel de riesgo según la puntuación y le da el consejo que se ha decidido según dicha puntuación
    if puntuacion < UMBRAL_VERDE:
        nivel = "verde"
        titulo = "Riesgo bajo"
        mensaje = "No se han detectado señales claras de fraude. \
Aun así, mantenga la precaución y verifique siempre \
por canales oficiales."
    elif puntuacion < UMBRAL_AMARILLO:
        nivel = "amarillo"
        titulo = "Riesgo medio"
        mensaje = "Se han detectado algunas señales de alerta. \
Le recomendamos que no actúe precipitadamente y consulte \
con su entidad bancaria por el número oficial."
    else:
        nivel = "rojo"
        titulo = "Riesgo alto"
        mensaje = "Se han detectado señales claras de posible fraude. \
No realice ninguna transferencia ni facilite datos. \
Cuelgue y contacte con su banco por el número oficial."

    session["nivel"] = nivel  #Esto es el nivel de riesgo que luego cogerá el dossier

    return render_template("resultado.html",                                # AQUÍ EN LA PÁGINA DE RESULTADO, SE MANDARÁ CINCO DATOS QUE USARÁ EN HTML
                           puntuacion=puntuacion,
                           nivel=nivel,
                           titulo=titulo,
                           mensaje=mensaje,
                           senales=senales)





from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from io import BytesIO
from flask import make_response
from datetime import datetime

@app.route("/dossier")
def dossier():
    # Recupera el nivel de riesgo del semáforo si viene de él
    # session.get devuelve None si no existe ese dato en la sesión
    nivel = session.get("nivel", None)
    return render_template("dossier.html", nivel=nivel)


@app.route("/generar_dossier", methods=["POST"])
def generar_dossier():
    # Recoge todos los datos del formulario
    # request.form.get abre el sobre POST y saca cada dato
    # El segundo parámetro es el valor por defecto si el campo está vacío
    nombre           = request.form.get("nombre", "No especificado")
    dni              = request.form.get("dni", "No especificado")
    telefono_victima = request.form.get("telefono_victima", "No especificado")
    email_victima    = request.form.get("email_victima", "No especificado")
    fecha            = request.form.get("fecha", "No especificada")
    tipo_fraude      = request.form.get("tipo_fraude", "No especificado")
    canal            = request.form.get("canal", "No especificado")
    importe          = request.form.get("importe", "No especificado")
    entidad          = request.form.get("entidad", "No especificada")
    telefono         = request.form.get("telefono_atacante", "No especificado")
    email_atacante   = request.form.get("email_atacante", "No especificado")
    web              = request.form.get("web_atacante", "No especificada")
    descripcion      = request.form.get("descripcion", "No especificada")
    nivel            = session.get("nivel", "No evaluado")

    # Creamos el PDF en memoria con ReportLab
    # BytesIO es como un archivo temporal en la RAM del ordenador
    # sin necesidad de guardarlo en el disco duro
    buffer = BytesIO()

    # Creamos el documento PDF en formato A4
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )

    # Cargamos los estilos predefinidos de ReportLab
    estilos = getSampleStyleSheet()

    # Creamos estilos personalizados para nuestro dossier
    estilo_titulo = ParagraphStyle(
        'Titulo',
        parent=estilos['Title'],
        fontSize=16,
        textColor=colors.HexColor('#0D1B2A'),
        spaceAfter=6
    )
    estilo_subtitulo = ParagraphStyle(
        'Subtitulo',
        parent=estilos['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#CC2222'),
        spaceBefore=12,
        spaceAfter=4
    )
    estilo_normal = ParagraphStyle(
        'Normal2',
        parent=estilos['Normal'],
        fontSize=10,
        spaceAfter=4
    )
    estilo_pie = ParagraphStyle(
        'Pie',
        parent=estilos['Normal'],
        fontSize=8,
        textColor=colors.grey,
        spaceAfter=4
    )

    # Lista de elementos que compondrán el PDF
    # ReportLab construye el PDF añadiendo elementos a esta lista
    # como si fuera un documento de Word por código
    elementos = []

    # CABECERA DEL DOCUMENTO
    elementos.append(Paragraph(
        "DOSSIER DE INCIDENTE POR FRAUDE TELEMATICO",
        estilo_titulo
    ))
    elementos.append(Paragraph(
        f"Documento generado el {datetime.now().strftime('%d/%m/%Y a las %H:%M')}",
        estilo_pie
    ))
    elementos.append(Spacer(1, 0.4*cm))

    # Línea separadora usando una tabla de una sola fila
    linea = Table([['']],colWidths=[17*cm], rowHeights=[0.05*cm])
    linea.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#0D1B2A')),
    ]))
    elementos.append(linea)
    elementos.append(Spacer(1, 0.4*cm))

    # NIVEL DE RIESGO PREVIO
    # Solo aparece si el ciudadano pasó antes por el semáforo
    if nivel != "No evaluado":
        color_nivel = '#CC2222' if nivel == 'rojo' else '#B8960C' if nivel == 'amarillo' else '#1A7A2A'
        texto_nivel = 'ALTO' if nivel == 'rojo' else 'MEDIO' if nivel == 'amarillo' else 'BAJO'
        estilo_nivel = ParagraphStyle(
            'Nivel',
            parent=estilos['Normal'],
            fontSize=10,
            textColor=colors.HexColor(color_nivel),
            spaceAfter=8
        )
        elementos.append(Paragraph(
            f"Nivel de riesgo detectado previamente por la herramienta: {texto_nivel}",
            estilo_nivel
        ))

    # SECCIÓN 0: Datos del denunciante
    elementos.append(Paragraph("0. Datos del denunciante", estilo_subtitulo))
    datos_denunciante = [
        ['Nombre y apellidos:', nombre],
        ['DNI / NIE:', dni],
        ['Telefono de contacto:', telefono_victima],
        ['Email de contacto:', email_victima],
    ]
    tabla0 = Table(datos_denunciante, colWidths=[5*cm, 12*cm])
    tabla0.setStyle(TableStyle([
        ('FONTNAME',       (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTSIZE',       (0,0), (-1,-1), 10),
        ('TEXTCOLOR',      (0,0), (0,-1), colors.HexColor('#333333')),
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [colors.HexColor('#F5F5F5'), colors.white]),
        ('GRID',           (0,0), (-1,-1), 0.5, colors.HexColor('#DDDDDD')),
        ('PADDING',        (0,0), (-1,-1), 6),
    ]))
    elementos.append(tabla0)

    # SECCIÓN 1: Datos básicos del incidente
    elementos.append(Paragraph("1. Datos basicos del incidente", estilo_subtitulo))
    datos_basicos = [
        ['Fecha del incidente:', fecha],
        ['Tipo de fraude:', tipo_fraude],
        ['Canal de comunicacion:', canal],
    ]
    tabla1 = Table(datos_basicos, colWidths=[5*cm, 12*cm])
    tabla1.setStyle(TableStyle([
        ('FONTNAME',       (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTSIZE',       (0,0), (-1,-1), 10),
        ('TEXTCOLOR',      (0,0), (0,-1), colors.HexColor('#333333')),
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [colors.HexColor('#F5F5F5'), colors.white]),
        ('GRID',           (0,0), (-1,-1), 0.5, colors.HexColor('#DDDDDD')),
        ('PADDING',        (0,0), (-1,-1), 6),
    ]))
    elementos.append(tabla1)

    # SECCIÓN 2: Datos económicos
    elementos.append(Paragraph("2. Datos economicos", estilo_subtitulo))
    datos_economicos = [
        ['Importe afectado:', importe],
        ['Entidad bancaria:', entidad],
    ]
    tabla2 = Table(datos_economicos, colWidths=[5*cm, 12*cm])
    tabla2.setStyle(TableStyle([
        ('FONTNAME',       (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTSIZE',       (0,0), (-1,-1), 10),
        ('TEXTCOLOR',      (0,0), (0,-1), colors.HexColor('#333333')),
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [colors.HexColor('#F5F5F5'), colors.white]),
        ('GRID',           (0,0), (-1,-1), 0.5, colors.HexColor('#DDDDDD')),
        ('PADDING',        (0,0), (-1,-1), 6),
    ]))
    elementos.append(tabla2)

    # SECCIÓN 3: Datos del atacante
    elementos.append(Paragraph("3. Datos del atacante", estilo_subtitulo))
    datos_atacante = [
        ['Telefono:', telefono],
        ['Email:', email_atacante],
        ['Web / Aplicacion:', web],
    ]
    tabla3 = Table(datos_atacante, colWidths=[5*cm, 12*cm])
    tabla3.setStyle(TableStyle([
        ('FONTNAME',       (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTSIZE',       (0,0), (-1,-1), 10),
        ('TEXTCOLOR',      (0,0), (0,-1), colors.HexColor('#333333')),
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [colors.HexColor('#F5F5F5'), colors.white]),
        ('GRID',           (0,0), (-1,-1), 0.5, colors.HexColor('#DDDDDD')),
        ('PADDING',        (0,0), (-1,-1), 6),
    ]))
    elementos.append(tabla3)

    # SECCIÓN 4: Descripción del fraude
    elementos.append(Paragraph("4. Descripcion del fraude", estilo_subtitulo))
    elementos.append(Paragraph(descripcion, estilo_normal))
    elementos.append(Spacer(1, 0.5*cm))

    # PIE DEL DOCUMENTO
    elementos.append(linea)
    elementos.append(Spacer(1, 0.3*cm))
    elementos.append(Paragraph(
        "Este documento ha sido generado por la herramienta Semaforo - Generador de Dossier, "
        "desarrollada como Trabajo de Fin de Estudios del Grado en Ingenieria Informatica (UNIR). "
        "Para interponer una denuncia online acceda a: telematica.guardiacivil.es",
        estilo_pie
    ))

    # Construcción del PDF con todos los elementos de la lista
    doc.build(elementos)

# se guarda el PDF en la sesión temporalmente
# Guarda los datos en la sesión para regenerar el PDF al descargar
    # Solo se guarda texto, nunca el PDF, cumpliendo el RGPD
    session['datos_dossier'] = {
        'nombre':           nombre,
        'dni':              dni,
        'telefono_victima': telefono_victima,
        'email_victima':    email_victima,
        'fecha':            fecha,
        'tipo_fraude':      tipo_fraude,
        'canal':            canal,
        'importe':          importe,
        'entidad':          entidad,
        'telefono_atacante':telefono,
        'email_atacante':   email_atacante,
        'web_atacante':     web,
        'descripcion':      descripcion,
        'nivel':            nivel,
    }

    return redirect('/confirmacion')

@app.route("/confirmacion")
def confirmacion():
    # Recupera el resumen de los datos del dossier guardado en la sesión
    resumen = session.get('datos_dossier', {})
    nivel = session.get('nivel', None)
    return render_template('confirmacion.html',
                           resumen=resumen,
                           nivel=nivel)


@app.route("/descargar_pdf")
@app.route("/descargar_pdf")
def descargar_pdf():
    # Recupera los datos del formulario guardados en la sesión
    datos = session.get('datos_dossier', None)
    if not datos:
        return redirect('/dossier')

    # Vuelve a generar el PDF en memoria con los datos guardados
    # exactamente igual que en generar_dossier pero sin guardar nada
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm
    )
    estilos = getSampleStyleSheet()
    estilo_titulo = ParagraphStyle('Titulo', parent=estilos['Title'],
        fontSize=16, textColor=colors.HexColor('#0D1B2A'), spaceAfter=6)
    estilo_subtitulo = ParagraphStyle('Subtitulo', parent=estilos['Heading2'],
        fontSize=12, textColor=colors.HexColor('#CC2222'),
        spaceBefore=12, spaceAfter=4)
    estilo_normal = ParagraphStyle('Normal2', parent=estilos['Normal'],
        fontSize=10, spaceAfter=4)
    estilo_pie = ParagraphStyle('Pie', parent=estilos['Normal'],
        fontSize=8, textColor=colors.grey, spaceAfter=4)

    elementos = []
    elementos.append(Paragraph("DOSSIER DE INCIDENTE POR FRAUDE TELEMATICO", estilo_titulo))
    elementos.append(Paragraph(
        f"Documento generado el {datetime.now().strftime('%d/%m/%Y a las %H:%M')}",
        estilo_pie))
    elementos.append(Spacer(1, 0.4*cm))

    linea = Table([['']],colWidths=[17*cm], rowHeights=[0.05*cm])
    linea.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#0D1B2A'))]))
    elementos.append(linea)
    elementos.append(Spacer(1, 0.4*cm))

    nivel = datos.get('nivel', 'No evaluado')
    if nivel != "No evaluado":
        color_nivel = '#CC2222' if nivel=='rojo' else '#B8960C' if nivel=='amarillo' else '#1A7A2A'
        texto_nivel = 'ALTO' if nivel=='rojo' else 'MEDIO' if nivel=='amarillo' else 'BAJO'
        estilo_nivel = ParagraphStyle('Nivel', parent=estilos['Normal'],
            fontSize=10, textColor=colors.HexColor(color_nivel), spaceAfter=8)
        elementos.append(Paragraph(
            f"Nivel de riesgo detectado previamente por la herramienta: {texto_nivel}",
            estilo_nivel))

    def tabla_datos(filas):
        t = Table(filas, colWidths=[5*cm, 12*cm])
        t.setStyle(TableStyle([
            ('FONTNAME',(0,0),(0,-1),'Helvetica-Bold'),
            ('FONTSIZE',(0,0),(-1,-1),10),
            ('TEXTCOLOR',(0,0),(0,-1),colors.HexColor('#333333')),
            ('ROWBACKGROUNDS',(0,0),(-1,-1),[colors.HexColor('#F5F5F5'),colors.white]),
            ('GRID',(0,0),(-1,-1),0.5,colors.HexColor('#DDDDDD')),
            ('PADDING',(0,0),(-1,-1),6),
        ]))
        return t

    elementos.append(Paragraph("0. Datos del denunciante", estilo_subtitulo))
    elementos.append(tabla_datos([
        ['Nombre y apellidos:', datos.get('nombre','No especificado')],
        ['DNI / NIE:', datos.get('dni','No especificado')],
        ['Telefono:', datos.get('telefono_victima','No especificado')],
        ['Email:', datos.get('email_victima','No especificado')],
    ]))
    elementos.append(Paragraph("1. Datos basicos del incidente", estilo_subtitulo))
    elementos.append(tabla_datos([
        ['Fecha del incidente:', datos.get('fecha','No especificada')],
        ['Tipo de fraude:', datos.get('tipo_fraude','No especificado')],
        ['Canal de comunicacion:', datos.get('canal','No especificado')],
    ]))
    elementos.append(Paragraph("2. Datos economicos", estilo_subtitulo))
    elementos.append(tabla_datos([
        ['Importe afectado:', datos.get('importe','No especificado')],
        ['Entidad bancaria:', datos.get('entidad','No especificada')],
    ]))
    elementos.append(Paragraph("3. Datos del atacante", estilo_subtitulo))
    elementos.append(tabla_datos([
        ['Telefono:', datos.get('telefono_atacante','No especificado')],
        ['Email:', datos.get('email_atacante','No especificado')],
        ['Web / Aplicacion:', datos.get('web_atacante','No especificada')],
    ]))
    elementos.append(Paragraph("4. Descripcion del fraude", estilo_subtitulo))
    elementos.append(Paragraph(datos.get('descripcion','No especificada'), estilo_normal))
    elementos.append(Spacer(1, 0.5*cm))
    elementos.append(linea)
    elementos.append(Spacer(1, 0.3*cm))
    elementos.append(Paragraph(
        "Este documento ha sido generado por la herramienta Semaforo - Generador de Dossier, "
        "desarrollada como Trabajo de Fin de Estudios del Grado en Ingenieria Informatica (UNIR). "
        "Para interponer una denuncia online acceda a: telematica.guardiacivil.es",
        estilo_pie))

    doc.build(elementos)
    pdf = buffer.getvalue()
    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = \
        'attachment; filename=dossier_incidente.pdf'
    return response


# SE ARRANCA LA APLICACIÓN ------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)       # debug=True muestra dónde está el fallo en el navegador si se comete un error en el código
