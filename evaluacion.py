import flet as ft
from datetime import datetime
import traceback

def crear_vista_evaluacion(page: ft.Page, supabase, id_sede):
    style_f = {
        "height": 35, "text_size": 11, "color": "#2c3e50", "bgcolor": "white", 
        "border_color": "#e0e4e8", "focused_border_color": "#4a90e2", 
        "label_style": ft.TextStyle(size=10, color="#7f8c8d"), "content_padding": 10
    }
    editing_id = ft.Text("") 
    editing_hist_id = ft.Text("") 
    
    lbl_nombre_paciente = ft.Text("Seleccione paciente", size=15, weight="bold", color="#1f3b5c")
    lbl_dni_paciente = ft.Text("DNI: -", size=12, color="#7f8c8d")

    # --- 1. CLÍNICA Y VITALES BÁSICOS ---
    dd_condicion = ft.Dropdown(label="Condición", options=[ft.dropdown.Option("Nuevo (DX)"), ft.dropdown.Option("Cont. (REP)")], expand=1, **style_f)
    txt_hba1c = ft.TextField(label="HbA1c (%)", expand=1, **style_f)
    txt_pa = ft.TextField(label="Presión (PA)", expand=1, **style_f)
    
    # --- 2. ANTECEDENTES ---
    sw_antecedentes = ft.Switch(label="Presenta Antecedentes", scale=0.8, active_color="#e74c3c")
    txt_desc_antecedentes = ft.TextField(label="Descripción de antecedentes", multiline=True, min_lines=2, max_lines=3, text_size=11, border_color="#e0e4e8", focused_border_color="#4a90e2")
    
    # --- 3. TRATAMIENTO FARMACOLÓGICO ---
    rg_tratamiento = ft.RadioGroup(
        content=ft.Row([
            ft.Radio(value="si", label="Sí, sigue tratamiento", active_color="#27ae60"),
            ft.Radio(value="no", label="No sigue tratamiento", active_color="#e74c3c")
        ]), value="si"
    )
    
    txt_tratamiento = ft.TextField(
        label="Tratamiento Prescrito (Receta)", 
        multiline=True, 
        min_lines=4, 
        max_lines=7, 
        text_size=11, 
        border_color="#e0e4e8", 
        focused_border_color="#4a90e2"
    )

    # =======================================================
    # SISTEMA DE IMPRESIÓN DE RECETA (CORREGIDO)
    # =======================================================
    lbl_print_paciente = ft.Text("", size=12, weight="bold", color="#2c3e50")
    lbl_print_fecha = ft.Text("", size=12, color="#7f8c8d")
    txt_print_receta = ft.Text("", size=12, color="#2c3e50")

    def cerrar_impresion(e):
        modal_impresion.open = False
        page.update()

    def confirmar_impresion(e):
        modal_impresion.open = False
        page.snack_bar = ft.SnackBar(ft.Text("Enviando documento a la impresora local...", color="white", weight="bold"), bgcolor="#27ae60")
        page.snack_bar.open = True
        page.update()

    modal_impresion = ft.AlertDialog(
        shape=ft.RoundedRectangleBorder(radius=10),
        content_padding=0,
        content=ft.Container(
            width=400, bgcolor="white", border_radius=10,
            content=ft.Column([
                ft.Container(
                    padding=20, bgcolor="#1f3b5c", border_radius=10,
                    content=ft.Row([ft.Icon(ft.icons.LOCAL_HOSPITAL, color="white", size=24), ft.Text("RECETA MÉDICA", size=16, weight="bold", color="white")], alignment=ft.MainAxisAlignment.CENTER)
                ),
                ft.Container(
                    padding=20,
                    content=ft.Column([
                        ft.Row([ft.Text("Paciente:", weight="bold", size=11, color="#7f8c8d", width=60), lbl_print_paciente]),
                        ft.Row([ft.Text("Médico:", weight="bold", size=11, color="#7f8c8d", width=60), ft.Text("Dr. Turno Actual", size=12, weight="bold", color="#2c3e50")]),
                        ft.Row([ft.Text("Fecha:", weight="bold", size=11, color="#7f8c8d", width=60), lbl_print_fecha]),
                        ft.Divider(height=20, color="#e0e4e8"),
                        ft.Text("Rx (Prescripción):", weight="bold", size=14, color="#a38cf4"),
                        
                        # CORRECCIÓN AQUÍ: Se cambió min_height=120 por height=120
                        ft.Container(
                            content=txt_print_receta, padding=15, bgcolor="#f8f9fa", border_radius=5, border=ft.border.all(1, "#e0e4e8"), width=float("inf"), height=120
                        ),
                        
                        ft.Container(height=10),
                        ft.Row([
                            ft.TextButton("Cerrar", on_click=cerrar_impresion),
                            ft.ElevatedButton("Imprimir Documento", icon=ft.icons.PRINT, bgcolor="#a38cf4", color="white", on_click=confirmar_impresion)
                        ], alignment=ft.MainAxisAlignment.END)
                    ], spacing=8)
                )
            ], tight=True, spacing=0)
        )
    )

    def abrir_vista_impresion(e):
        if not txt_tratamiento.value or txt_tratamiento.value.strip() == "":
            page.snack_bar = ft.SnackBar(ft.Text("No hay tratamiento prescrito para imprimir.", color="white", weight="bold"), bgcolor="#f39c12")
            page.snack_bar.open = True
            page.update()
            return
            
        lbl_print_paciente.value = lbl_nombre_paciente.value
        lbl_print_fecha.value = datetime.now().strftime("%d/%m/%Y %H:%M")
        txt_print_receta.value = txt_tratamiento.value
        page.dialog = modal_impresion
        modal_impresion.open = True
        page.update()

    btn_imprimir_receta = ft.ElevatedButton("Vista de Impresión", icon=ft.icons.PRINT, color="#1f3b5c", bgcolor="#f4f6f9", height=30, on_click=abrir_vista_impresion)

    # --- LÓGICA DE GUARDADO DE NUEVO HISTORIAL ---
    def guardar_evaluacion(e):
        try:
            datos_clinicos = {
                "id_paciente": editing_id.value,
                "condicion_atencion": dd_condicion.value or "Cont. (REP)",
                "hba1c": float(str(txt_hba1c.value).replace("%", "") or 0), 
                "presion_arterial": txt_pa.value,
                "antecedentes_familiares": sw_antecedentes.value,
                "descripcion_antecedentes": txt_desc_antecedentes.value,
                "sigue_tratamiento": True if rg_tratamiento.value == "si" else False,
                "tratamiento_prescrito": txt_tratamiento.value,
                "profesional_nombre": "Dr. Turno Actual",
                "fecha_evaluacion": datetime.now().strftime("%Y-%m-%d")
            }
            supabase.table("historial_evaluaciones").insert(datos_clinicos).execute()
            side_panel.right = -480; page.update()
            fetch_data()
            page.snack_bar = ft.SnackBar(ft.Text("Nueva evaluación registrada en el historial", color="white", weight="bold"), bgcolor="#3ecf8e")
            page.snack_bar.open = True
        except Exception as ex: 
            print(ex); page.snack_bar = ft.SnackBar(ft.Text("Error al guardar datos. Revisa la base de datos.", color="white"), bgcolor="#e74c3c"); page.snack_bar.open = True
        page.update()

    def abrir_panel(r, r_hist):
        editing_id.value = str(r['id'])
        lbl_nombre_paciente.value = f"{r.get('apellidos', '')}, {r.get('nombres', '')}".upper()
        lbl_dni_paciente.value = f"DNI: {r.get('dni', '')}"
        
        dd_condicion.value = r_hist.get("condicion_atencion", "Cont. (REP)")
        txt_pa.value = r_hist.get("presion_arterial", "")
        txt_hba1c.value = str(r_hist.get("hba1c", "0"))
        
        sw_antecedentes.value = r_hist.get("antecedentes_familiares", False)
        txt_desc_antecedentes.value = r_hist.get("descripcion_antecedentes", "")
        
        rg_tratamiento.value = "si" if r_hist.get("sigue_tratamiento", True) else "no"
        txt_tratamiento.value = r_hist.get("tratamiento_prescrito", "")
        
        side_panel.right = 20 
        page.update()

    def cerrar_panel(e=None): side_panel.right = -480; page.update()

    side_panel = ft.Container(
        content=ft.Column([
            ft.Row([ft.Text("Nueva Evaluación", weight="bold", size=15, color="#1f3b5c"), ft.IconButton(ft.icons.CLOSE, icon_size=18, on_click=cerrar_panel)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Column([lbl_nombre_paciente, lbl_dni_paciente], spacing=0),
            ft.Divider(height=10, color="#e0e4e8"),
            ft.Container(
                content=ft.Column([
                    ft.Text("1. CLÍNICA Y VITALES", weight="bold", size=10, color="#a38cf4"),
                    ft.Row([dd_condicion, txt_hba1c, txt_pa], spacing=10),
                    
                    ft.Divider(height=5, color="transparent"),
                    ft.Text("2. ANTECEDENTES", weight="bold", size=10, color="#a38cf4"),
                    sw_antecedentes,
                    txt_desc_antecedentes,
                    
                    ft.Divider(height=5, color="transparent"),
                    ft.Text("3. TRATAMIENTO FARMACOLÓGICO", weight="bold", size=10, color="#a38cf4"),
                    ft.Container(content=rg_tratamiento, padding=ft.padding.symmetric(horizontal=5)),
                    txt_tratamiento,
                    ft.Row([btn_imprimir_receta], alignment=ft.MainAxisAlignment.END), 
                    
                ], spacing=8, scroll=ft.ScrollMode.AUTO), expand=True 
            ),
            ft.Divider(height=5, color="#e0e4e8"),
            ft.ElevatedButton("Guardar al Historial", bgcolor="#a38cf4", color="white", width=float("inf"), height=45, on_click=guardar_evaluacion),
        ], spacing=5), width=480, bgcolor="white", padding=20, border_radius=20, shadow=ft.BoxShadow(blur_radius=25, color=ft.colors.with_opacity(0.2, "black"), offset=ft.Offset(0, 10)), right=-500, top=15, bottom=15, animate_position=ft.Animation(400, "decelerate") 
    )

    def col_header(texto, ancho): return ft.DataColumn(ft.Container(ft.Text(texto, size=10, weight="bold", color="#7f8c8d"), width=ancho))
    
    tabla_evaluacion = ft.DataTable(
        heading_row_color="#f8f9fa", data_row_max_height=55, divider_thickness=1, column_spacing=15,
        columns=[
            col_header("ALERTA", 40), col_header("DNI", 60), col_header("PACIENTE", 180), col_header("EDAD", 40),
            col_header("CONDICIÓN", 70), col_header("HbA1c", 50), col_header("P.A.", 60), 
            col_header("ÚLTIMA EVAL.", 90), col_header("GLICEMIA", 60), col_header("TRATAMIENTO", 150),
            col_header("ACCIÓN", 90),
        ], rows=[]
    )

    lbl_criticos = ft.Text("0", size=22, weight="bold", color="#d32f2f")
    lbl_pendientes = ft.Text("0", size=22, weight="bold", color="#f1c40f")

    def crear_tarjeta_kpi(titulo, valor_control, icono, color_tema, bgcolor, border_color):
        return ft.Container(content=ft.Row([ft.Container(content=ft.Icon(icono, color=color_tema, size=24), padding=12, bgcolor=ft.colors.with_opacity(0.1, color_tema), border_radius=8), ft.Column([ft.Text(titulo, size=10, color="#7f8c8d", weight="bold"), valor_control], spacing=0, alignment=ft.MainAxisAlignment.CENTER)]), width=260, height=75, bgcolor=bgcolor, padding=10, border_radius=10, border=ft.border.all(1, border_color))

    dashboard_resumen = ft.Row([
        crear_tarjeta_kpi("RIESGO ALTO (HbA1c ≥ 9% o Alarma)", lbl_criticos, ft.icons.WARNING_ROUNDED, "#d32f2f", "#fdf2f2", "#fde8e8"),
        crear_tarjeta_kpi("FICHAS PENDIENTES / ALERTA", lbl_pendientes, ft.icons.NOTIFICATION_IMPORTANT_ROUNDED, "#f1c40f", "#fefaf0", "#fef3d6"),
    ], spacing=15, alignment=ft.MainAxisAlignment.START) 

    def fetch_data():
        try:
            es_demo = not id_sede or str(id_sede) == "None"
            if es_demo: res_pac = supabase.table("pacientes").select("*").execute()
            else: res_pac = supabase.table("pacientes").select("*").eq("id_establecimiento", id_sede).execute()
            
            res_hist = supabase.table("historial_evaluaciones").select("*").order("created_at", desc=True).execute()
            res_gl = supabase.table("monitoreo_glicemia").select("id_paciente, glicemia, clasificacion").order("created_at", desc=True).execute()
            
            dict_hist = {}
            if hasattr(res_hist, 'data') and res_hist.data:
                for h in res_hist.data:
                    pid = str(h["id_paciente"])
                    if pid not in dict_hist: dict_hist[pid] = h 
                    
            dict_glicemias = {}
            if hasattr(res_gl, 'data') and res_gl.data:
                for g in res_gl.data:
                    pid = str(g.get("id_paciente"))
                    if pid not in dict_glicemias: dict_glicemias[pid] = g

            tabla_evaluacion.rows.clear()
            criticos_count = pendientes_count = 0
            fecha_hoy_str = datetime.now().strftime("%Y-%m-%d")

            for r in res_pac.data:
                pid = str(r.get("id"))
                r_hist = dict_hist.get(pid, {}) 
                
                val = float(r_hist.get("hba1c") or 0.0)
                g_data = dict_glicemias.get(pid, {})
                val_glicemia = g_data.get("glicemia", "-")
                clas_glicemia = g_data.get("clasificacion", "Estable")
                texto_glicemia = f"{val_glicemia}" if val_glicemia != "-" else "S/R"

                if val >= 9.0 or clas_glicemia == "Alarma": criticos_count += 1
                color_hba = "#d32f2f" if val >= 9.0 else "#2c3e50"

                ultima_fecha = r_hist.get("fecha_evaluacion")
                texto_control, color_control, icon_alerta = "Sin controles", "#e74c3c", ft.Icon(ft.icons.ERROR_OUTLINE, color="#e74c3c", size=18)
                
                if ultima_fecha:
                    fecha_limpia = str(ultima_fecha).split("T")[0].strip()
                    if fecha_limpia == fecha_hoy_str:
                        texto_control, color_control, icon_alerta = "Atendido hoy", "#27ae60", ft.Icon(ft.icons.CHECK_CIRCLE, color="#27ae60", size=18)
                    else:
                        pendientes_count += 1
                        try:
                            dias = max(0, (datetime.now() - datetime.strptime(fecha_limpia, "%Y-%m-%d")).days)
                            texto_control = f"Hace {dias} días"
                            if dias > 30: texto_control += " (Inasistente)"; color_control, icon_alerta = "#e74c3c", ft.Icon(ft.icons.ERROR_OUTLINE, color="#e74c3c", size=18)
                            else: color_control, icon_alerta = "#7f8c8d", ft.Icon(ft.icons.WARNING_AMBER_ROUNDED, color="#f1c40f", size=18)
                        except: pass
                else: pendientes_count += 1

                if val_glicemia != "-":
                    if clas_glicemia == "Alarma": color_glicemia = "#e74c3c"
                    elif clas_glicemia == "Riesgo": color_glicemia = "#f39c12"
                    else: color_glicemia = "#27ae60"
                else: color_glicemia = "#1f3b5c"

                btn_evaluar = ft.Container(content=ft.Row([ft.Icon(ft.icons.MEDICAL_SERVICES_OUTLINED, size=14, color="#a38cf4"), ft.Text("Evaluar", size=11, weight="bold", color="#a38cf4")], spacing=4, alignment=ft.MainAxisAlignment.CENTER), padding=ft.padding.symmetric(horizontal=8, vertical=5), border_radius=6, border=ft.border.all(1, ft.colors.with_opacity(0.3, "#a38cf4")), bgcolor="transparent", ink=True, on_click=lambda e, r=r, rh=r_hist: abrir_panel(r, rh))

                nombre_completo = f"{r.get('apellidos', '')}, {r.get('nombres', '')}".upper()
                trat_str = r_hist.get("tratamiento_prescrito", "S/R")

                tabla_evaluacion.rows.append(ft.DataRow(cells=[
                    ft.DataCell(icon_alerta), ft.DataCell(ft.Text(str(r.get("dni", "")), size=11)), ft.DataCell(ft.Text(nombre_completo, size=11)),
                    ft.DataCell(ft.Text(str(r.get("edad", "-")), size=11)), ft.DataCell(ft.Text(r_hist.get("condicion_atencion", "Nuevo"), size=11, weight="bold", color="#1f3b5c")), 
                    ft.DataCell(ft.Text(f"{val}%", size=11, weight="bold", color=color_hba)), ft.DataCell(ft.Text(r_hist.get("presion_arterial", "S/R"), size=11, color="#2c3e50")), 
                    ft.DataCell(ft.Text(texto_control, size=11, color=color_control, weight="bold")),
                    ft.DataCell(ft.Text(texto_glicemia, size=11, weight="bold", color=color_glicemia)), ft.DataCell(ft.Text(trat_str, size=10, color="#7f8c8d", max_lines=1, overflow=ft.TextOverflow.ELLIPSIS)), 
                    ft.DataCell(btn_evaluar),
                ]))
            
            lbl_criticos.value, lbl_pendientes.value = str(criticos_count), str(pendientes_count)
            page.update()
        except Exception as ex: print(f"Error cargando evaluación: {ex}")

    contenedor_grilla = ft.Container(content=ft.Column([ft.Row([tabla_evaluacion], scroll=ft.ScrollMode.ADAPTIVE)], scroll=ft.ScrollMode.AUTO), bgcolor="white", border_radius=12, border=ft.border.all(1, "#e0e4e8"), shadow=ft.BoxShadow(blur_radius=8, color=ft.colors.with_opacity(0.08, "#000000"), offset=ft.Offset(0, 3)), expand=True, padding=10)

    card_tabla = ft.Container(
        content=ft.Column([
            ft.Row([ft.Row([ft.Icon(ft.icons.MEDICAL_INFORMATION, color="#a38cf4"), ft.Text("MÓDULO DE EVALUACIÓN CLÍNICA", weight="bold", color="#1f3b5c", size=16)])], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            dashboard_resumen, ft.Container(height=5), contenedor_grilla 
        ], spacing=15), bgcolor="white", border_radius=15, padding=25, expand=True, shadow=ft.BoxShadow(blur_radius=15, color=ft.colors.with_opacity(0.04, "black"), offset=ft.Offset(0, 4))
    )

    fetch_data()
    return ft.Container(content=ft.Stack([ft.Container(content=card_tabla, top=0, left=0, right=0, bottom=0, padding=20), side_panel]), bgcolor="#f4f6f9", expand=True)