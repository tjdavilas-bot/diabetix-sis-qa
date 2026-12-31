import flet as ft
from datetime import datetime
import urllib.parse 
from logica_clinica import obtener_clasificacion_riesgo 

def crear_vista_fact_riesgo(page: ft.Page, supabase, id_sede):
    
    # --- COLORES ---
    COLOR_WHATSAPP = "#25D366"
    COLOR_ALERTA = "#e74c3c"
    COLOR_INASISTENCIA = "#f39c12"
    COLOR_INFO = "#1f3b5c"

    lbl_total_alertas = ft.Text("0", size=22, weight="bold", color=COLOR_ALERTA)
    lbl_mensajes_enviados = ft.Text("0", size=22, weight="bold", color=COLOR_WHATSAPP)
    mensajes_enviados_hoy = 0

    # ==========================================
    # 0. FUNCIONES DE MENSAJE VERSIÓN PRO
    # ==========================================
    def mostrar_mensaje_pro_citas(e):
        page.snack_bar = ft.SnackBar(
            content=ft.Row([ft.Icon(ft.icons.STAR, color="#f1c40f"), ft.Text("La agenda automática de citas cruzadas es exclusiva de la versión PRO.", color="white", weight="bold")]),
            bgcolor=COLOR_INFO, duration=3000, behavior=ft.SnackBarBehavior.FLOATING, margin=20
        )
        page.snack_bar.open = True
        page.update()

    def mostrar_mensaje_pro_email(e):
        page.snack_bar = ft.SnackBar(
            content=ft.Row([ft.Icon(ft.icons.FORWARD_TO_INBOX, color="white"), ft.Text("Simulación: Reporte de pacientes críticos enviado al correo del médico de turno.", color="white", weight="bold")]),
            bgcolor=COLOR_ALERTA, duration=4000, behavior=ft.SnackBarBehavior.FLOATING, margin=20
        )
        page.snack_bar.open = True
        page.update()

    # ==========================================
    # 1. MODAL DE REGISTRO DE CONTROL (ATAJO)
    # ==========================================
    paciente_en_edicion = ft.Text("")

    estilo_campo = {
        "text_size": 13, "border_radius": 8, "border_color": "#e0e4e8",
        "focused_border_color": COLOR_INFO, "label_style": ft.TextStyle(size=12, color="#7f8c8d"),
        "content_padding": ft.padding.symmetric(horizontal=15, vertical=10)
    }

    txt_glicemia_modal = ft.TextField(label="Nueva Glicemia (mg/dL)", **estilo_campo)
    dd_momento_modal = ft.Dropdown(label="Momento", options=[ft.dropdown.Option("Ayunas"), ft.dropdown.Option("Postprandial")], **estilo_campo)

    def cerrar_modal_control(e=None):
        modal_control_rapido.open = False
        page.update()

    def guardar_control_rapido(e):
        try:
            val = int(txt_glicemia_modal.value or 0)
            clasif = obtener_clasificacion_riesgo(glicemia=val)
            fecha_hoy = datetime.now().strftime("%Y-%m-%d")
            
            supabase.table("monitoreo_glicemia").insert({
                "id_paciente": paciente_en_edicion.value, "glicemia": val,
                "clasificacion": clasif, "momento_dia": dd_momento_modal.value, "fecha_control": fecha_hoy 
            }).execute()
            
            supabase.table("pacientes").update({"ultima_atencion": fecha_hoy}).eq("id", paciente_en_edicion.value).execute()
            
            cerrar_modal_control()
            buscar_pacientes_en_riesgo() 
            
            page.snack_bar = ft.SnackBar(ft.Text("Control guardado. Alerta resuelta exitosamente.", color="white", weight="bold"), bgcolor="#27ae60")
            page.snack_bar.open = True
            page.update()
        except Exception as ex: 
            page.snack_bar = ft.SnackBar(ft.Text(f"Error al registrar: {ex}", color="white", weight="bold"), bgcolor=COLOR_ALERTA)
            page.snack_bar.open = True
            page.update()

    modal_control_rapido = ft.AlertDialog(
        shape=ft.RoundedRectangleBorder(radius=15), content_padding=0,
        content=ft.Container(
            width=320,
            content=ft.Column([
                ft.Container(
                    padding=20, bgcolor="#f8f9fa", border=ft.border.only(bottom=ft.border.BorderSide(1, "#eeeeee")),
                    content=ft.Row([ft.Text("Resolver Alerta (Control)", size=14, weight="bold", color=COLOR_INFO, expand=True), ft.IconButton(ft.icons.CLOSE, icon_size=18, on_click=cerrar_modal_control, icon_color="#7f8c8d")], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                ),
                ft.Container(
                    padding=25,
                    content=ft.Column([
                        txt_glicemia_modal, dd_momento_modal, ft.Container(height=5),
                        ft.Row([
                            ft.TextButton("Cancelar", on_click=cerrar_modal_control, style=ft.ButtonStyle(color="#7f8c8d")),
                            ft.ElevatedButton("Guardar", bgcolor=COLOR_INFO, color="white", style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)), height=40, on_click=guardar_control_rapido),
                        ], alignment=ft.MainAxisAlignment.END, spacing=10)
                    ], spacing=15)
                )
            ], tight=True)
        )
    )

    def abrir_modal_control(pid):
        paciente_en_edicion.value = str(pid)
        txt_glicemia_modal.value = ""
        dd_momento_modal.value = "Ayunas" 
        page.dialog = modal_control_rapido
        modal_control_rapido.open = True
        page.update() 

    # ==========================================
    # 2. KPIs COMPACTOS
    # ==========================================
    def crear_tarjeta_kpi(titulo, valor_control, icono, color_tema, bgcolor, border_color):
        return ft.Container(
            content=ft.Row([
                ft.Container(content=ft.Icon(icono, color=color_tema, size=24), padding=10, bgcolor=ft.colors.with_opacity(0.1, color_tema), border_radius=10),
                ft.Column([ft.Text(titulo, size=10, color="#7f8c8d", weight="bold"), valor_control], spacing=0, alignment=ft.MainAxisAlignment.CENTER)
            ], spacing=10),
            width=330, bgcolor=bgcolor, padding=12, border_radius=10, border=ft.border.all(1, border_color)
        )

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

        page.snack_bar = ft.SnackBar(content=ft.Row([ft.Icon(ft.icons.CHAT, color="white"), ft.Text(f"Abriendo WhatsApp para {nombre_paciente}...", color="white", weight="bold")]), bgcolor=COLOR_WHATSAPP, duration=3000)
        page.snack_bar.open = True
        
        mensajes_enviados_hoy += 1
        lbl_mensajes_enviados.value = str(mensajes_enviados_hoy)
        
        contenedor_boton = e.control
        icono_interno = contenedor_boton.content
        icono_interno.name = ft.icons.CHECK
        icono_interno.color = "white"
        contenedor_boton.bgcolor = "#bdc3c7"
        contenedor_boton.border = None
        contenedor_boton.disabled = True
        page.update()

    # --- FILA DE PACIENTE ---
    def crear_fila_paciente(paciente, motivo, es_critico=True):
        id_pac = paciente.get("id")
        nombres_db, apellidos_db = str(paciente.get("nombres", "")).strip(), str(paciente.get("apellidos", "")).strip()
        nombre_completo = f"{apellidos_db}, {nombres_db}".upper() if apellidos_db else nombres_db.upper() if nombres_db else "DESCONOCIDO"

        telefono = paciente.get("telefono", "Sin Número")
        sin_telefono = False
        if not telefono or telefono.strip() == "" or telefono == "None":
            telefono = "Sin teléfono registrado"
            sin_telefono = True

        color_borde = COLOR_ALERTA if es_critico else COLOR_INASISTENCIA
        icono_alerta = ft.icons.FAVORITE if es_critico else ft.icons.CALENDAR_MONTH

        btn_control = ft.Container(content=ft.Icon(ft.icons.ADD_CHART, size=15, color=COLOR_INFO), padding=ft.padding.all(6), border_radius=6, border=ft.border.all(1, ft.colors.with_opacity(0.3, COLOR_INFO)), bgcolor="transparent", ink=True, tooltip="Registrar Control Rápido", on_click=lambda e, pid=id_pac: abrir_modal_control(pid))
        btn_cita = ft.Container(content=ft.Icon(ft.icons.EDIT_CALENDAR, size=15, color=COLOR_INASISTENCIA), padding=ft.padding.all(6), border_radius=6, border=ft.border.all(1, ft.colors.with_opacity(0.3, COLOR_INASISTENCIA)), bgcolor="transparent", ink=True, tooltip="Agendar Cita (PRO)", on_click=mostrar_mensaje_pro_citas)
        btn_ws = ft.Container(content=ft.Icon(ft.icons.CHAT_BUBBLE_OUTLINE_ROUNDED, size=15, color=COLOR_WHATSAPP if not sin_telefono else "#bdc3c7"), padding=ft.padding.all(6), border_radius=6, border=ft.border.all(1, ft.colors.with_opacity(0.3, COLOR_WHATSAPP) if not sin_telefono else "transparent"), bgcolor="transparent", ink=True, tooltip="Notificar por WhatsApp", disabled=sin_telefono, on_click=lambda e: enviar_whatsapp(e, nombre_completo, telefono, motivo))

        return ft.Container(
            content=ft.Row([
                ft.Row([
                    ft.Container(content=ft.Icon(icono_alerta, color=color_borde, size=18), padding=8, bgcolor=ft.colors.with_opacity(0.1, color_borde), border_radius=30),
                    ft.Column([ft.Text(nombre_completo, size=13, weight="bold", color=COLOR_INFO), ft.Text(f"Motivo: {motivo}", size=11, color=color_borde, weight="bold"), ft.Row([ft.Icon(ft.icons.PHONE_ANDROID, size=11, color="#7f8c8d"), ft.Text(telefono, size=11, color="#7f8c8d")], spacing=3)], spacing=1)
                ], spacing=10, expand=True),
                ft.Row([btn_control, btn_cita, btn_ws], spacing=8) 
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            padding=ft.padding.symmetric(vertical=6, horizontal=5) 
        )

    def intercalar_divisores(filas):
        resultado = []
        for i, fila in enumerate(filas):
            resultado.append(fila)
            if i < len(filas) - 1: resultado.append(ft.Divider(height=1, color="black12"))
        return resultado

    # --- ESCANEO UNIFICADO Y AGRUPACIÓN ---
    def buscar_pacientes_en_riesgo():
        try:
            es_demo = not id_sede or str(id_sede) == "None"
            if es_demo: res = supabase.table("pacientes").select("*").execute()
            else: res = supabase.table("pacientes").select("*").eq("id_establecimiento", id_sede).execute()
            
            datos = res.data if hasattr(res, 'data') and res.data else (res["data"] if isinstance(res, dict) and "data" in res else [])

            # CRUCE OBLIGATORIO CON MONITOREO DE GLICEMIA
            try:
                res_gl = supabase.table("monitoreo_glicemia").select("*").order("created_at", desc=True).execute()
                data_gl = res_gl.data if hasattr(res_gl, 'data') else (res_gl["data"] if isinstance(res_gl, dict) and "data" in res_gl else [])
                dict_ultimos_controles = {}
                for g in data_gl:
                    g_pid = str(g.get("id_paciente"))
                    if g_pid not in dict_ultimos_controles:
                        dict_ultimos_controles[g_pid] = g
            except: dict_ultimos_controles = {}
            
            bandeja_alertas.controls.clear()
            alertas_detectadas = 0
            
            filas_rojas = []
            filas_amarillas = []

            for p in datos:
                if p.get("estado") == False or str(p.get("estado")).lower() == "inactivo": continue

                pid = str(p.get("id"))
                g_data = dict_ultimos_controles.get(pid, {})
                fecha_real = g_data.get("fecha_control") or p.get("ultima_atencion")
                clas_glicemia = g_data.get("clasificacion", "Estable")
                val_glicemia = g_data.get("glicemia", 0)

                motivo_alerta = ""
                es_critico = False

                try: hba1c = float(p.get("hba1c") or 0.0)
                except: hba1c = 0.0
                
                # LÓGICA DE ALERTA ROJA UNIFICADA
                if hba1c >= 9.0:
                    motivo_alerta = f"HbA1c Crítico ({hba1c}%)"
                    es_critico = True
                elif clas_glicemia == "Alarma":
                    motivo_alerta = f"Glicemia Crítica ({val_glicemia} mg/dL)"
                    es_critico = True

                # CÁLCULO PRECISO DE INASISTENCIAS
                if fecha_real and str(fecha_real).strip() not in ["None", ""]:
                    fecha_limpia = str(fecha_real).split("T")[0].strip()
                    try:
                        dias_sin_control = (datetime.now() - datetime.strptime(fecha_limpia, "%Y-%m-%d")).days
                        if dias_sin_control > 30:
                            if es_critico: motivo_alerta += f" e Inasistente hace {dias_sin_control} días"
                            else: motivo_alerta = f"Inasistente hace {dias_sin_control} días"
                    except: pass
                else:
                    if es_critico: motivo_alerta += " (Nunca evaluado)"
                    else: motivo_alerta = "Nunca se ha realizado un control"

                if motivo_alerta != "":
                    nueva_fila = crear_fila_paciente(p, motivo_alerta, es_critico)
                    if es_critico: filas_rojas.append(nueva_fila)
                    else: filas_amarillas.append(nueva_fila)
                    alertas_detectadas += 1
            
            if filas_rojas:
                bloque_rojo = ft.Container(
                    content=ft.Column([
                        ft.Row([
                            ft.Row([ft.Icon(ft.icons.WARNING_AMBER_ROUNDED, color=COLOR_ALERTA, size=18), ft.Text("ACCIONES PRIORITARIAS (Riesgo Clínico Alto)", color=COLOR_ALERTA, weight="bold", size=12)]),
                            ft.Container(content=ft.Row([ft.Icon(ft.icons.FORWARD_TO_INBOX, size=12, color=COLOR_ALERTA), ft.Text("Notificar a Médico", size=10, weight="bold", color=COLOR_ALERTA)], spacing=3), padding=ft.padding.symmetric(horizontal=8, vertical=4), border_radius=4, border=ft.border.all(1, ft.colors.with_opacity(0.3, COLOR_ALERTA)), ink=True, on_click=mostrar_mensaje_pro_email, tooltip="Enviar resumen crítico al correo")
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                        ft.Divider(height=1, color=ft.colors.with_opacity(0.2, COLOR_ALERTA)),
                        ft.Column(intercalar_divisores(filas_rojas), spacing=0) 
                    ]),
                    bgcolor="white", padding=20, border_radius=10, border=ft.border.only(left=ft.border.BorderSide(5, COLOR_ALERTA)), shadow=ft.BoxShadow(blur_radius=10, color=ft.colors.with_opacity(0.05, "black"), offset=ft.Offset(0, 4))
                )
                bandeja_alertas.controls.append(bloque_rojo)

            if filas_amarillas:
                bloque_amarillo = ft.Container(
                    content=ft.Column([
                        ft.Row([ft.Icon(ft.icons.CALENDAR_MONTH, color=COLOR_INASISTENCIA, size=18), ft.Text("SEGUIMIENTO DE INASISTENCIAS", color=COLOR_INASISTENCIA, weight="bold", size=12)]),
                        ft.Divider(height=1, color=ft.colors.with_opacity(0.2, COLOR_INASISTENCIA)),
                        ft.Column(intercalar_divisores(filas_amarillas), spacing=0)
                    ]),
                    bgcolor="white", padding=20, border_radius=10, border=ft.border.only(left=ft.border.BorderSide(5, COLOR_INASISTENCIA)), shadow=ft.BoxShadow(blur_radius=10, color=ft.colors.with_opacity(0.05, "black"), offset=ft.Offset(0, 4))
                )
                bandeja_alertas.controls.append(bloque_amarillo)

            if alertas_detectadas == 0:
                bandeja_alertas.controls.append(
                    ft.Container(content=ft.Column([ft.Icon(ft.icons.CHECK_CIRCLE_OUTLINE, size=50, color="#27ae60"), ft.Text("¡Excelente! Todos los pacientes están al día.", size=16, color="#2c3e50")], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER), alignment=ft.alignment.center, height=200)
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
                    ft.Row([ft.Icon(ft.icons.NOTIFICATIONS_ACTIVE, color=COLOR_ALERTA), ft.Text("Central de Alertas Preventivas", size=22, weight="bold", color=COLOR_INFO)]),
                    ft.Text("Gestión de mensajería automatizada y seguimiento de inasistencias", size=12, color="#7f8c8d")
                ], spacing=2),
                ft.ElevatedButton("Actualizar Datos", icon=ft.icons.SYNC, bgcolor=COLOR_INFO, color="white", on_click=lambda _: buscar_pacientes_en_riesgo())
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            
            ft.Container(height=10), fila_kpis, ft.Container(height=20),
            ft.Text("Bandeja de Acciones Pendientes", weight="bold", color=COLOR_INFO, size=14),
            ft.Container(content=bandeja_alertas, expand=True, padding=ft.padding.only(right=10, bottom=10))
            
        ], expand=True),
        bgcolor="#f4f6f9", padding=30, expand=True
    )