import flet as ft
from datetime import datetime
import traceback

def crear_vista_reportes(page: ft.Page, supabase, id_sede):
    
    # ==========================================
    # 0. EL GANCHO COMERCIAL (MENSAJE PRO)
    # ==========================================
    def mostrar_mensaje_pro(e):
        page.snack_bar = ft.SnackBar(
            content=ft.Row([
                ft.Icon(ft.icons.STAR, color="#f1c40f"),
                ft.Text("La exportación automática de formatos MINSA (Excel/PDF) es exclusiva de la versión PRO.", color="white", weight="bold")
            ]),
            bgcolor="#1f3b5c",
            duration=4000,
            behavior=ft.SnackBarBehavior.FLOATING,
            margin=20
        )
        page.snack_bar.open = True
        page.update()

    # ==========================================
    # 1. MODAL "DRILL-DOWN" (Detalle de Pacientes)
    # ==========================================
    tabla_detalle = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("DNI", size=11, weight="bold", color="#1f3b5c")),
            ft.DataColumn(ft.Text("PACIENTE", size=11, weight="bold", color="#1f3b5c")),
            ft.DataColumn(ft.Text("EDAD", size=11, weight="bold", color="#1f3b5c")),
            ft.DataColumn(ft.Text("HbA1c", size=11, weight="bold", color="#1f3b5c")),
            ft.DataColumn(ft.Text("ESTADO", size=11, weight="bold", color="#1f3b5c")),
        ],
        rows=[], column_spacing=15, heading_row_height=35, data_row_min_height=35, data_row_max_height=35,
    )

    lbl_titulo_modal = ft.Text("", size=14, weight="bold", color="#1f3b5c", expand=True)

    def cerrar_modal_detalle(e=None):
        modal_detalle.open = False
        page.update()

    modal_detalle = ft.AlertDialog(
        shape=ft.RoundedRectangleBorder(radius=15),
        content_padding=0,
        content=ft.Container(
            width=650,
            content=ft.Column([
                ft.Container(
                    padding=20, bgcolor="#f8f9fa", border=ft.border.only(bottom=ft.border.BorderSide(1, "#eeeeee")),
                    content=ft.Row([
                        ft.Icon(ft.icons.PEOPLE_ALT, color="#1f3b5c", size=20),
                        lbl_titulo_modal,
                        ft.Row([
                            ft.IconButton(icon=ft.icons.PICTURE_AS_PDF, icon_color="#e74c3c", icon_size=18, tooltip="Exportar Detalle a PDF (PRO)", on_click=mostrar_mensaje_pro),
                            ft.IconButton(icon=ft.icons.GRID_ON, icon_color="#27ae60", icon_size=18, tooltip="Exportar Detalle a Excel (PRO)", on_click=mostrar_mensaje_pro),
                        ], spacing=0),
                        ft.IconButton(ft.icons.CLOSE, icon_size=18, on_click=cerrar_modal_detalle, icon_color="#7f8c8d")
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                ),
                ft.Container(
                    padding=20,
                    content=ft.Column([
                        ft.Container(
                            content=ft.Column([tabla_detalle], scroll=ft.ScrollMode.AUTO),
                            height=300, 
                        )
                    ])
                )
            ], tight=True)
        )
    )

    def abrir_modal_detalle(grupo, pacientes):
        lbl_titulo_modal.value = f"Pacientes en el grupo: {grupo}"
        tabla_detalle.rows.clear()
        
        for p in pacientes:
            nombres = p.get("nombres", "").strip()
            apellidos = p.get("apellidos", "").strip()
            nombre_completo = f"{apellidos}, {nombres}" if apellidos else nombres
            dni = str(p.get("dni", "-"))
            edad = str(p.get("edad", "-"))
            try: hba1c = float(p.get("hba1c") or 0.0)
            except: hba1c = 0.0
            
            estado = "Controlado" if hba1c <= 7.0 else "No Controlado"
            color_hba = "#27ae60" if hba1c <= 7.0 else "#e74c3c"
            
            tabla_detalle.rows.append(ft.DataRow(cells=[
                ft.DataCell(ft.Text(dni, size=11, color="#2c3e50")),
                ft.DataCell(ft.Text(nombre_completo, size=11, color="#2c3e50")),
                ft.DataCell(ft.Text(edad, size=11, color="#2c3e50")),
                ft.DataCell(ft.Text(f"{hba1c}%", size=11, weight="bold", color=color_hba)),
                ft.DataCell(ft.Text(estado, size=11, color=color_hba, weight="bold")),
            ]))
        
        page.dialog = modal_detalle
        page.update()
        modal_detalle.open = True
        page.update()


    # ==========================================
    # 2. CONTROLES DE FILTRO
    # ==========================================
    meses = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
    mes_actual = meses[datetime.now().month - 1]
    
    dd_mes = ft.Dropdown(
        value=mes_actual,
        options=[ft.dropdown.Option(m) for m in meses],
        width=120, height=35, text_size=12, content_padding=10,
        border_color="#e0e4e8", focused_border_color="#00bcd4"
    )
    
    dd_anio = ft.Dropdown(
        value=str(datetime.now().year),
        options=[ft.dropdown.Option(str(y)) for y in range(2023, 2030)],
        width=85, height=35, text_size=12, content_padding=10,
        border_color="#e0e4e8", focused_border_color="#00bcd4"
    )

    btn_exportar = ft.ElevatedButton(
        content=ft.Row([ft.Icon(ft.icons.TABLE_VIEW, color="white", size=14), ft.Text("Exportar Formato MINSA", color="white", weight="bold", size=11)], spacing=5),
        bgcolor="#27ae60", height=35,
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6), padding=ft.padding.symmetric(horizontal=12, vertical=0)),
        on_click=mostrar_mensaje_pro
    )

    # ==========================================
    # 3. TARJETAS DE INDICADORES (KPIs)
    # ==========================================
    lbl_total = ft.Text("0", size=20, weight="bold", color="#2c3e50")
    lbl_hombres = ft.Text("0", size=20, weight="bold", color="#4a90e2")
    lbl_mujeres = ft.Text("0", size=20, weight="bold", color="#e74c3c")
    lbl_riesgo = ft.Text("0", size=20, weight="bold", color="#d32f2f")

    def crear_tarjeta_kpi(titulo, valor_control, icono, color_tema, bgcolor, border_color):
        return ft.Container(
            content=ft.Row([
                ft.Container(content=ft.Icon(icono, color=color_tema, size=22), padding=10, bgcolor=ft.colors.with_opacity(0.1, color_tema), border_radius=8),
                ft.Column([
                    ft.Text(titulo, size=9, color="#7f8c8d", weight="bold"),
                    valor_control
                ], spacing=0, alignment=ft.MainAxisAlignment.CENTER)
            ], spacing=10),
            width=230, height=65, 
            bgcolor=bgcolor, padding=10, border_radius=10, 
            border=ft.border.all(1, border_color),
            shadow=ft.BoxShadow(blur_radius=5, color=ft.colors.with_opacity(0.04, "black"), offset=ft.Offset(0, 2))
        )

    fila_kpis = ft.Row([
        crear_tarjeta_kpi("PACIENTES EN SEGUIMIENTO", lbl_total, ft.icons.PEOPLE, "#00bcd4", "#f0fbfc", "#b2ebf2"),
        crear_tarjeta_kpi("PACIENTES HOMBRES", lbl_hombres, ft.icons.MALE, "#4a90e2", "#f0f7ff", "#d9eaff"),
        crear_tarjeta_kpi("PACIENTES MUJERES", lbl_mujeres, ft.icons.FEMALE, "#e74c3c", "#fdf2f2", "#fde8e8"),
        crear_tarjeta_kpi("ALTO RIESGO (HbA1c > 9%)", lbl_riesgo, ft.icons.WARNING_ROUNDED, "#d32f2f", "#fefafa", "#fce4e4"),
    ], spacing=15, alignment=ft.MainAxisAlignment.START)

    # ==========================================
    # 4. TABLA EPIDEMIOLÓGICA PRINCIPAL
    # ==========================================
    def col_header(texto): 
        return ft.DataColumn(ft.Container(ft.Text(texto, size=10, weight="bold", color="#1f3b5c", text_align="center"), alignment=ft.alignment.center))

    tabla_minsa = ft.DataTable(
        heading_row_color="#e0f7fa", 
        data_row_max_height=45, divider_thickness=1, column_spacing=25,
        columns=[
            col_header("GRUPO ETARIO"), 
            col_header("HOMBRES"), 
            col_header("MUJERES"), 
            col_header("TOTAL"),
            col_header("CONTROLADOS (<7%)"),
            col_header("NO CONTROLADOS"),
            col_header("CON PIE DIABÉTICO"), 
        ], rows=[]
    )

    # ==========================================
    # 5. LÓGICA DE PROCESAMIENTO
    # ==========================================
    def procesar_datos_minsa():
        try:
            es_demo = not id_sede or str(id_sede) == "None"
            if es_demo: res = supabase.table("pacientes").select("*").execute()
            else: res = supabase.table("pacientes").select("*").eq("id_establecimiento", id_sede).execute()
            
            datos = res.data if hasattr(res, 'data') and res.data else (res["data"] if isinstance(res, dict) and "data" in res else [])

            t_hombres = 0; t_mujeres = 0; t_riesgo = 0
            
            grupos = {
                "18 a 29 años": {"h":0, "m":0, "ctrl":0, "no_ctrl":0, "pie":0, "lista": []},
                "30 a 39 años": {"h":0, "m":0, "ctrl":0, "no_ctrl":0, "pie":0, "lista": []},
                "40 a 59 años": {"h":0, "m":0, "ctrl":0, "no_ctrl":0, "pie":0, "lista": []},
                "60 a más años": {"h":0, "m":0, "ctrl":0, "no_ctrl":0, "pie":0, "lista": []}
            }

            for p in datos:
                sexo = p.get("sexo", "M")
                try: edad = int(p.get("edad") or 0)
                except: edad = 0
                try: hba1c = float(p.get("hba1c") or 0.0)
                except: hba1c = 0.0
                
                tiene_pie_diabetico = bool(p.get("pie_diabetico", False))

                if sexo == "M": t_hombres += 1
                elif sexo == "F": t_mujeres += 1
                if hba1c >= 9.0: t_riesgo += 1

                llave_grupo = None
                if 18 <= edad <= 29: llave_grupo = "18 a 29 años"
                elif 30 <= edad <= 39: llave_grupo = "30 a 39 años"
                elif 40 <= edad <= 59: llave_grupo = "40 a 59 años"
                elif edad >= 60: llave_grupo = "60 a más años"

                if llave_grupo:
                    grupos[llave_grupo]["lista"].append(p) 
                    if sexo == "M": grupos[llave_grupo]["h"] += 1
                    elif sexo == "F": grupos[llave_grupo]["m"] += 1
                    
                    if 0 < hba1c <= 7.0: grupos[llave_grupo]["ctrl"] += 1  
                    else: grupos[llave_grupo]["no_ctrl"] += 1                 
                    
                    if tiene_pie_diabetico: grupos[llave_grupo]["pie"] += 1 

            lbl_total.value = str(len(datos))
            lbl_hombres.value = str(t_hombres)
            lbl_mujeres.value = str(t_mujeres)
            lbl_riesgo.value = str(t_riesgo)

            tabla_minsa.rows.clear()
            for nombre_grupo, valores in grupos.items():
                total_grupo = valores["h"] + valores["m"]
                
                # --- CELDA CLIQUEABLE SOLUCIONADA ---
                celda_grupo = ft.Container(
                    content=ft.Row([
                        ft.Text(nombre_grupo, size=11, weight="bold", color="#1976D2"),
                        ft.Icon(ft.icons.OPEN_IN_NEW, size=10, color="#1976D2")
                    ], spacing=5),
                    on_click=lambda e, g=nombre_grupo, pacs=valores["lista"]: abrir_modal_detalle(g, pacs),
                    tooltip="Ver lista detallada de pacientes",
                    padding=ft.padding.symmetric(vertical=5, horizontal=0)
                )

                tabla_minsa.rows.append(ft.DataRow(cells=[
                    ft.DataCell(celda_grupo), 
                    ft.DataCell(ft.Container(ft.Text(str(valores["h"]), size=11, color="#7f8c8d"), alignment=ft.alignment.center)),
                    ft.DataCell(ft.Container(ft.Text(str(valores["m"]), size=11, color="#7f8c8d"), alignment=ft.alignment.center)),
                    ft.DataCell(ft.Container(ft.Text(str(total_grupo), size=12, weight="bold", color="#00bcd4"), alignment=ft.alignment.center)),
                    ft.DataCell(ft.Container(ft.Text(str(valores["ctrl"]), size=11, color="#27ae60", weight="bold"), alignment=ft.alignment.center)),
                    ft.DataCell(ft.Container(ft.Text(str(valores["no_ctrl"]), size=11, color="#e74c3c"), alignment=ft.alignment.center)),
                    ft.DataCell(ft.Container(ft.Text(str(valores["pie"]), size=11, color="#9c27b0", weight="bold"), alignment=ft.alignment.center)), 
                ]))
            
            page.update()
        except Exception as ex:
            print(f"Error procesando reportes: {ex}")
            traceback.print_exc()

    # ==========================================
    # 6. ESTRUCTURA DE LA PANTALLA
    # ==========================================
    sombra_premium = ft.BoxShadow(blur_radius=15, color=ft.colors.with_opacity(0.04, "black"), offset=ft.Offset(0, 4))

    iconos_exportar_pro = ft.Row([
        ft.IconButton(icon=ft.icons.PICTURE_AS_PDF, icon_color="#e74c3c", icon_size=18, tooltip="Exportar Resumen a PDF (Versión PRO)", on_click=mostrar_mensaje_pro),
        ft.IconButton(icon=ft.icons.GRID_ON, icon_color="#27ae60", icon_size=18, tooltip="Exportar Resumen a Excel (Versión PRO)", on_click=mostrar_mensaje_pro)
    ], spacing=5)

    contenedor_tabla = ft.Container(
        content=ft.Column([
            ft.Row([
                ft.Row([ft.Icon(ft.icons.INSERT_CHART, color="#00bcd4"), ft.Text("RESUMEN EPIDEMIOLÓGICO", weight="bold", color="#1f3b5c", size=14)]),
                ft.Row([
                    ft.Icon(ft.icons.INFO_OUTLINE, color="#7f8c8d", size=14), 
                    ft.Text("Los datos se calculan en tiempo real. Haz clic en un Grupo Etario para ver el detalle.", size=11, color="#7f8c8d", italic=True),
                    ft.Container(width=15),
                    iconos_exportar_pro
                ], vertical_alignment=ft.CrossAxisAlignment.CENTER)
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Divider(height=10, color="transparent"),
            
            ft.Container(content=tabla_minsa, expand=True, alignment=ft.alignment.top_left) 
            
        ]),
        bgcolor="white", border_radius=12, padding=25, expand=True,
        border=ft.border.all(1, "#e0e4e8"), shadow=sombra_premium
    )

    procesar_datos_minsa()

    return ft.Container(
        content=ft.Column([
            ft.Row([
                ft.Column([
                    ft.Text("Módulo de Reportes MINSA", size=22, weight="bold", color="#1f3b5c"),
                    ft.Text("Estrategia Sanitaria de Daños No Transmisibles", size=12, color="#7f8c8d")
                ], spacing=2),
                ft.Row([
                    ft.Text("Periodo:", size=12, weight="bold", color="#2c3e50"),
                    dd_mes, dd_anio,
                    ft.Container(width=5),
                    btn_exportar
                ], spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER)
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            
            ft.Container(height=10),
            fila_kpis,
            ft.Container(height=10),
            contenedor_tabla
            
        ], expand=True),
        bgcolor="#f4f6f9", padding=30, expand=True
    )