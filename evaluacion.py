import flet as ft
from datetime import datetime
import traceback
from logica_clinica import obtener_clasificacion_riesgo 

def crear_vista_evaluacion(page: ft.Page, supabase, id_sede):
    # --- ESTILO CORPORATIVO ---
    style_f = {
        "height": 35, "text_size": 12, "color": "#2c3e50", "bgcolor": "white", 
        "border_color": "#e0e4e8", "focused_border_color": "#4a90e2", 
        "label_style": ft.TextStyle(size=11, color="#7f8c8d"), "content_padding": 10
    }
    editing_id = ft.Text("") 
    
    # Textos de solo lectura para identificar al paciente en el panel
    lbl_nombre_paciente = ft.Text("Seleccione un paciente", size=15, weight="bold", color="#1f3b5c")
    lbl_dni_paciente = ft.Text("DNI: -", size=12, color="#7f8c8d")

    # --- CAMPOS CLÍNICOS ---
    txt_hba1c = ft.TextField(label="HbA1c (%)", **style_f)
    sw_pie = ft.Switch(scale=0.75, active_color="#3ecf8e")
    sw_med = ft.Switch(scale=0.75, active_color="#3ecf8e")
    sw_dieta = ft.Switch(scale=0.75, active_color="#3ecf8e")
    sw_act = ft.Switch(scale=0.75, active_color="#3ecf8e")

    # =========================================================
    # MODAL DEL HISTORIAL CLÍNICO
    # =========================================================
    lista_historial = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO, height=300)
        
    def cerrar_modal_historial(e=None):
        modal_historial.open = False
        page.update()

    modal_historial = ft.AlertDialog(
        title=ft.Row([
            ft.Text("Historial de Glicemia", size=16, weight="bold", color="#1f3b5c"), 
            ft.IconButton(ft.icons.CLOSE, icon_size=18, on_click=cerrar_modal_historial)
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        content=ft.Container(lista_historial, width=350),
        shape=ft.RoundedRectangleBorder(radius=10)
    )

    def abrir_modal_historial():
        lista_historial.controls.clear()
        lista_historial.controls.append(ft.ProgressBar(color="#a38cf4"))
        page.dialog = modal_historial
        modal_historial.open = True
        page.update()

        try:
            res = supabase.table("monitoreo_glicemia").select("*").eq("id_paciente", editing_id.value).order("created_at", desc=True).execute()
            datos_historial = res.data if hasattr(res, 'data') else (res["data"] if isinstance(res, dict) and "data" in res else [])
            
            lista_historial.controls.clear()
            if not datos_historial:
                lista_historial.controls.append(ft.Text("No hay registros previos de glicemia para este paciente.", color="#7f8c8d", italic=True, size=12))
            else:
                for d in datos_historial:
                    fecha = str(d.get("fecha_control", "")).split("T")[0]
                    glic = d.get("glicemia", "-")
                    momento = d.get("momento_dia", "N/A")
                    clasif = d.get("clasificacion", "Estable")
                    
                    color_clas = "#e74c3c" if clasif == "Alarma" else ("#f39c12" if clasif == "Riesgo" else "#27ae60")
                    
                    item = ft.Container(
                        content=ft.Row([
                            ft.Column([
                                ft.Text(fecha, size=13, weight="bold", color="#1f3b5c"),
                                ft.Text(momento, size=11, color="#7f8c8d")
                            ], spacing=2),
                            ft.Row([
                                ft.Text(f"{glic} mg/dL", size=15, weight="bold", color=color_clas),
                                ft.Icon(ft.icons.CIRCLE, size=10, color=color_clas)
                            ], spacing=5)
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                        padding=12, border_radius=8, border=ft.border.all(1, "#e0e4e8"), bgcolor="#f8f9fa"
                    )
                    lista_historial.controls.append(item)
        except Exception as e:
            lista_historial.controls.clear()
            lista_historial.controls.append(ft.Text(f"Error al cargar historial.", color="red"))
        
        page.update()

    # --- MODAL GLICEMIA (EL ORIGINAL PARA REGISTRAR) ---
    txt_glicemia_modal = ft.TextField(label="Glicemia (mg/dL)", height=35, text_size=12, content_padding=10)
    dd_momento_modal = ft.Dropdown(label="Momento", height=35, text_size=12, content_padding=10, options=[ft.dropdown.Option("Ayunas"), ft.dropdown.Option("Postprandial")])

    def cerrar_modal_glicemia(e=None):
        modal_glicemia.open = False
        page.update()

    def guardar_glicemia_modal(e):
        try:
            val = int(txt_glicemia_modal.value or 0)
            clasif = obtener_clasificacion_riesgo(glicemia=val)
            fecha_hoy = datetime.now().strftime("%Y-%m-%d")
            
            supabase.table("monitoreo_glicemia").insert({
                "id_paciente": editing_id.value, 
                "glicemia": val,
                "clasificacion": clasif, 
                "momento_dia": dd_momento_modal.value,
                "fecha_control": fecha_hoy
            }).execute()
            
            try:
                supabase.table("pacientes").update({"ultima_atencion": fecha_hoy}).eq("id", editing_id.value).execute()
            except Exception as ex_upd:
                print(f"Aviso BD: No se pudo actualizar 'ultima_atencion': {ex_upd}")
            
            cerrar_modal_glicemia()
            fetch_data() 
            
            page.snack_bar = ft.SnackBar(ft.Text("Control de Glicemia registrado", color="white", weight="bold"), bgcolor="#3ecf8e")
            page.snack_bar.open = True
            page.update()
            
        except Exception as ex: 
            page.snack_bar = ft.SnackBar(ft.Text(f"Error al registrar: {ex}", color="white", weight="bold"), bgcolor="#e74c3c")
            page.snack_bar.open = True
            page.update()

    modal_glicemia = ft.AlertDialog(
        title=ft.Row([ft.Text("Registrar Control", size=14, weight="bold"), ft.IconButton(ft.icons.CLOSE, icon_size=18, on_click=cerrar_modal_glicemia)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        content=ft.Container(ft.Column([txt_glicemia_modal, dd_momento_modal], tight=True, spacing=15), width=250),
        actions=[ft.Row([ft.TextButton("Cancelar", on_click=cerrar_modal_glicemia), ft.ElevatedButton("Guardar", bgcolor="#f1c40f", color="white", on_click=guardar_glicemia_modal)], alignment=ft.MainAxisAlignment.END)],
        shape=ft.RoundedRectangleBorder(radius=10)
    )

    def abrir_modal_glicemia():
        page.dialog = modal_glicemia
        modal_glicemia.open = True
        page.update()

    # --- LÓGICA DE EVALUACIÓN CLÍNICA ---
    def guardar_evaluacion(e):
        try:
            datos_clinicos = {
                "hba1c": float(str(txt_hba1c.value).replace("%", "") or 0), 
                "pie_diabetico": sw_pie.value,
                "toma_medicacion": sw_med.value, 
                "cumple_dieta": sw_dieta.value,
                "actividad_fisica": sw_act.value
            }
            supabase.table("pacientes").update(datos_clinicos).eq("id", editing_id.value).execute()
            cerrar_panel()
            fetch_data()
            page.snack_bar = ft.SnackBar(ft.Text("Evaluación Clínica Actualizada", color="white", weight="bold"), bgcolor="#3ecf8e")
            page.snack_bar.open = True
        except Exception as ex: 
            print(f"Error al guardar evaluación: {ex}")
        page.update()

    def abrir_panel(r):
        editing_id.value = str(r['id'])
        lbl_nombre_paciente.value = r.get("nombres", "Desconocido").upper()
        lbl_dni_paciente.value = f"DNI: {r.get('dni', '')} | Edad: {r.get('edad', '')} | Sexo: {r.get('sexo', '')}"
        
        txt_hba1c.value = str(r.get("hba1c", "0"))
        sw_pie.value = r.get("pie_diabetico", False)
        sw_med.value = r.get("toma_medicacion", False)
        sw_dieta.value = r.get("cumple_dieta", False)
        sw_act.value = r.get("actividad_fisica", False)
        
        side_panel.right = 20 
        page.update()

    def cerrar_panel(e=None):
        side_panel.right = -350 
        page.update()

    # --- TABLA Y CONTENEDORES ---
    def col_header(texto, ancho): return ft.DataColumn(ft.Container(ft.Text(texto, size=11, weight="bold", color="#7f8c8d"), width=ancho))

    tabla_evaluacion = ft.DataTable(
        heading_row_color="#f8f9fa", data_row_max_height=55, divider_thickness=1, column_spacing=20,
        columns=[
            col_header("ALERTA", 50),
            col_header("DNI", 70), 
            col_header("NOMBRES", 180), 
            col_header("EDAD", 40),
            col_header("HbA1c", 50), 
            col_header("ÚLTIMO CONTROL", 100),
            col_header("GLICEMIA", 70),
            col_header("ADHERENCIA", 85),
            col_header("ACCIÓN", 100), # Ajustado el ancho para el nuevo botón compacto
        ], rows=[]
    )

    # --- CONTADORES KPI ---
    lbl_criticos = ft.Text("0", size=22, weight="bold", color="#d32f2f")
    lbl_pendientes = ft.Text("0", size=22, weight="bold", color="#f1c40f")

    def crear_tarjeta_kpi(titulo, valor_control, icono, color_tema, bgcolor, border_color):
        return ft.Container(
            content=ft.Row([
                ft.Container(content=ft.Icon(icono, color=color_tema, size=24), padding=12, bgcolor=ft.colors.with_opacity(0.1, color_tema), border_radius=8),
                ft.Column([
                    ft.Text(titulo, size=10, color="#7f8c8d", weight="bold"),
                    valor_control
                ], spacing=0, alignment=ft.MainAxisAlignment.CENTER)
            ]),
            width=260, height=75,
            bgcolor=bgcolor, padding=10, border_radius=10, 
            border=ft.border.all(1, border_color)
        )

    dashboard_resumen = ft.Row([
        crear_tarjeta_kpi("RIESGO ALTO (HbA1c ≥ 10%)", lbl_criticos, ft.icons.WARNING_ROUNDED, "#d32f2f", "#fdf2f2", "#fde8e8"),
        crear_tarjeta_kpi("FICHAS PENDIENTES / ALERTA", lbl_pendientes, ft.icons.NOTIFICATION_IMPORTANT_ROUNDED, "#f1c40f", "#fefaf0", "#fef3d6"),
    ], spacing=15, alignment=ft.MainAxisAlignment.START) 

    # --- FUNCIÓN DE CARGA ---
    def fetch_data():
        try:
            es_demo = not id_sede or str(id_sede) == "None"
            if es_demo: res = supabase.table("pacientes").select("*").execute()
            else: res = supabase.table("pacientes").select("*").eq("id_establecimiento", id_sede).execute()
            
            datos_pacientes = res.data if hasattr(res, 'data') and res.data else (res["data"] if isinstance(res, dict) and "data" in res else [])

            try:
                res_gl = supabase.table("monitoreo_glicemia").select("id_paciente, glicemia").order("created_at", desc=True).execute()
                data_gl = res_gl.data if hasattr(res_gl, 'data') else (res_gl["data"] if isinstance(res_gl, dict) and "data" in res_gl else [])
                dict_glicemias = {}
                for g in data_gl:
                    pid = g.get("id_paciente")
                    if pid and pid not in dict_glicemias:
                        dict_glicemias[pid] = g.get("glicemia")
            except:
                dict_glicemias = {}

            tabla_evaluacion.rows.clear()
            criticos_count = 0
            pendientes_count = 0
            fecha_hoy_str = datetime.now().strftime("%Y-%m-%d")

            for r in datos_pacientes:
                try: val = float(r.get("hba1c") or 0.0)
                except: val = 0.0
                
                color_hba = "#d32f2f" if val >= 10 else "#2c3e50"
                if val >= 10: criticos_count += 1

                ultima_fecha = r.get("ultima_atencion")
                texto_control = "Sin controles"
                color_control = "#e74c3c"
                icon_alerta = ft.Icon(ft.icons.ERROR_OUTLINE, color="#e74c3c", size=18)
                
                if ultima_fecha and str(ultima_fecha).strip() not in ["None", ""]:
                    fecha_limpia = str(ultima_fecha).split("T")[0].strip()
                    if fecha_limpia == fecha_hoy_str:
                        texto_control = "Atendido hoy"
                        color_control = "#27ae60"
                        icon_alerta = ft.Icon(ft.icons.CHECK_CIRCLE, color="#27ae60", size=18)
                    else:
                        pendientes_count += 1
                        try:
                            dias = max(0, (datetime.now() - datetime.strptime(fecha_limpia, "%Y-%m-%d")).days)
                            texto_control = f"Hace {dias} días"
                            if dias > 30:
                                texto_control += " (Inasistente)"
                                color_control = "#e74c3c"
                                icon_alerta = ft.Icon(ft.icons.ERROR_OUTLINE, color="#e74c3c", size=18)
                            else:
                                color_control = "#7f8c8d"
                                icon_alerta = ft.Icon(ft.icons.WARNING_AMBER_ROUNDED, color="#f1c40f", size=18)
                        except: texto_control = "Fecha Inválida"
                else:
                    pendientes_count += 1

                val_glicemia = dict_glicemias.get(r.get("id"), "-")
                texto_glicemia = f"{val_glicemia}" if val_glicemia != "-" else "S/R"
                color_glicemia = "#1f3b5c" 
                
                if val_glicemia != "-":
                    try:
                        g_num = float(val_glicemia)
                        if g_num >= 200: color_glicemia = "#e74c3c" 
                        elif g_num >= 140: color_glicemia = "#f39c12" 
                        else: color_glicemia = "#27ae60" 
                    except: pass

                adh_med = r.get("toma_medicacion", False)
                adh_dieta = r.get("cumple_dieta", False)
                adh_act = r.get("actividad_fisica", False)
                
                row_adherencia = ft.Row([
                    ft.Icon(ft.icons.MEDICATION, size=15, color="#4caf50" if adh_med else "#bdc3c7", tooltip="Medicación"),
                    ft.Icon(ft.icons.RESTAURANT, size=15, color="#4caf50" if adh_dieta else "#bdc3c7", tooltip="Dieta"),
                    ft.Icon(ft.icons.DIRECTIONS_RUN, size=15, color="#4caf50" if adh_act else "#bdc3c7", tooltip="Actividad Física")
                ], spacing=3)

                # --- NUEVO BOTÓN EVALUAR ULTRA-COMPACTO Y MINIMALISTA ---
                btn_evaluar = ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.icons.MEDICAL_SERVICES_OUTLINED, size=14, color="#a38cf4"),
                        ft.Text("Evaluar", size=11, weight="bold", color="#a38cf4")
                    ], spacing=4, alignment=ft.MainAxisAlignment.CENTER),
                    padding=ft.padding.symmetric(horizontal=8, vertical=5),
                    border_radius=6,
                    border=ft.border.all(1, ft.colors.with_opacity(0.3, "#a38cf4")),
                    bgcolor="transparent",
                    ink=True, # Le da el efecto visual de "clic"
                    on_click=lambda e, r=r: abrir_panel(r)
                )

                tabla_evaluacion.rows.append(ft.DataRow(cells=[
                    ft.DataCell(icon_alerta),
                    ft.DataCell(ft.Text(str(r.get("dni", "")), size=12)),
                    ft.DataCell(ft.Text(str(r.get("nombres", "")).upper(), size=12)),
                    ft.DataCell(ft.Text(str(r.get("edad", "-")), size=12)),
                    ft.DataCell(ft.Text(f"{val}%", size=12, weight="bold", color=color_hba)), 
                    ft.DataCell(ft.Text(texto_control, size=12, color=color_control, weight="bold")),
                    ft.DataCell(ft.Text(texto_glicemia, size=12, weight="bold", color=color_glicemia)), 
                    ft.DataCell(row_adherencia), 
                    ft.DataCell(btn_evaluar),    
                ]))
            
            lbl_criticos.value = str(criticos_count)
            lbl_pendientes.value = str(pendientes_count)
            page.update()
            
        except Exception as ex:
            print(f"Error cargando evaluación: {ex}")

    contenedor_grilla = ft.Container(content=ft.Column([tabla_evaluacion], scroll=ft.ScrollMode.AUTO), bgcolor="white", border_radius=12, border=ft.border.all(1, "#e0e4e8"), shadow=ft.BoxShadow(blur_radius=8, color=ft.colors.with_opacity(0.08, "#000000"), offset=ft.Offset(0, 3)), expand=True, padding=10)

    btn_ver_historial = ft.OutlinedButton("⏱️ Ver Historial Clínico", width=float("inf"), style=ft.ButtonStyle(color="#1f3b5c", shape=ft.RoundedRectangleBorder(radius=8)), on_click=lambda e: abrir_modal_historial())

    side_panel = ft.Container(
        content=ft.Column([
            ft.Row([ft.Text("Evaluación Clínica", weight="bold", size=14, color="#1f3b5c"), ft.IconButton(ft.icons.CLOSE, icon_size=18, on_click=cerrar_panel)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Container(content=ft.Column([lbl_nombre_paciente, lbl_dni_paciente, ft.Container(height=5), btn_ver_historial], spacing=2), padding=ft.padding.only(bottom=10)),
            
            ft.ElevatedButton("Registrar Glicemia", icon=ft.icons.ADD_CHART, bgcolor="#f1c40f", color="white", width=float("inf"), on_click=lambda e: abrir_modal_glicemia()),
            ft.Divider(height=15, color="#e0e4e8"),
            
            ft.Container(content=ft.Column([
                ft.Text("Actualizar Estado Clínico", weight="bold", size=12, color="#a38cf4"), 
                txt_hba1c, 
                ft.Row([ft.Text("¿Pie Diabético?", size=11, expand=True), sw_pie], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), 
                ft.Divider(height=10, color="transparent"), 
                ft.Text("Nivel de Adherencia", weight="bold", size=12, color="#a38cf4"), 
                ft.Row([ft.Text("¿Medicación?", size=11, expand=True), sw_med], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), 
                ft.Row([ft.Text("¿Dieta?", size=11, expand=True), sw_dieta], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), 
                ft.Row([ft.Text("¿Actividad?", size=11, expand=True), sw_act], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
            ], spacing=5), padding=15, border_radius=10, border=ft.border.all(1, "#e0e4e8"), bgcolor="#fdfdfe"),
            
            ft.ElevatedButton("Guardar Evaluación", bgcolor="#a38cf4", color="white", width=float("inf"), on_click=guardar_evaluacion),
            ft.OutlinedButton("Generar Ficha Epidemiológica", icon=ft.icons.DESCRIPTION, width=float("inf"), style=ft.ButtonStyle(color="#1f3b5c"))
        ], scroll=ft.ScrollMode.AUTO, spacing=8), 
        width=320, bgcolor="white", padding=20, border_radius=20, 
        shadow=ft.BoxShadow(blur_radius=25, spread_radius=5, color=ft.colors.with_opacity(0.2, "black"), offset=ft.Offset(0, 10)), 
        right=-350, top=20, bottom=20, animate_position=ft.Animation(400, "decelerate") 
    )

    card_tabla = ft.Container(
        content=ft.Column([
            ft.Row([ft.Icon(ft.icons.MEDICAL_INFORMATION, color="#a38cf4"), ft.Text("MÓDULO DE EVALUACIÓN CLÍNICA", weight="bold", color="#1f3b5c", size=16)]),
            dashboard_resumen, 
            ft.Container(height=5), 
            contenedor_grilla 
        ], spacing=15),
        bgcolor="white", border_radius=15, padding=25, expand=True, shadow=ft.BoxShadow(blur_radius=15, color=ft.colors.with_opacity(0.04, "black"), offset=ft.Offset(0, 4))
    )

    fetch_data()
    return ft.Container(content=ft.Stack([ft.Container(content=card_tabla, top=0, left=0, right=0, bottom=0, padding=20), side_panel]), bgcolor="#f4f6f9", expand=True)