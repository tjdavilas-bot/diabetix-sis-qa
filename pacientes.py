import flet as ft
import traceback

def crear_vista_pacientes(page: ft.Page, supabase, id_sede):
    # --- ESTILO CORPORATIVO EJECUTIVO ---
    style_f = {
        "height": 34, "text_size": 11, "color": "#2c3e50", "bgcolor": "white", 
        "border_color": "#e0e4e8", "focused_border_color": "#a38cf4", 
        "label_style": ft.TextStyle(size=10, color="#7f8c8d"), 
        "content_padding": 8
    }
    editing_id = ft.Text("") 
    
    filas_originales = []

    # --- 1. IDENTIFICACIÓN ---
    dd_tipo_doc = ft.Dropdown(label="Tipo Doc.", options=[ft.dropdown.Option("DNI"), ft.dropdown.Option("CE"), ft.dropdown.Option("PAS")], value="DNI", expand=1, **style_f)
    txt_dni = ft.TextField(label="N° Documento", expand=2, **style_f)
    txt_hcl = ft.TextField(label="N° Historia Clínica", expand=2, **style_f)
    txt_ficha_fam = ft.TextField(label="Ficha Familiar", expand=2, **style_f)
    
    txt_nombres = ft.TextField(label="Nombre(s)", expand=2, **style_f)
    txt_ap_paterno = ft.TextField(label="Apellido Paterno", expand=2, **style_f)
    txt_ap_materno = ft.TextField(label="Apellido Materno", expand=2, **style_f) 
    
    txt_fecha_nac = ft.TextField(label="Fecha Nac. (DD/MM/AAAA)", expand=2, **style_f)
    txt_edad = ft.TextField(label="Edad", expand=1, **style_f)
    dd_sexo = ft.Dropdown(label="Sexo", options=[ft.dropdown.Option("M"), ft.dropdown.Option("F")], expand=1, **style_f)
    dd_etnia = ft.Dropdown(label="Etnia", options=[ft.dropdown.Option("58 - Mestizo"), ft.dropdown.Option("Andino"), ft.dropdown.Option("Amazónico"), ft.dropdown.Option("Otro")], expand=2, **style_f)
    
    # --- 2. SOCIODEMOGRÁFICOS ---
    dd_instruccion = ft.Dropdown(label="Grado Instrucción", options=[ft.dropdown.Option("Sin instrucción"), ft.dropdown.Option("Primaria"), ft.dropdown.Option("Secundaria"), ft.dropdown.Option("Superior")], expand=2, **style_f)
    dd_estado_civil = ft.Dropdown(label="Estado Civil", options=[ft.dropdown.Option("Soltero(a)"), ft.dropdown.Option("Casado(a)"), ft.dropdown.Option("Conviviente")], expand=2, **style_f)
    txt_ocupacion = ft.TextField(label="Ocupación", expand=2, **style_f)
    
    # --- 3. PROCEDENCIA ---
    txt_pais = ft.TextField(label="País", value="PERU", expand=1, **style_f)
    dd_distrito = ft.Dropdown(label="Distrito", options=[ft.dropdown.Option("Rupa Rupa"), ft.dropdown.Option("Luyando"), ft.dropdown.Option("Castillo Grande"), ft.dropdown.Option("Pueblo Nuevo"), ft.dropdown.Option("Otro")], expand=2, **style_f)
    txt_centro_pob = ft.TextField(label="Centro Poblado", expand=2, **style_f)
    
    txt_direccion = ft.TextField(label="Domicilio Actual", expand=3, **style_f)
    txt_telefono = ft.TextField(label="Celular", expand=1, **style_f)
    txt_email = ft.TextField(label="Email", expand=2, **style_f)
    
    # --- 4. PERFIL INSTITUCIONAL ---
    txt_fecha_inscripcion = ft.TextField(label="F. Inscripción", expand=1, **style_f)
    dd_condicion_est = ft.Dropdown(label="Condición", options=[ft.dropdown.Option("Nuevo"), ft.dropdown.Option("Continuador"), ft.dropdown.Option("Reingreso")], expand=2, **style_f)
    dd_financiador = ft.Dropdown(label="Financiador", options=[ft.dropdown.Option("SIS"), ft.dropdown.Option("ESSALUD"), ft.dropdown.Option("Pagante")], expand=1, **style_f)
    dd_diagnostico = ft.Dropdown(label="Diagnóstico Base", options=[ft.dropdown.Option("DM"), ft.dropdown.Option("HTA"), ft.dropdown.Option("AMBOS")], expand=1, **style_f)
    
    # --- COMPONENTE AVANZADO: SPINNER ---
    def crear_spinner(label_text, unidad, valor_defecto="0.0", paso=1.0):
        txt_val = ft.TextField(value=valor_defecto, text_align=ft.TextAlign.CENTER, width=50, height=30, text_size=11, content_padding=0, border_color="#e0e4e8", read_only=True)
        
        def sumar(e):
            try: txt_val.value = f"{(float(txt_val.value) + paso):.1f}" if paso < 1 else str(int(float(txt_val.value) + paso)); txt_val.update()
            except: pass
            
        def restar(e):
            try: 
                v = float(txt_val.value) - paso
                txt_val.value = f"{max(0.0, v):.1f}" if paso < 1 else str(max(0, int(v)))
                txt_val.update()
            except: pass
            
        btn_up = ft.Container(ft.Icon(ft.icons.ARROW_DROP_UP, size=18, color="#7f8c8d"), width=20, height=14, bgcolor="#f1f3f5", border=ft.border.all(1, "#e0e4e8"), border_radius=3, ink=True, on_click=sumar, alignment=ft.alignment.center)
        btn_down = ft.Container(ft.Icon(ft.icons.ARROW_DROP_DOWN, size=18, color="#7f8c8d"), width=20, height=14, bgcolor="#f1f3f5", border=ft.border.all(1, "#e0e4e8"), border_radius=3, ink=True, on_click=restar, alignment=ft.alignment.center)
        
        controles = ft.Column([btn_up, btn_down], spacing=0)
        
        comp_ui = ft.Column([
            ft.Text(label_text, size=10, weight="bold", color="#7f8c8d"),
            ft.Row([txt_val, controles, ft.Text(unidad, size=10, color="#7f8c8d")], spacing=4)
        ], spacing=2)
        
        return txt_val, comp_ui

    # --- 5. SIGNOS VITALES BASE ---
    txt_pa = ft.TextField(label="P.A. (ej. 120/80)", expand=1, **style_f)
    txt_talla_val, comp_talla = crear_spinner("Talla", "cm", "160", 1.0)
    txt_peso_val, comp_peso = crear_spinner("Peso", "kg", "65.0", 0.5)
    txt_hb_val, comp_hb = crear_spinner("HB", "g/dl", "12.0", 0.1)
    txt_perimetro_val, comp_perimetro = crear_spinner("P. Abd", "cm", "85", 1.0)

    sw_activo_panel = ft.Switch(label="Paciente Activo en el Programa", value=True, active_color="#58d68d")

    # --- DISEÑO POR TARJETAS ---
    def agrupar_seccion(titulo, filas_contenido):
        return ft.Container(
            content=ft.Column([
                ft.Text(titulo, size=11, weight="bold", color="#1f3b5c"),
                ft.Column(filas_contenido, spacing=8)
            ], spacing=12),
            padding=15,
            bgcolor="#fcfcfc",
            border=ft.border.all(1, "#e0e4e8"),
            border_radius=8
        )

    seccion_identificacion = agrupar_seccion("1. IDENTIFICACIÓN BÁSICA", [
        ft.Row([dd_tipo_doc, txt_dni, txt_hcl, txt_ficha_fam], spacing=10),
        ft.Row([txt_nombres, txt_ap_paterno, txt_ap_materno], spacing=10),
        ft.Row([txt_fecha_nac, txt_edad, dd_sexo, dd_etnia], spacing=10)
    ])
    
    seccion_socio = agrupar_seccion("2. DATOS SOCIODEMOGRÁFICOS", [
        ft.Row([dd_instruccion, dd_estado_civil, txt_ocupacion], spacing=10)
    ])
    
    seccion_procedencia = agrupar_seccion("3. PROCEDENCIA Y CONTACTO", [
        ft.Row([txt_pais, dd_distrito, txt_centro_pob], spacing=10), 
        ft.Row([txt_direccion, txt_telefono, txt_email], spacing=10)
    ])
    
    seccion_perfil = agrupar_seccion("4. PERFIL INSTITUCIONAL", [
        ft.Row([txt_fecha_inscripcion, dd_condicion_est, dd_financiador, dd_diagnostico], spacing=10)
    ])
    
    seccion_vitales = agrupar_seccion("5. SIGNOS VITALES (LÍNEA BASE)", [
        ft.Row([txt_pa, comp_talla, comp_peso, comp_perimetro, comp_hb], spacing=15, vertical_alignment=ft.CrossAxisAlignment.END)
    ])

    # =========================================================================
    # LÓGICA DE GUARDADO CORREGIDA (INSERCIÓN RELACIONAL DOBLE)
    # =========================================================================
    def guardar_paciente(e):
        try:
            ap_pat = txt_ap_paterno.value.upper() if txt_ap_paterno.value else ""
            ap_mat = txt_ap_materno.value.upper() if txt_ap_materno.value else ""
            nombre_completo = f"{ap_pat} {ap_mat}".strip()

            # 1. PREPARAMOS SOLO LOS DATOS DEMOGRÁFICOS (Para la tabla 'pacientes')
            datos_paciente = {
                "tipo_documento": dd_tipo_doc.value or "DNI",
                "dni": txt_dni.value, 
                "hcl": txt_hcl.value.upper() if txt_hcl.value else None,
                "ficha_familiar": txt_ficha_fam.value.upper() if txt_ficha_fam.value else None,
                "nombres": txt_nombres.value.upper() if txt_nombres.value else "",
                "apellido_paterno": ap_pat,
                "apellido_materno": ap_mat,
                "apellidos": nombre_completo, 
                "fecha_nacimiento": txt_fecha_nac.value if txt_fecha_nac.value else None,
                "edad": int(txt_edad.value or 0), 
                "sexo": dd_sexo.value,
                "etnia": dd_etnia.value or "58 - Mestizo",
                "grado_instruccion": dd_instruccion.value or "Secundaria",
                "estado_civil": dd_estado_civil.value or "Soltero(a)",
                "ocupacion": txt_ocupacion.value.upper() if txt_ocupacion.value else None,
                "pais": txt_pais.value.upper() if txt_pais.value else "PERU",
                "distrito": dd_distrito.value or "Rupa Rupa", 
                "centro_poblado": txt_centro_pob.value.upper() if txt_centro_pob.value else None,
                "direccion": txt_direccion.value.upper() if txt_direccion.value else None,
                "telefono": txt_telefono.value,
                "email": txt_email.value, 
                "fecha_inscripcion": txt_fecha_inscripcion.value if txt_fecha_inscripcion.value else None,
                "condicion_establecimiento": dd_condicion_est.value or "Nuevo",
                "financiador": dd_financiador.value or "SIS",
                "diagnostico_base": dd_diagnostico.value or "DM",
                "estado": bool(sw_activo_panel.value)
            }
            if id_sede and str(id_sede) != "None": datos_paciente["id_establecimiento"] = id_sede

            if editing_id.value == "": 
                # 2A. INSERTAR PACIENTE NUEVO
                res = supabase.table("pacientes").insert(datos_paciente).execute()
                
                # 3. EXTRAER EL ID NUEVO E INSERTAR LA LÍNEA BASE VITAL
                if res.data:
                    nuevo_id = res.data[0]['id']
                    datos_vitales = {
                        "id_paciente": nuevo_id,
                        "condicion_atencion": dd_condicion_est.value or "Nuevo",
                        "presion_arterial": txt_pa.value if txt_pa.value else None,
                        "peso": float(txt_peso_val.value) if txt_peso_val.value else None,
                        "talla": float(txt_talla_val.value) if txt_talla_val.value else None,
                        "perimetro_abdominal": float(txt_perimetro_val.value) if txt_perimetro_val.value else None,
                        "hemoglobina": float(txt_hb_val.value) if txt_hb_val.value else None,
                        "profesional_nombre": "Admisión"
                    }
                    supabase.table("historial_evaluaciones").insert(datos_vitales).execute()

                page.snack_bar = ft.SnackBar(ft.Text("Paciente registrado con éxito", color="white", weight="bold"), bgcolor="#3ecf8e")
            else: 
                # 2B. MODO EDICIÓN: SOLO ACTUALIZA DEMOGRÁFICOS (Para no dañar el historial)
                supabase.table("pacientes").update(datos_paciente).eq("id", editing_id.value).execute()
                page.snack_bar = ft.SnackBar(ft.Text("Datos demográficos actualizados", color="white", weight="bold"), bgcolor="#1f3b5c")
            
            page.snack_bar.open = True
            cerrar_panel()
            fetch_data()
            buscador.value = "" 
        except Exception as ex: 
            print(f"Error al guardar paciente: {ex}")
            page.snack_bar = ft.SnackBar(ft.Text("Error al guardar. Revisa la consola.", color="white", weight="bold"), bgcolor="#e74c3c")
            page.snack_bar.open = True
        page.update()

    def abrir_panel(r=None):
        if r:
            editing_id.value = str(r['id'])
            dd_tipo_doc.value = r.get("tipo_documento", "DNI")
            txt_dni.value = r.get("dni", "")
            txt_hcl.value = r.get("hcl", "")
            txt_ficha_fam.value = r.get("ficha_familiar", "")
            txt_nombres.value = r.get("nombres", "")
            txt_ap_paterno.value = r.get("apellido_paterno", "")
            txt_ap_materno.value = r.get("apellido_materno", "") 
            txt_fecha_nac.value = r.get("fecha_nacimiento", "")
            txt_edad.value = str(r.get("edad", ""))
            dd_sexo.value = r.get("sexo", "")
            dd_etnia.value = r.get("etnia", "58 - Mestizo")
            dd_instruccion.value = r.get("grado_instruccion", "Secundaria")
            dd_estado_civil.value = r.get("estado_civil", "Soltero(a)")
            txt_ocupacion.value = r.get("ocupacion", "")
            txt_pais.value = r.get("pais", "PERU")
            dd_distrito.value = r.get("distrito", "Rupa Rupa")
            txt_centro_pob.value = r.get("centro_poblado", "")
            txt_direccion.value = r.get("direccion", "")
            txt_telefono.value = r.get("telefono", "")
            txt_email.value = r.get("email", "")
            txt_fecha_inscripcion.value = r.get("fecha_inscripcion", "")
            dd_condicion_est.value = r.get("condicion_establecimiento", "Nuevo")
            dd_financiador.value = r.get("financiador", "SIS")
            dd_diagnostico.value = r.get("diagnostico_base", "DM")
            sw_activo_panel.value = bool(r.get("estado", True))
            
            # En modo edición de demográficos, limpiamos los signos vitales base
            txt_pa.value = ""
            txt_peso_val.value = "65.0"; txt_talla_val.value = "160"; txt_perimetro_val.value = "85"; txt_hb_val.value = "12.0"
        else:
            editing_id.value = ""
            txt_dni.value = txt_hcl.value = txt_ficha_fam.value = txt_nombres.value = txt_ap_paterno.value = txt_ap_materno.value = ""
            txt_fecha_nac.value = txt_edad.value = txt_ocupacion.value = txt_centro_pob.value = txt_direccion.value = txt_telefono.value = txt_email.value = txt_fecha_inscripcion.value = ""
            txt_pa.value = ""
            txt_peso_val.value = "65.0"; txt_talla_val.value = "160"; txt_perimetro_val.value = "85"; txt_hb_val.value = "12.0"
            
            dd_tipo_doc.value = "DNI"
            txt_pais.value = "PERU"
            dd_sexo.value = None
            dd_etnia.value = "58 - Mestizo"
            dd_instruccion.value = "Secundaria"
            dd_estado_civil.value = "Soltero(a)"
            dd_distrito.value = "Rupa Rupa"
            dd_condicion_est.value = "Nuevo"
            dd_financiador.value = "SIS"
            dd_diagnostico.value = "DM"
            sw_activo_panel.value = True
            
        side_panel.right = 20 
        page.update()

    def cerrar_panel(e=None):
        side_panel.right = -700 
        page.update()

    def cambiar_estado_rapido(e, paciente_id):
        nuevo_estado_bool = bool(e.control.value)
        try:
            supabase.table("pacientes").update({"estado": nuevo_estado_bool}).eq("id", paciente_id).execute()
            page.update()
        except:
            e.control.value = not e.control.value 
            page.update()

    def filtrar_pacientes(e):
        query = e.control.value.lower()
        tabla_pacientes.rows = [item["row"] for item in filas_originales if query in item["search_text"]]
        page.update()

    buscador = ft.TextField(hint_text="Buscar...", prefix_icon=ft.icons.SEARCH, border_radius=8, height=40, text_size=12, content_padding=ft.padding.only(left=10, right=10, top=5, bottom=5), filled=True, bgcolor="#f8f9fa", border_color="#e0e4e8", on_change=filtrar_pacientes, expand=True)

    def col_header(texto, ancho=None): 
        return ft.DataColumn(ft.Container(ft.Text(texto, size=10, weight="bold", color="#7f8c8d"), width=ancho))

    tabla_pacientes = ft.DataTable(
        heading_row_color="#f8f9fa", data_row_max_height=55, data_row_min_height=45, divider_thickness=1, column_spacing=15,
        columns=[
            col_header("PACIENTE", 200), col_header("H. CLÍNICA", 65), col_header("DNI", 60), col_header("EDAD / SEXO", 70),
            col_header("DX BASE", 60), col_header("DISTRITO", 90), col_header("SEGURO", 60), col_header("TELÉFONO", 70), 
            col_header("ESTADO", 50), col_header("ACCIONES", 50)
        ], rows=[]
    )

    lbl_totales = ft.Text("0", size=22, weight="bold", color="#1f3b5c")
    lbl_activos = ft.Text("0", size=22, weight="bold", color="#27ae60")

    def crear_tarjeta_kpi(titulo, valor_control, icono, color_tema):
        return ft.Container(
            content=ft.Row([
                ft.Container(content=ft.Icon(icono, color=color_tema, size=24), padding=12, bgcolor=ft.colors.with_opacity(0.1, color_tema), border_radius=8),
                ft.Column([ft.Text(titulo, size=10, color="#7f8c8d", weight="bold"), valor_control], spacing=0, alignment=ft.MainAxisAlignment.CENTER)
            ]), width=240, height=65, bgcolor="white", padding=10, border_radius=10, border=ft.border.all(1, "#e0e4e8")
        )

    dashboard_resumen = ft.Row([
        crear_tarjeta_kpi("TOTAL PACIENTES REGISTRADOS", lbl_totales, ft.icons.PEOPLE_ALT_ROUNDED, "#1f3b5c"),
        crear_tarjeta_kpi("PACIENTES ACTIVOS (EN PROGRAMA)", lbl_activos, ft.icons.VERIFIED_USER, "#27ae60"),
        ft.Container(width=10), ft.Container(content=buscador, width=300) 
    ], alignment=ft.MainAxisAlignment.START, vertical_alignment=ft.CrossAxisAlignment.CENTER) 

    def fetch_data():
        try:
            es_demo = not id_sede or str(id_sede) == "None"
            if es_demo: res = supabase.table("pacientes").select("*").order("created_at", desc=True).execute()
            else: res = supabase.table("pacientes").select("*").eq("id_establecimiento", id_sede).order("created_at", desc=True).execute()
            
            datos_pacientes = res.data if hasattr(res, 'data') and res.data else (res["data"] if isinstance(res, dict) and "data" in res else [])
            tabla_pacientes.rows.clear()
            filas_originales.clear()
            activos_count = 0

            for r in datos_pacientes:
                estado_val = r.get("estado")
                es_activo = bool(estado_val) if estado_val is not None else True
                if es_activo: activos_count += 1
                
                sw_estado_tabla = ft.Switch(value=es_activo, active_color="#58d68d", scale=0.75, on_change=lambda e, pid=r['id']: cambiar_estado_rapido(e, pid))
                btn_editar = ft.IconButton(ft.icons.EDIT, icon_color="#f1c40f", icon_size=18, tooltip="Editar Datos", on_click=lambda e, r=r: abrir_panel(r))
                
                sexo_paciente = str(r.get("sexo", "M")).upper()
                icono_avatar = ft.icons.FACE_3 if sexo_paciente == "F" else ft.icons.PERSON 
                color_fondo_avatar = "#9b59b6" if sexo_paciente == "F" else "#3498db" 

                avatar_silueta = ft.CircleAvatar(content=ft.Icon(icono_avatar, size=12, color="white"), bgcolor=color_fondo_avatar, radius=11)

                apellidos_unidos = f"{r.get('apellido_paterno', '')} {r.get('apellido_materno', '')}".strip()
                if not apellidos_unidos: apellidos_unidos = str(r.get("apellidos", "")).strip() 
                nombres_db = str(r.get("nombres", "")).strip()
                
                if apellidos_unidos: texto_nombre = ft.Row([ft.Text(f"{apellidos_unidos},", size=11, color="#2c3e50"), ft.Text(nombres_db, size=11, weight="bold", color="#2c3e50")], spacing=3) 
                else: texto_nombre = ft.Text(nombres_db, size=11, weight="bold", color="#2c3e50")
                
                bloque_nombre = ft.Row([avatar_silueta, texto_nombre], spacing=10)

                hcl_str = str(r.get("hcl", "-"))
                if not hcl_str or hcl_str == "None": hcl_str = "S/R"
                
                dx_base = str(r.get("diagnostico_base", "DM")).upper()
                if dx_base == "AMBOS": color_dx = "#9b59b6"; icono_dx = ft.icons.CORONAVIRUS
                elif dx_base == "HTA": color_dx = "#e74c3c"; icono_dx = ft.icons.FAVORITE
                else: color_dx = "#3498db"; icono_dx = ft.icons.BLOODTYPE
                    
                badge_dx = ft.Container(content=ft.Row([ft.Icon(icono_dx, size=10, color="white"), ft.Text(dx_base, size=9, weight="bold", color="white")], spacing=3, alignment=ft.MainAxisAlignment.CENTER), bgcolor=color_dx, padding=ft.padding.symmetric(horizontal=6, vertical=3), border_radius=4)
                
                fila = ft.DataRow(cells=[
                    ft.DataCell(bloque_nombre), ft.DataCell(ft.Text(hcl_str, size=11, weight="bold", color="#16a085")), 
                    ft.DataCell(ft.Text(str(r.get("dni", "")), size=11, color="#2c3e50")), ft.DataCell(ft.Text(f"{r.get('edad', '-')} / {sexo_paciente}", size=11, color="#2c3e50")),
                    ft.DataCell(badge_dx), ft.DataCell(ft.Text(str(r.get("distrito", "Rupa Rupa")).title(), size=10, color="#2c3e50")), 
                    ft.DataCell(ft.Text(str(r.get("financiador", "SIS")).upper(), size=10, color="#7f8c8d", weight="bold")), ft.DataCell(ft.Text(str(r.get("telefono", "-")), size=11, color="#2c3e50")),
                    ft.DataCell(sw_estado_tabla), ft.DataCell(btn_editar), 
                ])

                filas_originales.append({"row": fila, "search_text": f"{hcl_str} {r.get('dni', '')} {nombres_db} {apellidos_unidos}".lower()})
                tabla_pacientes.rows.append(fila)
            
            lbl_totales.value = str(len(datos_pacientes))
            lbl_activos.value = str(activos_count)
            page.update()
        except Exception as ex: traceback.print_exc()

    contenedor_grilla = ft.Container(content=ft.Column([ft.Row([tabla_pacientes], scroll=ft.ScrollMode.ADAPTIVE)], scroll=ft.ScrollMode.AUTO), bgcolor="white", border_radius=12, border=ft.border.all(1, "#e0e4e8"), shadow=ft.BoxShadow(blur_radius=15, color=ft.colors.with_opacity(0.04, "black"), offset=ft.Offset(0, 4)), expand=True, padding=10)

    side_panel = ft.Container(
        content=ft.Column([
            ft.Row([ft.Text("Ficha de Admisión", weight="bold", size=15, color="#1f3b5c"), ft.IconButton(ft.icons.CLOSE, icon_size=18, on_click=cerrar_panel)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Container(height=5),
            ft.Container(
                content=ft.Column([
                    seccion_identificacion,
                    seccion_socio,
                    seccion_procedencia,
                    seccion_perfil,
                    seccion_vitales,
                    ft.Container(height=10),
                    ft.Row([sw_activo_panel, ft.ElevatedButton("Guardar Ficha", bgcolor="#a38cf4", color="white", height=40, expand=True, on_click=guardar_paciente)], spacing=20), 
                ], spacing=15, scroll=ft.ScrollMode.AUTO), expand=True
            ),
        ], spacing=0), 
        width=650, 
        bgcolor="white", padding=20, border_radius=20, shadow=ft.BoxShadow(blur_radius=25, spread_radius=5, color=ft.colors.with_opacity(0.2, "black"), offset=ft.Offset(0, 10)), 
        right=-700, top=15, bottom=15, animate_position=ft.Animation(400, "decelerate") 
    )

    card_tabla = ft.Container(
        content=ft.Column([
            ft.Row([
                ft.Row([ft.Icon(ft.icons.PERSON_SEARCH_ROUNDED, color="#1f3b5c"), ft.Text("MÓDULO DE ADMISIÓN", weight="bold", color="#1f3b5c", size=16)]),
                ft.ElevatedButton("+ Nuevo Paciente", bgcolor="#1f3b5c", color="white", icon=ft.icons.ADD, on_click=lambda _: abrir_panel())
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Container(height=5), dashboard_resumen, ft.Container(height=5), contenedor_grilla 
        ]), bgcolor="white", border_radius=15, padding=25, expand=True, shadow=ft.BoxShadow(blur_radius=15, color=ft.colors.with_opacity(0.04, "black"), offset=ft.Offset(0, 4))
    )

    fetch_data()
    return ft.Container(content=ft.Stack([ft.Container(content=card_tabla, top=0, left=0, right=0, bottom=0, padding=20), side_panel]), bgcolor="#f4f6f9", expand=True)