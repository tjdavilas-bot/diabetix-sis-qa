import flet as ft
import traceback

def crear_vista_pacientes(page: ft.Page, supabase, id_sede):
    # --- ESTILO CORPORATIVO ---
    style_f = {
        "height": 35, "text_size": 12, "color": "#2c3e50", "bgcolor": "white", 
        "border_color": "#e0e4e8", "focused_border_color": "#a38cf4", 
        "label_style": ft.TextStyle(size=11, color="#7f8c8d"), "content_padding": 10
    }
    editing_id = ft.Text("") 
    
    # Lista global para el motor de búsqueda
    filas_originales = []

    # --- CAMPOS FORMULARIO ADMINISTRATIVO ---
    txt_dni = ft.TextField(label="DNI", **style_f)
    txt_nombres = ft.TextField(label="Nombres Completos", **style_f)
    txt_telefono = ft.TextField(label="Teléfono", **style_f)
    txt_email = ft.TextField(label="Correo Electrónico", **style_f)
    txt_edad = ft.TextField(label="Edad", expand=1, **style_f)
    dd_sexo = ft.Dropdown(label="Sexo", options=[ft.dropdown.Option("M"), ft.dropdown.Option("F")], expand=1, height=35, text_size=12, content_padding=10)
    sw_activo_panel = ft.Switch(label="Paciente Activo", value=True, active_color="#58d68d")

    # --- LÓGICA DE PACIENTES ---
    def guardar_paciente(e):
        try:
            datos = {
                "dni": txt_dni.value, 
                "nombres": txt_nombres.value.upper(),
                "edad": int(txt_edad.value or 0), 
                "sexo": dd_sexo.value,
                "email": txt_email.value, 
                "telefono": txt_telefono.value,
                "estado": bool(sw_activo_panel.value) 
            }
            if id_sede and str(id_sede) != "None":
                datos["id_establecimiento"] = id_sede

            if editing_id.value == "": 
                supabase.table("pacientes").insert(datos).execute()
                page.snack_bar = ft.SnackBar(ft.Text("Paciente registrado con éxito", color="white", weight="bold"), bgcolor="#3ecf8e")
            else: 
                supabase.table("pacientes").update(datos).eq("id", editing_id.value).execute()
                page.snack_bar = ft.SnackBar(ft.Text("Datos del paciente actualizados", color="white", weight="bold"), bgcolor="#1f3b5c")
            
            page.snack_bar.open = True
            cerrar_panel()
            fetch_data()
            buscador.value = "" # Limpiar buscador tras guardar
        except Exception as ex: 
            print(f"Error al guardar paciente: {ex}")
            page.snack_bar = ft.SnackBar(ft.Text("Error al guardar. Verifica la conexión.", color="white", weight="bold"), bgcolor="#e74c3c")
            page.snack_bar.open = True
        page.update()

    def abrir_panel(r=None):
        if r:
            editing_id.value = str(r['id'])
            txt_dni.value = r.get("dni", ""); txt_nombres.value = r.get("nombres", "")
            txt_edad.value = str(r.get("edad", "")); dd_sexo.value = r.get("sexo", "")
            txt_email.value = r.get("email", ""); txt_telefono.value = r.get("telefono", "")
            
            estado_val = r.get("estado")
            sw_activo_panel.value = bool(estado_val) if estado_val is not None else True
        else:
            editing_id.value = ""
            txt_dni.value = ""; txt_nombres.value = ""; txt_edad.value = ""; dd_sexo.value = None
            txt_email.value = ""; txt_telefono.value = ""
            sw_activo_panel.value = True
        side_panel.right = 20 
        page.update()

    def cerrar_panel(e=None):
        side_panel.right = -350 
        page.update()

    # --- CAMBIO RÁPIDO DE ESTADO ---
    def cambiar_estado_rapido(e, paciente_id):
        nuevo_estado_bool = bool(e.control.value)
        try:
            supabase.table("pacientes").update({"estado": nuevo_estado_bool}).eq("id", paciente_id).execute()
            texto_estado = "Activo" if nuevo_estado_bool else "Inactivo"
            page.snack_bar = ft.SnackBar(ft.Text(f"Paciente marcado como {texto_estado}", color="white", weight="bold"), bgcolor="#3ecf8e" if nuevo_estado_bool else "#7f8c8d")
            page.snack_bar.open = True
            page.update()
        except Exception as ex:
            print(f"Error actualizando estado: {ex}")
            e.control.value = not e.control.value 
            page.update()

    # --- MOTOR DE BÚSQUEDA ---
    def filtrar_pacientes(e):
        query = e.control.value.lower()
        tabla_pacientes.rows = [
            item["row"] for item in filas_originales 
            if query in item["search_text"]
        ]
        page.update()

    buscador = ft.TextField(
        hint_text="Buscar por DNI o Nombre...",
        prefix_icon=ft.icons.SEARCH,
        border_radius=8, height=35, text_size=12,
        content_padding=ft.padding.only(left=10, right=10, top=5, bottom=5),
        filled=True, bgcolor="#f8f9fa", border_color="#e0e4e8", focused_border_color="#1f3b5c",
        on_change=filtrar_pacientes, expand=True
    )

    # --- TABLA ADMINISTRATIVA COMPACTA ---
    def col_header(texto, ancho): return ft.DataColumn(ft.Container(ft.Text(texto, size=10, weight="bold", color="#7f8c8d"), width=ancho))

    tabla_pacientes = ft.DataTable(
        heading_row_color="#f8f9fa", data_row_max_height=55, data_row_min_height=45, divider_thickness=1, column_spacing=15,
        columns=[
            col_header("PACIENTE", 220), # Paciente ahora es la primera columna
            col_header("DNI", 60),       # DNI ahora es la segunda
            col_header("EDAD", 40),
            col_header("SEXO", 40), 
            col_header("HbA1c", 50),
            col_header("TELÉFONO", 80), 
            col_header("EMAIL", 140),
            col_header("ACCIONES", 60),
            col_header("ESTADO", 50),
        ], rows=[]
    )

    # --- CONTADORES KPI ---
    lbl_totales = ft.Text("0", size=22, weight="bold", color="#1f3b5c")

    def crear_tarjeta_kpi(titulo, valor_control, icono, color_tema, bgcolor, border_color):
        return ft.Container(
            content=ft.Row([
                ft.Container(content=ft.Icon(icono, color=color_tema, size=24), padding=12, bgcolor=ft.colors.with_opacity(0.1, color_tema), border_radius=8),
                ft.Column([
                    ft.Text(titulo, size=10, color="#7f8c8d", weight="bold"),
                    valor_control
                ], spacing=0, alignment=ft.MainAxisAlignment.CENTER)
            ]),
            width=260, height=65, 
            bgcolor=bgcolor, padding=10, border_radius=10, 
            border=ft.border.all(1, border_color)
        )

    dashboard_resumen = ft.Row([
        crear_tarjeta_kpi("TOTAL PACIENTES REGISTRADOS", lbl_totales, ft.icons.PEOPLE_ALT_ROUNDED, "#1f3b5c", "#f4f6f9", "#e0e4e8"),
        ft.Container(width=20),
        ft.Container(content=buscador, width=300) 
    ], alignment=ft.MainAxisAlignment.START, vertical_alignment=ft.CrossAxisAlignment.CENTER) 

    # --- FUNCIÓN DE CARGA ---
    def fetch_data():
        try:
            es_demo = not id_sede or str(id_sede) == "None"
            if es_demo: res = supabase.table("pacientes").select("*").order("created_at", desc=True).execute()
            else: res = supabase.table("pacientes").select("*").eq("id_establecimiento", id_sede).order("created_at", desc=True).execute()
            
            datos_pacientes = res.data if hasattr(res, 'data') and res.data else (res["data"] if isinstance(res, dict) and "data" in res else [])
            
            tabla_pacientes.rows.clear()
            filas_originales.clear()

            for r in datos_pacientes:
                estado_val = r.get("estado")
                es_activo = bool(estado_val) if estado_val is not None else True
                
                sw_estado_tabla = ft.Switch(
                    value=es_activo, 
                    active_color="#58d68d", 
                    scale=0.75, 
                    on_change=lambda e, pid=r['id']: cambiar_estado_rapido(e, pid)
                )
                
                btn_editar = ft.IconButton(ft.icons.EDIT, icon_color="#f1c40f", icon_size=18, tooltip="Editar Datos Personales", on_click=lambda e, r=r: abrir_panel(r))
                
                try: val_hba1c = float(r.get("hba1c") or 0.0)
                except: val_hba1c = 0.0
                color_hba = "#d32f2f" if val_hba1c >= 10 else "#2c3e50"

                # --- LÓGICA DEL AVATAR ---
                nombre_completo = str(r.get("nombres", "")).upper()
                inicial = nombre_completo[0] if len(nombre_completo) > 0 else "?"
                
                # Componente visual del paciente (Avatar + Texto)
                bloque_nombre = ft.Row([
                    ft.CircleAvatar(
                        content=ft.Text(inicial, size=11, weight="bold", color="white"),
                        bgcolor="#a38cf4", 
                        radius=14
                    ),
                    ft.Text(nombre_completo, size=11, color="#2c3e50", weight="bold")
                ], spacing=10)

                dni_str = str(r.get("dni", ""))

                # --- ORDEN DE CELDAS ACTUALIZADO ---
                fila = ft.DataRow(cells=[
                    ft.DataCell(bloque_nombre), # Avatar primero
                    ft.DataCell(ft.Text(dni_str, size=11, color="#2c3e50")), # DNI segundo
                    ft.DataCell(ft.Text(str(r.get("edad", "-")), size=11, color="#2c3e50")),
                    ft.DataCell(ft.Text(str(r.get("sexo", "-")), size=11, color="#2c3e50")),
                    ft.DataCell(ft.Text(f"{val_hba1c}%", size=11, weight="bold", color=color_hba)), 
                    ft.DataCell(ft.Text(str(r.get("telefono", "-")), size=11, color="#2c3e50")),
                    ft.DataCell(ft.Text(str(r.get("email", "-")), size=11, color="#7f8c8d")),
                    ft.DataCell(btn_editar),
                    ft.DataCell(sw_estado_tabla), 
                ])

                # Guardamos la fila y el texto a buscar (DNI + Nombre)
                texto_busqueda = f"{dni_str} {nombre_completo}".lower()
                filas_originales.append({"row": fila, "search_text": texto_busqueda})
                tabla_pacientes.rows.append(fila)
            
            lbl_totales.value = str(len(datos_pacientes))
            page.update()
        except Exception as ex:
            print(f"Error cargando tabla administrativa: {ex}")
            traceback.print_exc()

    contenedor_grilla = ft.Container(content=ft.Column([tabla_pacientes], scroll=ft.ScrollMode.AUTO), bgcolor="white", border_radius=12, border=ft.border.all(1, "#e0e4e8"), shadow=ft.BoxShadow(blur_radius=15, color=ft.colors.with_opacity(0.04, "black"), offset=ft.Offset(0, 4)), expand=True, padding=10)

    # --- PANEL LATERAL (ADMINISTRATIVO) ---
    side_panel = ft.Container(
        content=ft.Column([
            ft.Row([ft.Text("Datos del Paciente", weight="bold", size=14, color="#1f3b5c"), ft.IconButton(ft.icons.CLOSE, icon_size=18, on_click=cerrar_panel)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Container(height=10),
            txt_dni, txt_nombres, ft.Row([txt_edad, dd_sexo], spacing=10), txt_telefono, txt_email,
            ft.Divider(height=15, color="transparent"),
            sw_activo_panel, 
            ft.Container(height=5),
            ft.ElevatedButton("Guardar Datos Personales", bgcolor="#a38cf4", color="white", width=float("inf"), on_click=guardar_paciente), 
        ], scroll=ft.ScrollMode.AUTO, spacing=8), 
        width=320, bgcolor="white", padding=20, border_radius=20, 
        shadow=ft.BoxShadow(blur_radius=25, spread_radius=5, color=ft.colors.with_opacity(0.2, "black"), offset=ft.Offset(0, 10)), 
        right=-350, top=20, bottom=20, animate_position=ft.Animation(400, "decelerate") 
    )

    card_tabla = ft.Container(
        content=ft.Column([
            ft.Row([
                ft.Row([ft.Icon(ft.icons.PERSON_SEARCH_ROUNDED, color="#1f3b5c"), ft.Text("MÓDULO DE ADMISIÓN (PACIENTES)", weight="bold", color="#1f3b5c", size=16)]),
                ft.ElevatedButton("+ Nuevo Paciente", bgcolor="#1f3b5c", color="white", on_click=lambda _: abrir_panel())
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Container(height=10),
            dashboard_resumen, 
            ft.Container(height=10), 
            contenedor_grilla 
        ], spacing=5),
        bgcolor="white", border_radius=15, padding=25, expand=True, shadow=ft.BoxShadow(blur_radius=15, color=ft.colors.with_opacity(0.04, "black"), offset=ft.Offset(0, 4))
    )

    fetch_data()
    return ft.Container(content=ft.Stack([ft.Container(content=card_tabla, top=0, left=0, right=0, bottom=0, padding=20), side_panel]), bgcolor="#f4f6f9", expand=True)