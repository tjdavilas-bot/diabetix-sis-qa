import flet as ft
from datetime import datetime, timedelta

def crear_vista_dashboard(page: ft.Page, supabase, id_sede_actual):
    
    # --- PALETA DE COLORES PREMIUM ---
    COLOR_ALARMA = "#e74c3c"    # Rojo Mate
    COLOR_RIESGO = "#f39c12"    # Ámbar/Naranja Mate
    COLOR_ESTABLE = "#27ae60"   # Verde Mate
    COLOR_INFO = "#1976D2"      # Azul
    
    # ==========================================
    # 0. FUNCIÓN DE MENSAJE VERSIÓN PRO
    # ==========================================
    def mostrar_mensaje_pro(e):
        page.snack_bar = ft.SnackBar(
            content=ft.Row([
                ft.Icon(ft.icons.STAR, color="#f1c40f"),
                ft.Text("Esta función es exclusiva de la versión PRO de DiaBetix.", color="white", weight="bold")
            ]),
            bgcolor="#1f3b5c",
            duration=3000,
            behavior=ft.SnackBarBehavior.FLOATING,
            margin=20
        )
        page.snack_bar.open = True
        page.update()

    # ==========================================
    # 1. CONTROLES ESTABLES (Estructura Fija)
    # ==========================================
    txt_total = ft.Text("0", size=28, weight="bold", color="black")
    txt_activos = ft.Text("0", size=28, weight="bold", color="black")
    txt_alertas = ft.Text("0", size=28, weight="bold", color="black")
    txt_pendientes = ft.Text("0", size=28, weight="bold", color="black")
    txt_titulo_tabla = ft.Text("Pacientes de Atención Prioritaria", size=14, weight="bold", color=COLOR_ALARMA)

    chart = ft.LineChart(
        data_series=[], 
        horizontal_grid_lines=ft.ChartGridLines(interval=50, color="#e0e4e8", width=1), 
        bottom_axis=ft.ChartAxis(labels=[ft.ChartAxisLabel(value=i, label=ft.Text(f"D{i}", size=10, color="#7f8c8d")) for i in range(1, 8)]),
        left_axis=ft.ChartAxis(labels=[ft.ChartAxisLabel(value=i*50, label=ft.Text(str(i*50), size=10, color="#7f8c8d")) for i in range(1, 6)]),
        expand=True,
        min_y=0, max_y=250
    )

    pie = ft.PieChart(sections=[], sections_space=0, center_space_radius=40)

    leyenda_pie = ft.Row([
        ft.Row([ft.Icon(ft.icons.CIRCLE, color=COLOR_ESTABLE, size=10), ft.Text("Controlado", size=10, color="#2c3e50")], spacing=2),
        ft.Row([ft.Icon(ft.icons.CIRCLE, color=COLOR_RIESGO, size=10), ft.Text("Moderado", size=10, color="#2c3e50")], spacing=2),
        ft.Row([ft.Icon(ft.icons.CIRCLE, color=COLOR_ALARMA, size=10), ft.Text("Risk/Alarma", size=10, color="#2c3e50")], spacing=2)
    ], alignment=ft.MainAxisAlignment.CENTER, wrap=True)

    tabla_pacientes = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Paciente", color="#2c3e50", weight="bold", size=12)), 
            ft.DataColumn(ft.Text("Riesgo", color="#2c3e50", weight="bold", size=12)), 
            ft.DataColumn(ft.Text("Última Glicemia", color="#2c3e50", weight="bold", size=12)), 
            ft.DataColumn(ft.Text("Acción", color="#2c3e50", weight="bold", size=12))
        ],
        rows=[], heading_row_height=35, data_row_max_height=45, data_row_min_height=40, column_spacing=10
    )

    # ==========================================
    # 2. FILTRO DE FECHA (Historial)
    # ==========================================
    fecha_actual = datetime.now()

    def on_date_change(e):
        if e.control.value:
            nonlocal fecha_actual
            fecha_actual = e.control.value
            btn_fecha.text = fecha_actual.strftime("%d/%m/%Y")
            actualizar_datos(fecha_actual)

    date_picker = ft.DatePicker(on_change=on_date_change)
    page.overlay.append(date_picker)

    btn_fecha = ft.ElevatedButton(
        text=fecha_actual.strftime("%d/%m/%Y"),
        icon=ft.icons.CALENDAR_MONTH,
        on_click=lambda _: date_picker.pick_date(),
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8), bgcolor="#e3f2fd", color=COLOR_INFO)
    )

    # ==========================================
    # 3. TARJETAS SUPERIORES
    # ==========================================
    def tarjeta(titulo, control_valor, subtitulo, icono, color_tema, color_fondo_icono):
        def card_hover(e):
            if e.data == "true":
                e.control.shadow = ft.BoxShadow(spread_radius=1, blur_radius=20, color=ft.colors.with_opacity(0.15, color_tema), offset=ft.Offset(0, 8))
            else:
                e.control.shadow = ft.BoxShadow(spread_radius=0, blur_radius=5, color=ft.colors.with_opacity(0.05, "black"), offset=ft.Offset(0, 2))
            e.control.update()

        return ft.Container(
            content=ft.Row([
                ft.Column([
                    ft.Text(titulo, size=12, weight="bold", color="#2c3e50"),
                    control_valor,
                    ft.Text(subtitulo, size=10, color="#7f8c8d"),
                ], expand=True, spacing=0),
                ft.Container(content=ft.Icon(icono, color=color_tema, size=28), bgcolor=color_fondo_icono, padding=8, border_radius=8)
            ]),
            expand=True, padding=12, bgcolor="white", border_radius=15, 
            on_hover=card_hover, animate=ft.animation.Animation(300, "easeOut"),
            border=ft.border.only(top=ft.border.BorderSide(4, color_tema), bottom=ft.border.BorderSide(1, "#e0e4e8"), left=ft.border.BorderSide(1, "#e0e4e8"), right=ft.border.BorderSide(1, "#e0e4e8")),
            shadow=ft.BoxShadow(blur_radius=5, color=ft.colors.with_opacity(0.05, "black"), offset=ft.Offset(0, 2)),
            tooltip="Ver lista detallada (Requiere Versión PRO)",
            on_click=mostrar_mensaje_pro 
        )

    # ==========================================
    # 4. LÓGICA DE ACTUALIZACIÓN DE DATOS 
    # ==========================================
    def actualizar_datos(fecha_filtro):
        fecha_str = fecha_filtro.strftime("%Y-%m-%d")
        txt_titulo_tabla.value = "Pacientes de Atención Prioritaria"
        
        es_demo = not id_sede_actual or str(id_sede_actual) == "None"

        try:
            if es_demo: res_total = supabase.table("pacientes").select("*", count='exact').execute()
            else: res_total = supabase.table("pacientes").select("*", count='exact').eq("id_establecimiento", id_sede_actual).execute()
            total_p = res_total.count if res_total.count else (len(res_total.data) if hasattr(res_total, 'data') and res_total.data else 0)
        except: total_p = 0

        try:
            res_prio = supabase.table("monitoreo_glicemia").select("id_paciente, glicemia, clasificacion, created_at, pacientes!inner(nombres)").order("created_at", desc=True).execute()
            datos_brutos = res_prio.data if hasattr(res_prio, 'data') and res_prio.data else (res_prio["data"] if isinstance(res_prio, dict) and "data" in res_prio else [])
            datos_brutos.sort(key=lambda x: str(x.get('created_at', '')), reverse=True)

            pacientes_estado_actual = {}
            for d in datos_brutos:
                pid = d.get('id_paciente')
                if pid and pid not in pacientes_estado_actual: pacientes_estado_actual[pid] = d

            data_prioritaria = [p for p in pacientes_estado_actual.values() if p.get('clasificacion') in ["Alarma", "Riesgo"]]
            alertas_count = len([item for item in data_prioritaria if item.get('clasificacion') == 'Alarma'])
        except: alertas_count, data_prioritaria, pacientes_estado_actual = 0, [], {}

        try:
            hace_30_dias = (fecha_filtro - timedelta(days=30)).strftime("%Y-%m-%d")
            res_activos = supabase.table("monitoreo_glicemia").select("id_paciente").gte("fecha_control", hace_30_dias).execute()
            activos_data = res_activos.data if hasattr(res_activos, 'data') and res_activos.data else (res_activos["data"] if isinstance(res_activos, dict) and "data" in res_activos else [])
            activos_count = len({item['id_paciente'] for item in activos_data})
        except: activos_count = 0

        try:
            res_pendientes = supabase.table("citas").select("*", count='exact').eq("estado", "Pendiente").execute()
            pendientes_count = res_pendientes.count if res_pendientes.count else (len(res_pendientes.data) if hasattr(res_pendientes, 'data') and res_pendientes.data else 0)
        except: pendientes_count = 0

        txt_total.value = str(total_p)
        txt_alertas.value = str(alertas_count)
        txt_activos.value = str(activos_count)
        txt_pendientes.value = str(pendientes_count)

        lista_ordenada = sorted(data_prioritaria, key=lambda x: 0 if x.get('clasificacion') == 'Alarma' else 1)

        # --- ACTUALIZACIÓN DE GRÁFICOS (Nuevos Colores) ---
        c_alarma = len([x for x in pacientes_estado_actual.values() if x.get('clasificacion') == 'Alarma'])
        c_riesgo = len([x for x in pacientes_estado_actual.values() if x.get('clasificacion') == 'Riesgo'])
        c_controlado = len([x for x in pacientes_estado_actual.values() if x.get('clasificacion') in ['Controlado', 'Estable']])
        
        total_grafico = c_alarma + c_riesgo + c_controlado
        
        if total_grafico == 0:
            pie.sections = [ft.PieChartSection(1, color="#f0f0f0", radius=60, title="0%")]
            chart.data_series = [ft.LineChartData(data_points=[ft.LineChartDataPoint(i, 0) for i in range(1, 8)], color="#cccccc", stroke_width=2)]
        else:
            p_alarma = int((c_alarma / total_grafico) * 100)
            p_riesgo = int((c_riesgo / total_grafico) * 100)
            p_controlado = int((c_controlado / total_grafico) * 100)
            
            secciones_pie = []
            if c_controlado > 0: secciones_pie.append(ft.PieChartSection(c_controlado, color=COLOR_ESTABLE, radius=60, title=f"{p_controlado}%", title_style=ft.TextStyle(size=12, color="white", weight="bold")))
            if c_riesgo > 0: secciones_pie.append(ft.PieChartSection(c_riesgo, color=COLOR_RIESGO, radius=60, title=f"{p_riesgo}%", title_style=ft.TextStyle(size=12, color="white", weight="bold")))
            if c_alarma > 0: secciones_pie.append(ft.PieChartSection(c_alarma, color=COLOR_ALARMA, radius=60, title=f"{p_alarma}%", title_style=ft.TextStyle(size=12, color="white", weight="bold")))
            
            pie.sections = secciones_pie
            chart.data_series = [ft.LineChartData(data_points=[ft.LineChartDataPoint(i, i*20) for i in range(1, 8)], stroke_width=3, color=COLOR_INFO, curved=False)]

        # --- Llenado de la Tabla de Prioridades (Nuevos Botones GHOST) ---
        rows_tabla = []
        for item in lista_ordenada:
            p_info = item.get('pacientes', {})
            nombre = p_info.get('nombres', "Desconocido") if p_info else "Desconocido"
            estado = item.get('clasificacion', 'Desconocido')
            
            color_estado = COLOR_ALARMA if estado == "Alarma" else COLOR_RIESGO
            color_fondo_suave = ft.colors.with_opacity(0.05, color_estado)

            t_nombre = ft.Text(nombre, size=11, color="#2c3e50", weight=ft.FontWeight.W_400)
            
            def row_hover(e, color_f=color_fondo_suave, txt_n=t_nombre):
                es_hover = e.data == "true"
                e.control.bgcolor = color_f if es_hover else None
                txt_n.weight = ft.FontWeight.BOLD if es_hover else ft.FontWeight.W_400
                txt_n.update()
                e.control.update()

            # BOTONES GHOST ULTRA MODERNOS
            btn_mensaje = ft.Container(
                content=ft.Row([ft.Icon(ft.icons.MESSAGE, size=10, color=COLOR_ESTABLE), ft.Text("Mensaje", color=COLOR_ESTABLE, size=10, weight="bold")], spacing=3, alignment=ft.MainAxisAlignment.CENTER),
                padding=ft.padding.symmetric(horizontal=8, vertical=4), border_radius=6,
                border=ft.border.all(1, ft.colors.with_opacity(0.3, COLOR_ESTABLE)),
                bgcolor="transparent", ink=True,
                tooltip="Enviar SMS/WhatsApp", on_click=mostrar_mensaje_pro
            )
            
            btn_llamada = ft.Container(
                content=ft.Row([ft.Icon(ft.icons.PHONE, size=10, color=COLOR_RIESGO), ft.Text("Llamada", color=COLOR_RIESGO, size=10, weight="bold")], spacing=3, alignment=ft.MainAxisAlignment.CENTER),
                padding=ft.padding.symmetric(horizontal=8, vertical=4), border_radius=6,
                border=ft.border.all(1, ft.colors.with_opacity(0.3, COLOR_RIESGO)),
                bgcolor="transparent", ink=True,
                tooltip="Llamada IP Directa", on_click=mostrar_mensaje_pro
            )

            c1 = ft.Container(content=t_nombre, padding=ft.padding.symmetric(vertical=4, horizontal=5), border_radius=4, on_hover=row_hover)
            c2 = ft.Container(content=ft.Row([ft.Icon(ft.icons.CIRCLE, size=10, color=color_estado), ft.Text(estado, color="#2c3e50", size=11)]), padding=ft.padding.symmetric(vertical=4, horizontal=5), border_radius=4, on_hover=row_hover)
            c3 = ft.Container(content=ft.Text(str(item.get('glicemia', '-')), size=11, weight="bold", color="#2c3e50"), padding=ft.padding.symmetric(vertical=4, horizontal=5), border_radius=4, on_hover=row_hover)
            c4 = ft.Container(content=ft.Row([btn_mensaje, btn_llamada], spacing=5), padding=ft.padding.symmetric(vertical=2, horizontal=5), border_radius=4, on_hover=row_hover)
            
            rows_tabla.append(ft.DataRow(cells=[ft.DataCell(c1), ft.DataCell(c2), ft.DataCell(c3), ft.DataCell(c4)]))

        tabla_pacientes.rows = rows_tabla
        page.update()

    # ==========================================
    # 5. ARMADO DE LA INTERFAZ FINAL
    # ==========================================
    
    def iconos_exportar_fake():
        return ft.Row([
            ft.IconButton(icon=ft.icons.PICTURE_AS_PDF, icon_color=COLOR_ALARMA, icon_size=18, tooltip="Exportar a PDF (Versión PRO)", on_click=mostrar_mensaje_pro),
            ft.IconButton(icon=ft.icons.DESCRIPTION, icon_color=COLOR_INFO, icon_size=18, tooltip="Exportar a Word (Versión PRO)", on_click=mostrar_mensaje_pro)
        ], spacing=0)

    # SOMBRAS FLOTANTES PREMIUM PARA LOS 3 BLOQUES
    sombra_premium = ft.BoxShadow(blur_radius=15, color=ft.colors.with_opacity(0.04, "black"), offset=ft.Offset(0, 4))

    bloque_lineal = ft.Container(
        content=ft.Column([
            ft.Row([ft.Text("Tendencia Glicémica Promedio Mensual", size=14, weight="bold", color=COLOR_INFO), iconos_exportar_fake()], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Container(content=chart, expand=True, padding=10)
        ]),
        expand=4, bgcolor="white", padding=15, border_radius=15, height=360, 
        border=ft.border.only(top=ft.border.BorderSide(4, COLOR_INFO), bottom=ft.border.BorderSide(1, "#e0e4e8"), left=ft.border.BorderSide(1, "#e0e4e8"), right=ft.border.BorderSide(1, "#e0e4e8")),
        shadow=sombra_premium # <-- Sombra aplicada
    )

    bloque_circular = ft.Container(
        content=ft.Column([
            ft.Row([ft.Text("Distribución de Riesgo (Semáforo)", size=14, weight="bold", color=COLOR_ESTABLE), iconos_exportar_fake()], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), 
            ft.Container(content=pie, alignment=ft.alignment.center, expand=True),
            leyenda_pie
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        expand=3, bgcolor="white", padding=15, border_radius=15, height=360, 
        border=ft.border.only(top=ft.border.BorderSide(4, COLOR_ESTABLE), bottom=ft.border.BorderSide(1, "#e0e4e8"), left=ft.border.BorderSide(1, "#e0e4e8"), right=ft.border.BorderSide(1, "#e0e4e8")),
        shadow=sombra_premium # <-- Sombra aplicada
    )

    bloque_tabla = ft.Container(
        content=ft.Column([
            ft.Row([txt_titulo_tabla, iconos_exportar_fake()], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Container(content=tabla_pacientes, expand=True, alignment=ft.alignment.top_left)
        ]),
        expand=5, bgcolor="white", padding=15, border_radius=15, height=360, 
        border=ft.border.only(top=ft.border.BorderSide(4, COLOR_ALARMA), bottom=ft.border.BorderSide(1, "#e0e4e8"), left=ft.border.BorderSide(1, "#e0e4e8"), right=ft.border.BorderSide(1, "#e0e4e8")),
        shadow=sombra_premium # <-- Sombra aplicada
    )

    actualizar_datos(fecha_actual)

    return ft.Container(
        content=ft.Column([
            ft.Row([
                ft.Text("Dashboard Principal - Centro de Salud 9 de Octubre", size=22, weight="bold", color="#1f3b5c"),
                ft.Row([
                    ft.Icon(ft.icons.HISTORY, color="#7f8c8d", size=20),
                    ft.Text("Consultar historial:", size=14, weight="bold", color="#7f8c8d"),
                    btn_fecha
                ], spacing=10, alignment=ft.MainAxisAlignment.END)
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Container(height=10),
            ft.Row([
                tarjeta("Total Pacientes", txt_total, "Base de Datos Global", ft.icons.PEOPLE, COLOR_INFO, "#E3F2FD"),
                tarjeta("Activos (30 días)", txt_activos, "Pacientes en Seguimiento", ft.icons.SHOW_CHART, COLOR_ESTABLE, "#E8F5E9"),
                tarjeta("Alertas Rojas", txt_alertas, "Glicemias >250 mg/dL", ft.icons.WARNING_AMBER_ROUNDED, COLOR_ALARMA, "#FFEBEE"),
                tarjeta("Pendientes", txt_pendientes, "Citas no asistidas", ft.icons.SCHEDULE, COLOR_RIESGO, "#FFFDE7"),
            ], spacing=15),
            ft.Container(height=10),
            ft.Row([bloque_lineal, bloque_circular, bloque_tabla], spacing=15)
        ], expand=True), 
        padding=25, expand=True, bgcolor="#f4f6f9"
    )