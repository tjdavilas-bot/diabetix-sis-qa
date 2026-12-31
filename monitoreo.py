import flet as ft
from datetime import datetime
import traceback
from logica_clinica import obtener_clasificacion_riesgo

def crear_vista_monitoreo(page: ft.Page, supabase, id_sede_actual):
    
    # --- Paleta de colores ---
    BG_COLOR = "#f4f6f9"          
    TEXT_TITLE = "#1f3b5c"        
    TEXT_SUB = "#7f8c8d"          
    COLOR_URGENCIA = "#e74c3c"    
    BG_URGENCIA = "#fdedec"       
    COLOR_SEGUIMIENTO = "#f39c12" 
    BG_SEGUIMIENTO = "#fef5e7"    
    COLOR_ESTABLE = "#27ae60"     
    BG_ESTABLE = "#e9f7ef"        

    paciente_en_edicion = ft.Text("") 

    # ==========================================
    # 1. FUNCIÓN DE MENSAJE VERSIÓN PRO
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
    # 2. MODAL DE LA FICHA CLÍNICA
    # ==========================================
    lbl_ficha_nombre = ft.Text("", size=16, weight="bold", color=TEXT_TITLE)
    lbl_ficha_dni = ft.Text("", size=12, color=TEXT_SUB)
    lbl_ficha_edad = ft.Text("", size=12, color=TEXT_SUB)
    lbl_ficha_sexo = ft.Text("", size=12, color=TEXT_SUB)
    lbl_ficha_contacto = ft.Text("", size=12, color="#1976D2")
    lbl_ficha_hba1c = ft.Text("", size=20, weight="bold")
    
    iconos_ficha_adh = ft.Row(spacing=15)

    def cerrar_modal_ficha(e=None):
        modal_ficha.open = False
        page.update()

    modal_ficha = ft.AlertDialog(
        shape=ft.RoundedRectangleBorder(radius=12),
        content_padding=0,
        content=ft.Container(
            width=450,
            content=ft.Column([
                ft.Container(
                    padding=20, bgcolor="#f8f9fa", border=ft.border.only(bottom=ft.border.BorderSide(1, "#eeeeee")),
                    content=ft.Row([
                        ft.Row([ft.Icon(ft.icons.ASSIGNMENT_IND, color=TEXT_TITLE), ft.Text("Ficha Resumen", size=14, weight="bold", color=TEXT_TITLE)]),
                        ft.Row([
                            ft.IconButton(icon=ft.icons.PICTURE_AS_PDF, icon_color=COLOR_URGENCIA, icon_size=18, tooltip="Exportar Ficha a PDF (PRO)", on_click=mostrar_mensaje_pro),
                            ft.IconButton(icon=ft.icons.GRID_ON, icon_color=COLOR_ESTABLE, icon_size=18, tooltip="Exportar a Excel (PRO)", on_click=mostrar_mensaje_pro),
                            ft.IconButton(ft.icons.CLOSE, icon_size=18, on_click=cerrar_modal_ficha, icon_color=TEXT_SUB)
                        ], spacing=0)
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                ),
                ft.Container(
                    padding=25,
                    content=ft.Column([
                        lbl_ficha_nombre,
                        ft.Row([lbl_ficha_dni, ft.Text("|", color="#e0e4e8"), lbl_ficha_edad, ft.Text("|", color="#e0e4e8"), lbl_ficha_sexo]),
                        ft.Divider(height=20, color="transparent"),
                        
                        ft.Text("DATOS DE CONTACTO", size=10, weight="bold", color=TEXT_SUB),
                        lbl_ficha_contacto,
                        ft.Divider(height=20, color="#e0e4e8"),
                        
                        ft.Row([
                            ft.Column([
                                ft.Text("ÚLTIMA HbA1c", size=10, weight="bold", color=TEXT_SUB),
                                lbl_ficha_hba1c
                            ], expand=1),
                            ft.Column([
                                ft.Text("ADHERENCIA", size=10, weight="bold", color=TEXT_SUB),
                                iconos_ficha_adh
                            ], expand=2)
                        ])
                    ], spacing=5)
                )
            ], tight=True)
        )
    )

    def abrir_modal_ficha(p_data, nombre_completo):
        lbl_ficha_nombre.value = nombre_completo
        lbl_ficha_dni.value = f"DNI: {p_data.get('dni', 'S/R')}"
        lbl_ficha_edad.value = f"Edad: {p_data.get('edad', 'S/R')} años"
        lbl_ficha_sexo.value = f"Sexo: {'Femenino' if p_data.get('sexo') == 'F' else 'Masculino'}"
        
        tel = p_data.get('telefono')
        correo = p_data.get('email')
        str_tel = tel if tel and tel.lower() not in ["none", "null", ""] else "Sin teléfono"
        str_correo = correo if correo and correo.lower() not in ["none", "null", ""] else "Sin correo"
        lbl_ficha_contacto.value = f"📞 {str_tel}   |   ✉️ {str_correo}"
        
        hba1c = p_data.get('hba1c', 0)
        try:
            if float(hba1c) >= 9: lbl_ficha_hba1c.color = COLOR_URGENCIA
            elif float(hba1c) >= 7: lbl_ficha_hba1c.color = COLOR_SEGUIMIENTO
            else: lbl_ficha_hba1c.color = COLOR_ESTABLE
        except:
            lbl_ficha_hba1c.color = TEXT_TITLE
        lbl_ficha_hba1c.value = f"{hba1c}%"
        
        iconos_ficha_adh.controls.clear()
        iconos_ficha_adh.controls.append(ft.Row([ft.Icon(ft.icons.MEDICATION, size=16, color="#4caf50" if p_data.get('toma_medicacion') else "#bdc3c7"), ft.Text("Med.", size=11, color=TEXT_TITLE)], spacing=4))
        iconos_ficha_adh.controls.append(ft.Row([ft.Icon(ft.icons.RESTAURANT, size=16, color="#4caf50" if p_data.get('cumple_dieta') else "#bdc3c7"), ft.Text("Dieta", size=11, color=TEXT_TITLE)], spacing=4))
        iconos_ficha_adh.controls.append(ft.Row([ft.Icon(ft.icons.DIRECTIONS_RUN, size=16, color="#4caf50" if p_data.get('actividad_fisica') else "#bdc3c7"), ft.Text("Activ.", size=11, color=TEXT_TITLE)], spacing=4))

        page.dialog = modal_ficha
        modal_ficha.open = True
        page.update()

    # ==========================================
    # 3. MODAL DE CONTROL (Glicemia)
    # ==========================================
    estilo_campo = {
        "text_size": 13, "border_radius": 8, "border_color": "#e0e4e8",
        "focused_border_color": "#1f3b5c", "label_style": ft.TextStyle(size=12, color="#7f8c8d"),
        "content_padding": ft.padding.symmetric(horizontal=15, vertical=10)
    }

    txt_glicemia_modal = ft.TextField(label="Nueva Glicemia (mg/dL)", **estilo_campo)
    
    dd_momento_modal = ft.Dropdown(
        label="Momento", 
        options=[ft.dropdown.Option("Ayunas"), ft.dropdown.Option("Postprandial")], 
        **estilo_campo
    )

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
            
            # Solo actualiza la fecha en demográficos, no métricas clínicas
            supabase.table("pacientes").update({"ultima_atencion": fecha_hoy}).eq("id", paciente_en_edicion.value).execute()
            
            cerrar_modal_control()
            cargar_datos_monitoreo() 
            
            page.snack_bar = ft.SnackBar(ft.Text("Control guardado correctamente.", color="white"), bgcolor="#27ae60")
            page.update()
            page.snack_bar.open = True
            page.update()
        except Exception as ex: 
            page.snack_bar = ft.SnackBar(ft.Text(f"Error al guardar: {ex}", color="white"), bgcolor="#e74c3c")
            page.update()
            page.snack_bar.open = True
            page.update()

    modal_control_rapido = ft.AlertDialog(
        shape=ft.RoundedRectangleBorder(radius=15), content_padding=0,
        content=ft.Container(
            width=320,
            content=ft.Column([
                ft.Container(
                    padding=20, bgcolor="#f8f9fa", border=ft.border.only(bottom=ft.border.BorderSide(1, "#eeeeee")),
                    content=ft.Row([
                        ft.Text("Registro Rápido", size=15, weight="bold", color="#1f3b5c", expand=True), 
                        ft.IconButton(ft.icons.CLOSE, icon_size=18, on_click=cerrar_modal_control, icon_color="#7f8c8d")
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                ),
                ft.Container(
                    padding=25,
                    content=ft.Column([
                        txt_glicemia_modal,
                        dd_momento_modal, 
                        ft.Container(height=5),
                        ft.Row([
                            ft.TextButton("Cancelar", on_click=cerrar_modal_control, style=ft.ButtonStyle(color="#7f8c8d")),
                            ft.ElevatedButton("Guardar", bgcolor="#1f3b5c", color="white", style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)), height=40, on_click=guardar_control_rapido),
                        ], alignment=ft.MainAxisAlignment.END, spacing=10)
                    ], spacing=15)
                )
            ], tight=True)
        )
    )

    def abrir_modal_control(id_paciente):
        paciente_en_edicion.value = str(id_paciente)
        txt_glicemia_modal.value = ""
        dd_momento_modal.value = "Ayunas" 
        page.dialog = modal_control_rapido
        modal_control_rapido.open = True
        page.update() 

    # ==========================================
    # 4. SISTEMA DE BÚSQUEDA EN TIEMPO REAL
    # ==========================================
    def filtrar_pacientes(e):
        query = e.control.value.lower()
        
        visibles_urg = 0
        for wrapper in row_urgencias.controls:
            info_paciente = str(wrapper.data).lower()
            wrapper.visible = query in info_paciente
            if wrapper.visible: visibles_urg += 1
            
        visibles_seg = 0
        for wrapper in row_seguimiento.controls:
            info_paciente = str(wrapper.data).lower()
            wrapper.visible = query in info_paciente
            if wrapper.visible: visibles_seg += 1
            
        visibles_est = 0
        for wrapper in row_estables.controls:
            info_paciente = str(wrapper.data).lower()
            wrapper.visible = query in info_paciente
            if wrapper.visible: visibles_est += 1

        bloque_urgencias.visible = visibles_urg > 0
        bloque_seguimiento.visible = visibles_seg > 0
        bloque_estables.visible = visibles_est > 0
        
        page.update()

    buscador = ft.TextField(
        hint_text="Buscar paciente (Nombre, Apellido o DNI)...", prefix_icon=ft.icons.SEARCH,
        border_radius=8, height=40, text_size=13, content_padding=ft.padding.only(left=10, right=10, top=5, bottom=5),
        filled=True, bgcolor="white", border_color="#e0e4e8", on_change=filtrar_pacientes 
    )

    # ==========================================
    # 5. FUNCIÓN PARA CREAR TARJETAS 
    # ==========================================
    def crear_tarjeta_paciente(nombre, genero, glicemia, tendencia, estado_final, hba1c="N/A", adherencia=[False, False, False], dni="", id_paciente="", p_data={}):
        if estado_final == "Alarma":
            c_tema = COLOR_URGENCIA; bg_card = BG_URGENCIA; icono_estado = ft.icons.WARNING_AMBER_ROUNDED
        elif estado_final == "Riesgo":
            c_tema = COLOR_SEGUIMIENTO; bg_card = BG_SEGUIMIENTO; icono_estado = ft.icons.REMOVE_RED_EYE
        else:
            c_tema = COLOR_ESTABLE; bg_card = BG_ESTABLE; icono_estado = ft.icons.HEALTH_AND_SAFETY

        icono_gen = ft.icons.FACE_3 if genero == "F" else ft.icons.FACE

        iconos_adh = ft.Row([
            ft.Icon(ft.icons.MEDICATION, size=13, color="#4caf50" if adherencia[0] else "#bdc3c7", tooltip="Medicación"),
            ft.Icon(ft.icons.RESTAURANT, size=13, color="#4caf50" if adherencia[1] else "#bdc3c7", tooltip="Dieta"),
            ft.Icon(ft.icons.DIRECTIONS_RUN, size=13, color="#4caf50" if adherencia[2] else "#bdc3c7", tooltip="Actividad Física")
        ], spacing=5)

        es_hba1c_alta = False
        try:
            if hba1c != "N/A" and float(hba1c.replace(',', '.')) >= 9: es_hba1c_alta = True
        except: pass

        tamano_letra = 11
        if len(nombre) > 28: tamano_letra = 8.5
        elif len(nombre) > 22: tamano_letra = 9.5
        elif len(nombre) > 18: tamano_letra = 10

        cabecera = ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.CircleAvatar(content=ft.Icon(icono_gen, color=c_tema, size=14), bgcolor="white", radius=12), 
                    ft.Text(nombre, weight="bold", size=tamano_letra, color=TEXT_TITLE, expand=True, max_lines=2, overflow=ft.TextOverflow.ELLIPSIS)
                ], alignment=ft.MainAxisAlignment.START, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Row([ft.Text(str(glicemia), size=24, weight="bold", color=c_tema), ft.Column([ft.Text("mg/dL", size=9, color=TEXT_SUB, weight="bold"), ft.Icon(icono_estado, size=12, color=c_tema)], spacing=0)], alignment=ft.MainAxisAlignment.START, spacing=5),
                ft.Row([ft.Icon(ft.icons.ACCESS_TIME, size=11, color=TEXT_SUB), ft.Text(tendencia, size=10, color=TEXT_SUB, italic=True)], spacing=3),
            ], spacing=6),
            height=85 
        )

        btn_ficha = ft.ElevatedButton(
            content=ft.Row([ft.Icon(ft.icons.FOLDER_SHARED, size=11, color=TEXT_TITLE), ft.Text("Ficha", size=10, weight="bold", color=TEXT_TITLE)], alignment=ft.MainAxisAlignment.CENTER, spacing=3), 
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6), padding=0), height=26, bgcolor="white", expand=1, 
            on_click=lambda e, p=p_data, n=nombre: abrir_modal_ficha(p, n)
        )
        
        btn_control = ft.ElevatedButton(
            content=ft.Row([ft.Icon(ft.icons.ADD_CHART, size=11, color="white"), ft.Text("Control", size=10, weight="bold", color="white")], alignment=ft.MainAxisAlignment.CENTER, spacing=3), 
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6), padding=0), height=26, bgcolor="#1f3b5c", expand=1, 
            on_click=lambda e, pid=id_paciente: abrir_modal_control(pid)
        )
        
        btn_llamar = ft.ElevatedButton(
            content=ft.Row([ft.Icon(ft.icons.PHONE, size=11, color="white"), ft.Text("Llamar", size=10, weight="bold", color="white")], alignment=ft.MainAxisAlignment.CENTER, spacing=3), 
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6), padding=0), height=26, bgcolor=c_tema, expand=1, 
            on_click=mostrar_mensaje_pro
        )

        botones_accion = [btn_control, btn_ficha, btn_llamar]
        fila_botones = ft.Row(botones_accion, spacing=5)

        bloque_inferior = ft.Container(
            content=ft.Column([
                ft.Row([ft.Text("HbA1c:", size=10, weight="bold", color=TEXT_TITLE), ft.Text(f"{hba1c}%", size=10, weight="bold", color=COLOR_URGENCIA if es_hba1c_alta else TEXT_TITLE)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Row([ft.Text("Adherencia:", size=10, color=TEXT_SUB), iconos_adh], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                fila_botones 
            ], spacing=6), 
            padding=ft.padding.only(top=5), opacity=0, animate_opacity=ft.animation.Animation(250, "easeIn")
        )

        tarjeta = ft.Container(
            content=ft.Column([cabecera, bloque_inferior], spacing=0),
            width=210, height=115, top=0, left=0, padding=12, 
            bgcolor=bg_card, border_radius=12, border=ft.border.all(1, ft.colors.with_opacity(0.4, c_tema)),
            shadow=ft.BoxShadow(blur_radius=5, color=ft.colors.with_opacity(0.1, c_tema), offset=ft.Offset(0, 2)),
            clip_behavior=ft.ClipBehavior.HARD_EDGE, animate_size=ft.animation.Animation(250, "easeOutExpo"),
            on_click=lambda e: None 
        )

        wrapper = ft.Stack(
            controls=[ft.Container(width=210, height=115), tarjeta],
            width=210, height=115, clip_behavior=ft.ClipBehavior.NONE,
            data=f"{nombre} {dni}" 
        )

        def animar_tarjeta(e):
            if e.data == "true":
                tarjeta.height = 185 
                wrapper.height = 185 
                bloque_inferior.opacity = 1 
                tarjeta.shadow = ft.BoxShadow(blur_radius=20, spread_radius=2, color=ft.colors.with_opacity(0.4, c_tema), offset=ft.Offset(0, 10))
                if tarjeta in wrapper.controls:
                    wrapper.controls.remove(tarjeta)
                    wrapper.controls.append(tarjeta)
            else:
                tarjeta.height = 115 
                wrapper.height = 115 
                bloque_inferior.opacity = 0 
                tarjeta.shadow = ft.BoxShadow(blur_radius=5, spread_radius=0, color=ft.colors.with_opacity(0.1, c_tema), offset=ft.Offset(0, 2))
            wrapper.update()

        tarjeta.on_hover = animar_tarjeta
        return wrapper

    # ==========================================
    # 6. BLOQUES Y FILAS (DISEÑO FLUIDO)
    # ==========================================
    row_urgencias = ft.Row(wrap=True, spacing=15, run_spacing=15, vertical_alignment=ft.CrossAxisAlignment.START)
    row_seguimiento = ft.Row(wrap=True, spacing=15, run_spacing=15, vertical_alignment=ft.CrossAxisAlignment.START)
    row_estables = ft.Row(wrap=True, spacing=15, run_spacing=15, vertical_alignment=ft.CrossAxisAlignment.START)

    def crear_bloque_grupo(titulo, color_tema, carrusel):
        return ft.Container(
            content=ft.Column([
                ft.Row([ft.Icon(ft.icons.CIRCLE, color=color_tema, size=12), ft.Text(titulo, size=14, weight="bold", color=TEXT_TITLE)]),
                carrusel
            ], spacing=10),
            bgcolor=ft.colors.TRANSPARENT, clip_behavior=ft.ClipBehavior.NONE,
            visible=False 
        )

    bloque_urgencias = crear_bloque_grupo("Atención Inmediata", COLOR_URGENCIA, row_urgencias)
    bloque_seguimiento = crear_bloque_grupo("Seguimiento", COLOR_SEGUIMIENTO, row_seguimiento)
    bloque_estables = crear_bloque_grupo("Estables", COLOR_ESTABLE, row_estables)

    # ==========================================
    # 7. CARGA DE DATOS CORREGIDA (JOIN + HISTORIAL)
    # ==========================================
    def cargar_datos_monitoreo():
        try:
            es_demo = not id_sede_actual or str(id_sede_actual) == "None"
            
            # 1. Traemos los monitoreos + Datos estrictamente demográficos (ya no pide hba1c aquí)
            res_gl = supabase.table("monitoreo_glicemia").select("id_paciente, glicemia, clasificacion, fecha_control, created_at, pacientes!inner(nombres, apellidos, sexo, id_establecimiento, dni, edad, telefono, email)").order("created_at", desc=True).execute()
            
            # 2. Traemos el historial más reciente para obtener los datos clínicos
            res_hist = supabase.table("historial_evaluaciones").select("id_paciente, hba1c, toma_medicacion, cumple_dieta, actividad_fisica").order("created_at", desc=True).execute()
            
            dict_hist = {}
            if hasattr(res_hist, 'data') and res_hist.data:
                for h in res_hist.data:
                    pid_h = str(h["id_paciente"])
                    if pid_h not in dict_hist: 
                        dict_hist[pid_h] = h # Al estar en desc, guarda la más reciente

            datos = []
            if hasattr(res_gl, 'data') and res_gl.data: datos = res_gl.data
            elif isinstance(res_gl, dict) and "data" in res_gl: datos = res_gl["data"]
            
            if not es_demo: 
                datos = [d for d in datos if d.get('pacientes', {}).get('id_establecimiento') == id_sede_actual]
            
            datos.sort(key=lambda x: str(x.get('created_at', '')), reverse=True) 
            
            pacientes_unicos = {}
            for d in datos:
                pid = str(d.get('id_paciente'))
                if not pid or pid == "None": continue
                
                p_info = d.get('pacientes') or {} 
                llave_unica = str(p_info.get('dni', '')).strip() or str(p_info.get('nombres', '')).strip() or pid
                
                if llave_unica not in pacientes_unicos:
                    pacientes_unicos[llave_unica] = d 
            
            fecha_hoy_str = datetime.now().strftime("%Y-%m-%d")
            
            row_urgencias.controls.clear()
            row_seguimiento.controls.clear()
            row_estables.controls.clear()

            for llave, info in pacientes_unicos.items():
                
                p_data = info.get('pacientes') or {}
                pid = str(info.get('id_paciente'))
                
                # Rescatamos los datos clínicos de su último historial
                hist_data = dict_hist.get(pid, {})
                
                # Unificamos demográficos + clínicos para enviarlos al Modal de Ficha
                datos_completos_paciente = {**p_data, **hist_data}

                nombres_db, apellidos_db = str(p_data.get('nombres', '')).strip(), str(p_data.get('apellidos', '')).strip()
                nombre = f"{apellidos_db}, {nombres_db}".upper() if apellidos_db else nombres_db.upper() if nombres_db else "DESCONOCIDO"

                dni = p_data.get('dni', '')
                sexo = p_data.get('sexo', 'M')
                glicemia = info.get('glicemia', 0)
                fecha_c = info.get('fecha_control', '')
                
                tendencia = "Sin fecha"
                if fecha_c and str(fecha_c).strip() not in ["None", ""]:
                    fecha_limpia = str(fecha_c).split("T")[0].strip()
                    if fecha_limpia == fecha_hoy_str: tendencia = "Reciente"
                    else:
                        try:
                            dias = (datetime.now() - datetime.strptime(fecha_limpia, "%Y-%m-%d")).days
                            tendencia = f"Hace {max(0, dias)} días"
                        except: pass

                hba1c_val = str(hist_data.get('hba1c', 'N/A'))
                try: h_num = float(hba1c_val.replace(',', '.'))
                except: h_num = 0.0

                clas_glicemia = info.get('clasificacion', 'Estable')

                if clas_glicemia == "Alarma" or h_num >= 9.0:
                    estado_final = "Alarma"
                elif clas_glicemia == "Riesgo" or (7.0 <= h_num < 9.0):
                    estado_final = "Riesgo"
                else:
                    estado_final = "Estable"

                # Adherencia leída desde el historial clínico
                adh = [hist_data.get('toma_medicacion', False), hist_data.get('cumple_dieta', False), hist_data.get('actividad_fisica', False)]

                tarjeta = crear_tarjeta_paciente(nombre, sexo, glicemia, tendencia, estado_final, hba1c_val, adh, dni, pid, datos_completos_paciente) 
                
                if estado_final == "Alarma": row_urgencias.controls.append(tarjeta)
                elif estado_final == "Riesgo": row_seguimiento.controls.append(tarjeta)
                else: row_estables.controls.append(tarjeta)
                
            bloque_urgencias.visible = len(row_urgencias.controls) > 0
            bloque_seguimiento.visible = len(row_seguimiento.controls) > 0
            bloque_estables.visible = len(row_estables.controls) > 0
                
            page.update()
        except Exception as e:
            print(f"Error cargando monitoreo: {e}")
            traceback.print_exc()

    cargar_datos_monitoreo()

    # ==========================================
    # 8. DISEÑO FLUIDO
    # ==========================================
    capas_fluidas = ft.Column(
        controls=[
            bloque_urgencias,
            bloque_seguimiento,
            bloque_estables
        ],
        spacing=30 
    )

    return ft.Container(
        expand=True, bgcolor=BG_COLOR, padding=ft.padding.only(top=10, left=30, right=30, bottom=50), alignment=ft.alignment.top_left,
        content=ft.Column([
            ft.Row([ft.Text("Panel de Monitoreo Clínico", size=24, weight="bold", color=TEXT_TITLE), ft.Container(content=buscador, width=350)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Container(height=15),
            capas_fluidas
        ], scroll=ft.ScrollMode.AUTO)
    )