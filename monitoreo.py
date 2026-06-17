import flet as ft
from datetime import datetime
import traceback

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
    # 2. SISTEMA DE BÚSQUEDA EN TIEMPO REAL
    # ==========================================
    def filtrar_pacientes(e):
        query = e.control.value.lower()
        for row in [row_urgencias, row_seguimiento, row_estables]:
            for wrapper in row.controls:
                info_paciente = str(wrapper.data).lower()
                wrapper.visible = query in info_paciente
        page.update()

    buscador = ft.TextField(
        hint_text="Buscar paciente (Nombre, Apellido o DNI)...",
        prefix_icon=ft.icons.SEARCH,
        border_radius=8,
        height=40,
        text_size=13,
        content_padding=ft.padding.only(left=10, right=10, top=5, bottom=5),
        filled=True,
        bgcolor="white",
        border_color="#e0e4e8",
        on_change=filtrar_pacientes 
    )

    # ==========================================
    # 3. FUNCIÓN PARA CREAR TARJETAS (DINÁMICA SEGÚN RIESGO)
    # ==========================================
    def crear_tarjeta_paciente(nombre, genero, glicemia, tendencia, estado, hba1c="N/A", adherencia=[False, False, False], dni=""):
        if estado == "Alarma":
            c_tema = COLOR_URGENCIA; bg_card = BG_URGENCIA; icono_estado = ft.icons.WARNING_AMBER_ROUNDED
        elif estado == "Riesgo":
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

        # CABECERA FIJA
        cabecera = ft.Container(
            content=ft.Column([
                ft.Row([ft.CircleAvatar(content=ft.Icon(icono_gen, color=c_tema, size=14), bgcolor="white", radius=12), ft.Text(nombre[:15] + "..." if len(nombre)>15 else nombre, weight="bold", size=11, color=TEXT_TITLE)], alignment=ft.MainAxisAlignment.START),
                ft.Row([ft.Text(str(glicemia), size=24, weight="bold", color=c_tema), ft.Column([ft.Text("mg/dL", size=9, color=TEXT_SUB, weight="bold"), ft.Icon(icono_estado, size=12, color=c_tema)], spacing=0)], alignment=ft.MainAxisAlignment.START, spacing=5),
                ft.Row([ft.Icon(ft.icons.ACCESS_TIME, size=11, color=TEXT_SUB), ft.Text(tendencia, size=10, color=TEXT_SUB, italic=True)], spacing=3),
            ], spacing=6),
            height=75 
        )

        # BOTONES INTELIGENTES SEGÚN EL RIESGO
        btn_ficha = ft.ElevatedButton(content=ft.Row([ft.Icon(ft.icons.FOLDER_SHARED, size=11, color=TEXT_TITLE), ft.Text("Ficha", size=10, weight="bold", color=TEXT_TITLE)], alignment=ft.MainAxisAlignment.CENTER, spacing=3), style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6), padding=0), height=26, bgcolor="white", expand=1, on_click=mostrar_mensaje_pro)
        btn_llamar = ft.ElevatedButton(content=ft.Row([ft.Icon(ft.icons.PHONE, size=11, color="white"), ft.Text("Llamar", size=10, weight="bold", color="white")], alignment=ft.MainAxisAlignment.CENTER, spacing=3), style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6), padding=0), height=26, bgcolor=c_tema, expand=1, on_click=mostrar_mensaje_pro)
        
        # Si está en Alarma o Riesgo, mostramos los dos. Si no, solo Ficha
        botones_accion = [btn_ficha, btn_llamar] if estado in ["Alarma", "Riesgo"] else [btn_ficha]
        fila_botones = ft.Row(botones_accion, spacing=5)

        # BLOQUE INFERIOR
        bloque_inferior = ft.Container(
            content=ft.Column([
                ft.Row([ft.Text("HbA1c:", size=10, weight="bold", color=TEXT_TITLE), ft.Text(f"{hba1c}%", size=10, weight="bold", color=COLOR_URGENCIA if es_hba1c_alta else TEXT_TITLE)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Row([ft.Text("Adherencia:", size=10, color=TEXT_SUB), iconos_adh], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                fila_botones 
            ], spacing=6), 
            padding=ft.padding.only(top=5), 
            opacity=0,  
            animate_opacity=ft.animation.Animation(250, "easeIn")
        )

        # TARJETA PRINCIPAL
        tarjeta = ft.Container(
            content=ft.Column([cabecera, bloque_inferior], spacing=0),
            width=200, 
            height=105, 
            top=0, left=0, 
            padding=12, 
            bgcolor=bg_card, 
            border_radius=12, border=ft.border.all(1, ft.colors.with_opacity(0.4, c_tema)),
            shadow=ft.BoxShadow(blur_radius=5, color=ft.colors.with_opacity(0.1, c_tema), offset=ft.Offset(0, 2)),
            clip_behavior=ft.ClipBehavior.HARD_EDGE, 
            animate_size=ft.animation.Animation(250, "easeOutExpo"),
            on_click=lambda e: None 
        )

        # WRAPPER DINÁMICO
        wrapper = ft.Stack(
            controls=[
                ft.Container(width=200, height=105), 
                tarjeta 
            ],
            width=200, height=105, 
            clip_behavior=ft.ClipBehavior.NONE,
            data=f"{nombre} {dni}" 
        )

        def animar_tarjeta(e):
            if e.data == "true":
                tarjeta.height = 175 
                wrapper.height = 175 
                bloque_inferior.opacity = 1 
                tarjeta.shadow = ft.BoxShadow(blur_radius=20, spread_radius=2, color=ft.colors.with_opacity(0.4, c_tema), offset=ft.Offset(0, 10))
                
                if tarjeta in wrapper.controls:
                    wrapper.controls.remove(tarjeta)
                    wrapper.controls.append(tarjeta)
            else:
                tarjeta.height = 105 
                wrapper.height = 105 
                bloque_inferior.opacity = 0 
                tarjeta.shadow = ft.BoxShadow(blur_radius=5, spread_radius=0, color=ft.colors.with_opacity(0.1, c_tema), offset=ft.Offset(0, 2))
            
            wrapper.update()

        tarjeta.on_hover = animar_tarjeta
        return wrapper

    # ==========================================
    # 4. BLOQUES Y FILAS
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
            bgcolor=ft.colors.TRANSPARENT,
            clip_behavior=ft.ClipBehavior.NONE
        )

    # ==========================================
    # 5. CARGA DE DATOS (CRONOLOGÍA ESTRICTA)
    # ==========================================
    def cargar_datos_monitoreo():
        try:
            es_demo = not id_sede_actual or str(id_sede_actual) == "None"
            
            # ORDEN CRONOLÓGICO: Traemos de Supabase ordenando del más nuevo al más viejo
            res = supabase.table("monitoreo_glicemia").select("id_paciente, glicemia, clasificacion, fecha_control, created_at, pacientes!inner(nombres, sexo, id_establecimiento, hba1c, toma_medicacion, cumple_dieta, actividad_fisica, dni)").order("created_at", desc=True).execute()
            
            datos = []
            if hasattr(res, 'data') and res.data: datos = res.data
            elif isinstance(res, dict) and "data" in res: datos = res["data"]
            
            if not es_demo: 
                datos = [d for d in datos if d.get('pacientes', {}).get('id_establecimiento') == id_sede_actual]
            
            # Aseguramos localmente el orden: Más reciente primero
            datos.sort(key=lambda x: str(x.get('created_at', '')), reverse=True) 
            
            pacientes_unicos = {}
            for d in datos:
                pid = d.get('id_paciente')
                if not pid: continue
                
                # LA MAGIA: Al venir ordenados del más nuevo al más viejo, el primero que 
                # entra al diccionario es la "Verdad Absoluta" de hoy. Ignoramos el resto del historial.
                if pid not in pacientes_unicos:
                    pacientes_unicos[pid] = d 
            
            fecha_hoy_str = datetime.now().strftime("%Y-%m-%d")

            for pid, info in pacientes_unicos.items():
                p_data = info.get('pacientes', {})
                nombre = p_data.get('nombres', 'Desconocido')
                dni = p_data.get('dni', '')
                sexo = p_data.get('sexo', 'M')
                clas = info.get('clasificacion', 'Controlado')
                glicemia = info.get('glicemia', 0)
                fecha_c = info.get('fecha_control', '')
                
                tendencia = "Sin fecha"
                if fecha_c and str(fecha_c).strip() != "None":
                    fecha_limpia = str(fecha_c).split("T")[0].strip()
                    if fecha_limpia == fecha_hoy_str: tendencia = "Reciente"
                    else:
                        try:
                            dias = (datetime.now() - datetime.strptime(fecha_limpia, "%Y-%m-%d")).days
                            tendencia = f"Hace {max(0, dias)} días"
                        except ValueError: pass

                hba1c_val = str(p_data.get('hba1c', 'N/A'))
                adh = [
                    p_data.get('toma_medicacion', False),
                    p_data.get('cumple_dieta', False),
                    p_data.get('actividad_fisica', False)
                ]

                tarjeta = crear_tarjeta_paciente(nombre, sexo, glicemia, tendencia, clas, hba1c_val, adh, dni)
                
                if clas == "Alarma": row_urgencias.controls.append(tarjeta)
                elif clas == "Riesgo": row_seguimiento.controls.append(tarjeta)
                else: row_estables.controls.append(tarjeta)
                
            page.update()
        except Exception as e:
            print(f"Error cargando monitoreo: {e}")
            traceback.print_exc()

    cargar_datos_monitoreo()

    # ==========================================
    # 6. CAPAS ABSOLUTAS
    # ==========================================
    capas_principales = ft.Stack(
        controls=[
            ft.Container(crear_bloque_grupo("Estables", COLOR_ESTABLE, row_estables), top=460, left=0, right=0),
            ft.Container(crear_bloque_grupo("Seguimiento", COLOR_SEGUIMIENTO, row_seguimiento), top=230, left=0, right=0),
            ft.Container(crear_bloque_grupo("Atención Inmediata", COLOR_URGENCIA, row_urgencias), top=0, left=0, right=0),
        ],
        height=800,
        clip_behavior=ft.ClipBehavior.NONE
    )

    return ft.Container(
        expand=True, 
        bgcolor=BG_COLOR, 
        padding=ft.padding.only(top=10, left=30, right=30, bottom=50), 
        alignment=ft.alignment.top_left,
        content=ft.Column([
            ft.Row([
                ft.Text("Panel de Monitoreo Clínico", size=24, weight="bold", color=TEXT_TITLE),
                ft.Container(content=buscador, width=350) 
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Container(height=15),
            capas_principales
        ], scroll=ft.ScrollMode.AUTO)
    )