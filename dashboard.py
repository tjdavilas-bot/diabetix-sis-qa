import flet as ft
from datetime import datetime, timedelta
import traceback

def crear_vista_dashboard(page: ft.Page, supabase, id_sede_actual):
    # --- PALETA DE COLORES SEMÁFORO CLINICO ---
    COLOR_CONTROLADO = "#27ae60"    # Verde
    COLOR_RIESGO = "#f39c12"        # Amarillo
    COLOR_ALARMA = "#e74c3c"        # Rojo
    COLOR_INFO = "#1976D2"          # Azul
    
    def mostrar_mensaje_pro(e):
        page.snack_bar = ft.SnackBar(ft.Row([ft.Icon(ft.icons.STAR, color="#f1c40f"), ft.Text("Función exclusiva de la versión PRO.", color="white", weight="bold")]), bgcolor="#1f3b5c")
        page.snack_bar.open = True; page.update()

    # --- TEXTOS DE LAS NUEVAS TARJETAS (KPI) ---
    # Tamaño de fuente ligeramente reducido para hacerlas más compactas
    txt_controlados = ft.Text("0", size=24, weight="bold", color="black")
    txt_riesgo = ft.Text("0", size=24, weight="bold", color="black")
    txt_no_controlados = ft.Text("0", size=24, weight="bold", color="black")
    txt_total = ft.Text("0", size=24, weight="bold", color="black")
    
    txt_titulo_tabla = ft.Text("Pacientes de Atención Prioritaria (Rojo/Amarillo)", size=14, weight="bold", color=COLOR_ALARMA)

    # --- CONTENEDORES DE GRÁFICOS ---
    chart = ft.LineChart(data_series=[], horizontal_grid_lines=ft.ChartGridLines(interval=50, color="#e0e4e8", width=1), expand=True, min_y=0, max_y=250)
    semaforo_ui = ft.Container(expand=True)

    # --- TABLA DE RIESGO ---
    def col_header(texto): 
        return ft.DataColumn(ft.Text(texto, color="#2c3e50", weight="bold", size=12))

    tabla_pacientes = ft.DataTable(
        columns=[col_header("Paciente"), col_header("Estado"), col_header("Última Glicemia"), col_header("Acción")], 
        rows=[], heading_row_height=35, data_row_max_height=45, data_row_min_height=40, column_spacing=10
    )

    fecha_actual = datetime.now()
    date_picker = ft.DatePicker(on_change=lambda e: actualizar_datos(e.control.value) if e.control.value else None)
    page.overlay.append(date_picker)
    btn_fecha = ft.ElevatedButton(text=fecha_actual.strftime("%d/%m/%Y"), icon=ft.icons.CALENDAR_MONTH, on_click=lambda _: date_picker.pick_date(), style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8), bgcolor="#e3f2fd", color=COLOR_INFO))

    # --- DISEÑO DE TARJETA (MÁS FINO Y COMPACTO) ---
    def tarjeta(titulo, control_valor, subtitulo, icono, color_tema, color_fondo_icono):
        return ft.Container(
            content=ft.Row([
                ft.Column([ft.Text(titulo, size=10, weight="bold", color="#2c3e50"), control_valor, ft.Text(subtitulo, size=9, color="#7f8c8d")], expand=True, spacing=0), 
                ft.Container(content=ft.Icon(icono, color=color_tema, size=20), bgcolor=color_fondo_icono, padding=10, border_radius=8)
            ]),
            expand=True, padding=10, height=60, bgcolor="white", border_radius=8, 
            border=ft.border.only(top=ft.border.BorderSide(3, color_tema), bottom=ft.border.BorderSide(1, "#e0e4e8"), left=ft.border.BorderSide(1, "#e0e4e8"), right=ft.border.BorderSide(1, "#e0e4e8")), 
            shadow=ft.BoxShadow(blur_radius=4, color=ft.colors.with_opacity(0.03, "black"), offset=ft.Offset(0, 2))
        )

    # --- GENERADOR DEL SEMÁFORO VISUAL (LIMPIO Y EFECTO 3D/GLOW) ---
    def generar_semaforo(c_alarma, c_riesgo, c_controlado):
        total = c_alarma + c_riesgo + c_controlado
        pct_a = int((c_alarma/total)*100) if total > 0 else 0
        pct_r = int((c_riesgo/total)*100) if total > 0 else 0
        pct_c = int((c_controlado/total)*100) if total > 0 else 0

        def luz_3d(color_activo, activo):
            # Si está activo, color brillante + sombra tipo neón. Si no, gris apagado.
            color_fondo = color_activo if activo else "#ecf0f1"
            sombra = ft.BoxShadow(blur_radius=12, color=color_activo, spread_radius=1) if activo else None
            borde = ft.border.all(1, ft.colors.with_opacity(0.3, "black")) if activo else ft.border.all(1, "#bdc3c7")
            
            return ft.Container(width=30, height=30, border_radius=15, bgcolor=color_fondo, shadow=sombra, border=borde)

        return ft.Column([
            ft.Row([
                luz_3d(COLOR_ALARMA, c_alarma > 0),
                ft.Column([ft.Text("NO CONTROLADOS", size=11, weight="bold", color=COLOR_ALARMA), ft.Text(f"{c_alarma} pacientes ({pct_a}%)", size=10, color="#7f8c8d")], spacing=1)
            ], spacing=15, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            
            ft.Row([
                luz_3d(COLOR_RIESGO, c_riesgo > 0),
                ft.Column([ft.Text("EN RIESGO", size=11, weight="bold", color=COLOR_RIESGO), ft.Text(f"{c_riesgo} pacientes ({pct_r}%)", size=10, color="#7f8c8d")], spacing=1)
            ], spacing=15, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            
            ft.Row([
                luz_3d(COLOR_CONTROLADO, c_controlado > 0),
                ft.Column([ft.Text("CONTROLADOS", size=11, weight="bold", color=COLOR_CONTROLADO), ft.Text(f"{c_controlado} pacientes ({pct_c}%)", size=10, color="#7f8c8d")], spacing=1)
            ], spacing=15, vertical_alignment=ft.CrossAxisAlignment.CENTER)
        ], spacing=25, alignment=ft.MainAxisAlignment.CENTER)

    # ==========================================
    # LÓGICA DE DATOS OPTIMIZADA
    # ==========================================
    def actualizar_datos(fecha_filtro):
        es_demo = not id_sede_actual or str(id_sede_actual) == "None"
        try:
            if es_demo: res_pac = supabase.table("pacientes").select("*").execute()
            else: res_pac = supabase.table("pacientes").select("*").eq("id_establecimiento", id_sede_actual).execute()
            
            res_gl = supabase.table("monitoreo_glicemia").select("id_paciente, glicemia, clasificacion").order("created_at", desc=True).execute()
            res_hist = supabase.table("historial_evaluaciones").select("id_paciente, hba1c").order("created_at", desc=True).execute()
            
            dict_ultimos_controles = {}
            if hasattr(res_gl, 'data'):
                for g in res_gl.data:
                    pid = str(g.get("id_paciente"))
                    if pid not in dict_ultimos_controles: dict_ultimos_controles[pid] = g
                    
            dict_historial = {}
            if hasattr(res_hist, 'data'):
                for h in res_hist.data:
                    pid = str(h["id_paciente"])
                    if pid not in dict_historial: dict_historial[pid] = h

            total_p = c_alarma = c_riesgo = c_controlado = 0
            data_prioritaria = []
            datos_pac = res_pac.data if hasattr(res_pac, 'data') else []

            for p in datos_pac:
                total_p += 1
                pid = str(p.get("id"))
                
                # EVALUACIÓN DEL SEMÁFORO MÉDICO
                hist_reciente = dict_historial.get(pid, {})
                try: h_num = float(str(hist_reciente.get("hba1c", "0")).replace(',', '.'))
                except: h_num = 0.0
                
                control_reciente = dict_ultimos_controles.get(pid, {})
                clas_glicemia = control_reciente.get("clasificacion", "Estable")
                
                # CRITERIOS
                if clas_glicemia == "Alarma" or h_num >= 9.0: 
                    estado_final = "No Controlado"; c_alarma += 1
                elif clas_glicemia == "Riesgo" or (7.0 <= h_num < 9.0): 
                    estado_final = "Riesgo"; c_riesgo += 1
                else: 
                    estado_final = "Controlado"; c_controlado += 1

                if estado_final in ["No Controlado", "Riesgo"]:
                    p['estado_unificado'] = estado_final
                    p['ultima_glicemia'] = control_reciente.get("glicemia", "-")
                    data_prioritaria.append(p)

            # --- ACTUALIZAR UI DE TARJETAS ---
            txt_controlados.value = str(c_controlado)
            txt_riesgo.value = str(c_riesgo)
            txt_no_controlados.value = str(c_alarma) 
            txt_total.value = str(total_p)

            # --- ACTUALIZAR GRÁFICOS (SEMÁFORO Y LÍNEA) ---
            semaforo_ui.content = generar_semaforo(c_alarma, c_riesgo, c_controlado)
            chart.data_series = [ft.LineChartData(data_points=[ft.LineChartDataPoint(i, i*20) for i in range(1, 8)], stroke_width=3, color=COLOR_INFO, curved=False)]

            # --- ACTUALIZAR TABLA DE PRIORIDAD ---
            data_prioritaria.sort(key=lambda x: 0 if x.get('estado_unificado') == 'No Controlado' else 1)
            rows_tabla = []
            for item in data_prioritaria:
                nombres = str(item.get('nombres', '')).strip()
                apellidos = f"{item.get('apellido_paterno','')} {item.get('apellido_materno','')}".strip()
                if not apellidos: apellidos = str(item.get('apellidos', '')).strip()
                
                nombre = f"{apellidos}, {nombres}".upper() if apellidos else nombres.upper()
                estado = item.get('estado_unificado')
                color_estado = COLOR_ALARMA if estado == "No Controlado" else COLOR_RIESGO
                
                rows_tabla.append(ft.DataRow(cells=[
                    ft.DataCell(ft.Text(nombre, size=11, color="#2c3e50")), 
                    ft.DataCell(ft.Row([ft.Icon(ft.icons.CIRCLE, size=10, color=color_estado), ft.Text(estado, color="#2c3e50", size=11)])), 
                    ft.DataCell(ft.Text(str(item.get('ultima_glicemia')), size=11, weight="bold", color="#2c3e50")), 
                    ft.DataCell(ft.Icon(ft.icons.WARNING_AMBER_ROUNDED, color=color_estado, size=14))
                ]))

            tabla_pacientes.rows = rows_tabla
            page.update()
        except Exception as e: print(f"Error dashboard: {e}"); traceback.print_exc()

    # --- CONTENEDORES INFERIORES ---
    bloque_lineal = ft.Container(content=ft.Column([ft.Text("Tendencia de Glicemia", size=14, weight="bold", color=COLOR_INFO), ft.Container(content=chart, expand=True)]), expand=4, bgcolor="white", padding=15, border_radius=12, height=340, border=ft.border.only(top=ft.border.BorderSide(3, COLOR_INFO)), shadow=ft.BoxShadow(blur_radius=10, color=ft.colors.with_opacity(0.04, "black"), offset=ft.Offset(0, 4)))
    
    bloque_semaforo = ft.Container(content=ft.Column([ft.Text("Estado Poblacional", size=14, weight="bold", color="#2c3e50"), semaforo_ui], alignment=ft.MainAxisAlignment.START), expand=3, bgcolor="white", padding=15, border_radius=12, height=340, border=ft.border.only(top=ft.border.BorderSide(3, "#bdc3c7")), shadow=ft.BoxShadow(blur_radius=10, color=ft.colors.with_opacity(0.04, "black"), offset=ft.Offset(0, 4)))
    
    bloque_tabla = ft.Container(content=ft.Column([txt_titulo_tabla, ft.Container(content=tabla_pacientes, expand=True)]), expand=5, bgcolor="white", padding=15, border_radius=12, height=340, border=ft.border.only(top=ft.border.BorderSide(3, COLOR_ALARMA)), shadow=ft.BoxShadow(blur_radius=10, color=ft.colors.with_opacity(0.04, "black"), offset=ft.Offset(0, 4)))

    actualizar_datos(fecha_actual)

    # --- ENSAMBLAJE FINAL DEL DASHBOARD ---
    return ft.Container(
        content=ft.Column([
            ft.Row([
                ft.Text("Dashboard Epidemiológico", size=22, weight="bold", color="#1f3b5c"),
                ft.Row([ft.Icon(ft.icons.HISTORY, color="#7f8c8d", size=20), ft.Text("Consultar fecha:", size=14, weight="bold", color="#7f8c8d"), btn_fecha], spacing=10, alignment=ft.MainAxisAlignment.END)
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Container(height=10),
            
            # --- LAS TARJETAS COMPACTAS ---
            ft.Row([
                tarjeta("PACIENTES CONTROLADOS", txt_controlados, "HbA1c < 7% (Estables)", ft.icons.CHECK_CIRCLE, COLOR_CONTROLADO, "#E8F5E9"),
                tarjeta("PACIENTES EN RIESGO", txt_riesgo, "HbA1c 7-9% (Precaución)", ft.icons.WARNING, COLOR_RIESGO, "#FFF8E1"),
                tarjeta("NO CONTROLADOS", txt_no_controlados, "HbA1c > 9% (Alarma Crítica)", ft.icons.DANGEROUS, COLOR_ALARMA, "#FFEBEE"),
                tarjeta("TOTAL PACIENTES", txt_total, "Población Empadronada", ft.icons.PEOPLE, COLOR_INFO, "#E3F2FD")
            ], spacing=15),
            
            ft.Container(height=10), 
            ft.Row([bloque_lineal, bloque_semaforo, bloque_tabla], spacing=15)
        ], expand=True), padding=25, expand=True, bgcolor="#f4f6f9"
    )