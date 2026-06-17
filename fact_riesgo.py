import flet as ft
from datetime import datetime
import urllib.parse 

def crear_vista_fact_riesgo(page: ft.Page, supabase, id_sede):
    
    # --- COLORES ---
    COLOR_WHATSAPP = "#25D366"
    COLOR_ALERTA = "#e74c3c"
    COLOR_INASISTENCIA = "#f39c12"

    lbl_total_alertas = ft.Text("0", size=22, weight="bold", color=COLOR_ALERTA)
    lbl_mensajes_enviados = ft.Text("0", size=22, weight="bold", color=COLOR_WHATSAPP)
    mensajes_enviados_hoy = 0

    # 1. KPIs COMPACTOS (Ancho fijo, no se estiran)
    def crear_tarjeta_kpi(titulo, valor_control, icono, color_tema, bgcolor, border_color):
        return ft.Container(
            content=ft.Row([
                ft.Container(content=ft.Icon(icono, color=color_tema, size=24), padding=10, bgcolor=ft.colors.with_opacity(0.1, color_tema), border_radius=10),
                ft.Column([
                    ft.Text(titulo, size=10, color="#7f8c8d", weight="bold"),
                    valor_control
                ], spacing=0, alignment=ft.MainAxisAlignment.CENTER)
            ], spacing=10),
            width=330, # <-- ANCHO FIJO PARA QUE SEAN COMPACTOS
            bgcolor=bgcolor, padding=12, border_radius=10, 
            border=ft.border.all(1, border_color)
        )

    # Alineamos los KPIs a la izquierda para que no ocupen toda la pantalla
    fila_kpis = ft.Row([
        crear_tarjeta_kpi("PACIENTES EN RIESGO / INASISTENTES", lbl_total_alertas, ft.icons.NOTIFICATION_IMPORTANT_ROUNDED, COLOR_ALERTA, "#fdf2f2", "#fde8e8"),
        crear_tarjeta_kpi("MENSAJES PREVENTIVOS ENVIADOS HOY", lbl_mensajes_enviados, ft.icons.MARK_CHAT_READ, COLOR_WHATSAPP, "#e9f7ef", "#d4efdf"),
    ], spacing=15, alignment=ft.MainAxisAlignment.START)

    bandeja_alertas = ft.Column(spacing=20, scroll=ft.ScrollMode.AUTO, expand=True)

    # --- ACCIÓN WHATSAPP ---
    def enviar_whatsapp(e, nombre_paciente, telefono, motivo):
        nonlocal mensajes_enviados_hoy
        numero_limpio = "".join(filter(str.isdigit, telefono))
        if len(numero_limpio) == 9: numero_limpio = "51" + numero_limpio

        mensaje_texto = f"Hola {nombre_paciente}, le escribimos del centro de salud. Hemos detectado una alerta en su expediente: *{motivo}*. Por favor, acérquese al puesto de salud para una evaluación."
        mensaje_codificado = urllib.parse.quote(mensaje_texto)
        
        url_wa = f"https://wa.me/{numero_limpio}?text={mensaje_codificado}"
        page.launch_url(url_wa)

        page.snack_bar = ft.SnackBar(
            content=ft.Row([ft.Icon(ft.icons.CHAT, color="white"), ft.Text(f"Abriendo WhatsApp para {nombre_paciente}...", color="white", weight="bold")]),
            bgcolor=COLOR_WHATSAPP, duration=3000
        )
        page.snack_bar.open = True
        
        mensajes_enviados_hoy += 1
        lbl_mensajes_enviados.value = str(mensajes_enviados_hoy)
        
        boton = e.control
        boton.text = "Notificado"
        boton.icon = ft.icons.CHECK
        boton.bgcolor = "#bdc3c7"
        boton.disabled = True
        page.update()

    # --- FILA DE PACIENTE (SIN CUADRO, SOLO TEXTO Y BOTÓN) ---
    def crear_fila_paciente(paciente, motivo, es_critico=True):
        nombre = str(paciente.get("nombres", "Desconocido")).upper()
        telefono = paciente.get("telefono", "Sin Número")
        if not telefono or telefono.strip() == "" or telefono == "None":
            telefono = "Sin teléfono registrado"

        color_borde = COLOR_ALERTA if es_critico else COLOR_INASISTENCIA
        icono_alerta = ft.icons.FAVORITE if es_critico else ft.icons.CALENDAR_MONTH

        btn_ws = ft.ElevatedButton(
            text="Enviar WhatsApp", 
            icon=ft.icons.SEND, 
            bgcolor=COLOR_WHATSAPP, color="white",
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8), padding=12),
            on_click=lambda e: enviar_whatsapp(e, nombre, telefono, motivo),
            disabled=(telefono == "Sin teléfono registrado") 
        )

        # Retornamos solo una fila limpia, sin bordes ni sombras ni fondos
        return ft.Container(
            content=ft.Row([
                ft.Row([
                    ft.Container(content=ft.Icon(icono_alerta, color=color_borde, size=18), padding=8, bgcolor=ft.colors.with_opacity(0.1, color_borde), border_radius=30),
                    ft.Column([
                        ft.Text(nombre, size=13, weight="bold", color="#1f3b5c"),
                        ft.Text(f"Motivo: {motivo}", size=11, color=color_borde, weight="bold"),
                        ft.Row([ft.Icon(ft.icons.PHONE_ANDROID, size=11, color="#7f8c8d"), ft.Text(telefono, size=11, color="#7f8c8d")], spacing=3)
                    ], spacing=1)
                ], spacing=10, expand=True),
                btn_ws
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            padding=ft.padding.symmetric(vertical=8, horizontal=5) 
        )

    # Función auxiliar para poner una línea divisoria entre pacientes
    def intercalar_divisores(filas):
        resultado = []
        for i, fila in enumerate(filas):
            resultado.append(fila)
            if i < len(filas) - 1:
                resultado.append(ft.Divider(height=1, color="black12"))
        return resultado

    # --- ESCANEO Y AGRUPACIÓN ---
    def buscar_pacientes_en_riesgo():
        try:
            es_demo = not id_sede or str(id_sede) == "None"
            if es_demo: res = supabase.table("pacientes").select("*").execute()
            else: res = supabase.table("pacientes").select("*").eq("id_establecimiento", id_sede).execute()
            
            datos = res.data if hasattr(res, 'data') and res.data else (res["data"] if isinstance(res, dict) and "data" in res else [])
            
            bandeja_alertas.controls.clear()
            alertas_detectadas = 0
            
            filas_rojas = []
            filas_amarillas = []

            for p in datos:
                if p.get("estado") == False or str(p.get("estado")).lower() == "inactivo": continue

                motivo_alerta = ""
                es_critico = False

                try: hba1c = float(p.get("hba1c") or 0.0)
                except: hba1c = 0.0
                
                if hba1c >= 9.0:
                    motivo_alerta = f"Nivel de HbA1c Crítico ({hba1c}%)"
                    es_critico = True

                ultima_atencion = p.get("ultima_atencion")
                if ultima_atencion and str(ultima_atencion).strip() not in ["None", ""]:
                    fecha_limpia = str(ultima_atencion).split("T")[0].strip()
                    try:
                        dias_sin_control = (datetime.now() - datetime.strptime(fecha_limpia, "%Y-%m-%d")).days
                        if dias_sin_control > 30:
                            if motivo_alerta != "": motivo_alerta += " y "
                            motivo_alerta += f"Inasistente hace {dias_sin_control} días"
                    except: pass
                else:
                    if motivo_alerta == "":
                        motivo_alerta = "Nunca se ha realizado un control"
                        es_critico = False

                if motivo_alerta != "":
                    nueva_fila = crear_fila_paciente(p, motivo_alerta, es_critico)
                    if es_critico: filas_rojas.append(nueva_fila)
                    else: filas_amarillas.append(nueva_fila)
                    alertas_detectadas += 1
            
            # 2. CREACIÓN DEL GRAN CUADRO AGRUPADOR CON EL DISEÑO ELEGANTE
            if filas_rojas:
                bloque_rojo = ft.Container(
                    content=ft.Column([
                        ft.Row([ft.Icon(ft.icons.WARNING_AMBER_ROUNDED, color=COLOR_ALERTA, size=18), ft.Text("ACCIONES PRIORITARIAS (Riesgo Clínico Alto)", color=COLOR_ALERTA, weight="bold", size=12)]),
                        ft.Divider(height=1, color=ft.colors.with_opacity(0.2, COLOR_ALERTA)),
                        ft.Column(intercalar_divisores(filas_rojas), spacing=0) # Insertamos los pacientes con líneas divisorias
                    ]),
                    bgcolor="white", # Fondo blanco limpio
                    padding=20, border_radius=10,
                    border=ft.border.only(left=ft.border.BorderSide(5, COLOR_ALERTA)), # El toque de diseño a la izquierda
                    shadow=ft.BoxShadow(blur_radius=10, color=ft.colors.with_opacity(0.05, "black"), offset=ft.Offset(0, 4))
                )
                bandeja_alertas.controls.append(bloque_rojo)

            if filas_amarillas:
                bloque_amarillo = ft.Container(
                    content=ft.Column([
                        ft.Row([ft.Icon(ft.icons.CALENDAR_MONTH, color=COLOR_INASISTENCIA, size=18), ft.Text("SEGUIMIENTO DE INASISTENCIAS", color=COLOR_INASISTENCIA, weight="bold", size=12)]),
                        ft.Divider(height=1, color=ft.colors.with_opacity(0.2, COLOR_INASISTENCIA)),
                        ft.Column(intercalar_divisores(filas_amarillas), spacing=0)
                    ]),
                    bgcolor="white", 
                    padding=20, border_radius=10,
                    border=ft.border.only(left=ft.border.BorderSide(5, COLOR_INASISTENCIA)),
                    shadow=ft.BoxShadow(blur_radius=10, color=ft.colors.with_opacity(0.05, "black"), offset=ft.Offset(0, 4))
                )
                bandeja_alertas.controls.append(bloque_amarillo)

            if alertas_detectadas == 0:
                bandeja_alertas.controls.append(
                    ft.Container(
                        content=ft.Column([
                            ft.Icon(ft.icons.CHECK_CIRCLE_OUTLINE, size=50, color="#27ae60"),
                            ft.Text("¡Excelente! Todos los pacientes están al día.", size=16, color="#2c3e50")
                        ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                        alignment=ft.alignment.center, height=200
                    )
                )

            lbl_total_alertas.value = str(alertas_detectadas)
            page.update()
            
        except Exception as ex:
            print(f"Error generando alertas: {ex}")

    buscar_pacientes_en_riesgo()

    return ft.Container(
        content=ft.Column([
            ft.Row([
                ft.Column([
                    ft.Row([ft.Icon(ft.icons.NOTIFICATIONS_ACTIVE, color="#e74c3c"), ft.Text("Central de Alertas Preventivas", size=22, weight="bold", color="#1f3b5c")]),
                    ft.Text("Gestión de mensajería automatizada y seguimiento de inasistencias", size=12, color="#7f8c8d")
                ], spacing=2),
                ft.ElevatedButton("Actualizar Datos", icon=ft.icons.SYNC, bgcolor="#1f3b5c", color="white", on_click=lambda _: buscar_pacientes_en_riesgo())
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            
            ft.Container(height=10),
            fila_kpis,
            ft.Container(height=20),
            
            ft.Text("Bandeja de Acciones Pendientes", weight="bold", color="#1f3b5c", size=14),
            ft.Container(content=bandeja_alertas, expand=True, padding=ft.padding.only(right=10, bottom=10))
            
        ], expand=True),
        bgcolor="#f4f6f9", padding=30, expand=True
    )