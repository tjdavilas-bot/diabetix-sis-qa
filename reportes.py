import flet as ft
from datetime import datetime
import traceback

def crear_vista_reportes(page: ft.Page, supabase, id_sede):
    
    # ==========================================
    # 1. EL GANCHO COMERCIAL (MENSAJE PRO)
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
    # 2. CONTROLES DE FILTRO (Visuales para el demo)
    # ==========================================
    meses = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
    mes_actual = meses[datetime.now().month - 1]
    
    dd_mes = ft.Dropdown(
        value=mes_actual,
        options=[ft.dropdown.Option(m) for m in meses],
        width=150, height=40, text_size=13, content_padding=10,
        border_color="#e0e4e8", focused_border_color="#00bcd4"
    )
    
    dd_anio = ft.Dropdown(
        value=str(datetime.now().year),
        options=[ft.dropdown.Option(str(y)) for y in range(2023, 2030)],
        width=100, height=40, text_size=13, content_padding=10,
        border_color="#e0e4e8", focused_border_color="#00bcd4"
    )

    btn_exportar = ft.ElevatedButton(
        content=ft.Row([ft.Icon(ft.icons.TABLE_VIEW, color="white", size=16), ft.Text("Exportar Formato MINSA (Excel)", color="white", weight="bold", size=13)], spacing=5),
        bgcolor="#27ae60", # Verde Excel
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8), padding=15),
        on_click=mostrar_mensaje_pro
    )

    # ==========================================
    # 3. TARJETAS DE INDICADORES (KPIs)
    # ==========================================
    lbl_total = ft.Text("0", size=26, weight="bold", color="#2c3e50")
    lbl_hombres = ft.Text("0", size=22, weight="bold", color="#4a90e2")
    lbl_mujeres = ft.Text("0", size=22, weight="bold", color="#e74c3c")
    lbl_riesgo = ft.Text("0", size=22, weight="bold", color="#d32f2f")

    def crear_tarjeta(titulo, valor, icono, color_tema):
        return ft.Container(
            content=ft.Row([
                ft.Container(content=ft.Icon(icono, color=color_tema, size=30), padding=15, bgcolor=ft.colors.with_opacity(0.1, color_tema), border_radius=12),
                ft.Column([
                    ft.Text(titulo, size=11, color="#7f8c8d", weight="bold"),
                    valor
                ], spacing=2, alignment=ft.MainAxisAlignment.CENTER)
            ], spacing=15),
            expand=True, bgcolor="white", padding=15, border_radius=12,
            border=ft.border.all(1, "#e0e4e8"),
            shadow=ft.BoxShadow(blur_radius=10, color=ft.colors.with_opacity(0.05, "black"), offset=ft.Offset(0, 4))
        )

    fila_kpis = ft.Row([
        crear_tarjeta("PACIENTES EN SEGUIMIENTO", lbl_total, ft.icons.PEOPLE, "#00bcd4"),
        crear_tarjeta("PACIENTES HOMBRES", lbl_hombres, ft.icons.MALE, "#4a90e2"),
        crear_tarjeta("PACIENTES MUJERES", lbl_mujeres, ft.icons.FEMALE, "#e74c3c"),
        crear_tarjeta("ALTO RIESGO (HbA1c > 9%)", lbl_riesgo, ft.icons.WARNING_ROUNDED, "#d32f2f"),
    ], spacing=15)

    # ==========================================
    # 4. TABLA EPIDEMIOLÓGICA (Simulación del Excel MINSA)
    # ==========================================
    def col_header(texto): 
        return ft.DataColumn(ft.Container(ft.Text(texto, size=11, weight="bold", color="#1f3b5c", text_align="center"), alignment=ft.alignment.center))

    tabla_minsa = ft.DataTable(
        heading_row_color="#e0f7fa", # Fondo cyan clarito para la cabecera
        data_row_max_height=45, divider_thickness=1, column_spacing=30,
        columns=[
            col_header("GRUPO ETARIO"), 
            col_header("HOMBRES"), 
            col_header("MUJERES"), 
            col_header("TOTAL"),
            col_header("CONTROLADOS (<7%)"),
            col_header("NO CONTROLADOS"),
        ], rows=[]
    )

    # ==========================================
    # 5. LÓGICA DE PROCESAMIENTO DE DATOS
    # ==========================================
    def procesar_datos_minsa():
        try:
            es_demo = not id_sede or str(id_sede) == "None"
            if es_demo: res = supabase.table("pacientes").select("*").execute()
            else: res = supabase.table("pacientes").select("*").eq("id_establecimiento", id_sede).execute()
            
            datos = res.data if hasattr(res, 'data') and res.data else (res["data"] if isinstance(res, dict) and "data" in res else [])

            # Contadores globales
            t_hombres = 0; t_mujeres = 0; t_riesgo = 0
            
            # Grupos etarios: [Hombres, Mujeres, Controlados, No Controlados]
            grupos = {
                "18 a 29 años": [0, 0, 0, 0],
                "30 a 39 años": [0, 0, 0, 0],
                "40 a 59 años": [0, 0, 0, 0],
                "60 a más años": [0, 0, 0, 0]
            }

            for p in datos:
                # 1. Extraer datos seguros
                sexo = p.get("sexo", "M")
                try: edad = int(p.get("edad") or 0)
                except: edad = 0
                try: hba1c = float(p.get("hba1c") or 0.0)
                except: hba1c = 0.0

                # 2. Llenar KPIs globales
                if sexo == "M": t_hombres += 1
                elif sexo == "F": t_mujeres += 1
                if hba1c >= 9.0: t_riesgo += 1

                # 3. Clasificar por edad
                llave_grupo = None
                if 18 <= edad <= 29: llave_grupo = "18 a 29 años"
                elif 30 <= edad <= 39: llave_grupo = "30 a 39 años"
                elif 40 <= edad <= 59: llave_grupo = "40 a 59 años"
                elif edad >= 60: llave_grupo = "60 a más años"

                # Llenar la matriz del grupo
                if llave_grupo:
                    if sexo == "M": grupos[llave_grupo][0] += 1
                    elif sexo == "F": grupos[llave_grupo][1] += 1
                    
                    if 0 < hba1c <= 7.0: grupos[llave_grupo][2] += 1  # Controlados
                    else: grupos[llave_grupo][3] += 1                 # No Controlados / Sin dato

            # 4. Actualizar Textos
            lbl_total.value = str(len(datos))
            lbl_hombres.value = str(t_hombres)
            lbl_mujeres.value = str(t_mujeres)
            lbl_riesgo.value = str(t_riesgo)

            # 5. Llenar Tabla Visual
            tabla_minsa.rows.clear()
            for nombre_grupo, valores in grupos.items():
                total_grupo = valores[0] + valores[1]
                tabla_minsa.rows.append(ft.DataRow(cells=[
                    ft.DataCell(ft.Text(nombre_grupo, weight="bold", color="#2c3e50")),
                    ft.DataCell(ft.Container(ft.Text(str(valores[0]), color="#7f8c8d"), alignment=ft.alignment.center)),
                    ft.DataCell(ft.Container(ft.Text(str(valores[1]), color="#7f8c8d"), alignment=ft.alignment.center)),
                    ft.DataCell(ft.Container(ft.Text(str(total_grupo), weight="bold", color="#00bcd4"), alignment=ft.alignment.center)),
                    ft.DataCell(ft.Container(ft.Text(str(valores[2]), color="#27ae60", weight="bold"), alignment=ft.alignment.center)),
                    ft.DataCell(ft.Container(ft.Text(str(valores[3]), color="#e74c3c"), alignment=ft.alignment.center)),
                ]))
            
            page.update()
        except Exception as ex:
            print(f"Error procesando reportes: {ex}")
            traceback.print_exc()

    # ==========================================
    # 6. ESTRUCTURA DE LA PANTALLA
    # ==========================================
    contenedor_tabla = ft.Container(
        content=ft.Column([
            ft.Row([
                ft.Row([ft.Icon(ft.icons.INSERT_CHART, color="#00bcd4"), ft.Text("RESUMEN EPIDEMIOLÓGICO", weight="bold", color="#1f3b5c", size=14)]),
                ft.Row([
                    ft.Icon(ft.icons.INFO_OUTLINE, color="#7f8c8d", size=16), 
                    ft.Text("Los datos se calculan en tiempo real basándose en los registros clínicos.", size=11, color="#7f8c8d", italic=True)
                ])
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Divider(height=10, color="transparent"),
            ft.Container(content=tabla_minsa, expand=True, alignment=ft.alignment.center) # Tabla centrada
        ]),
        bgcolor="white", border_radius=12, padding=25, expand=True,
        border=ft.border.all(1, "#e0e4e8"), shadow=ft.BoxShadow(blur_radius=10, color=ft.colors.with_opacity(0.05, "black"), offset=ft.Offset(0, 4))
    )

    procesar_datos_minsa()

    return ft.Container(
        content=ft.Column([
            # CABECERA
            ft.Row([
                ft.Column([
                    ft.Text("Módulo de Reportes MINSA", size=22, weight="bold", color="#1f3b5c"),
                    ft.Text("Estrategia Sanitaria de Daños No Transmisibles", size=12, color="#7f8c8d")
                ], spacing=2),
                ft.Row([
                    ft.Text("Periodo:", size=13, weight="bold", color="#2c3e50"),
                    dd_mes, dd_anio,
                    ft.Container(width=10),
                    btn_exportar
                ], spacing=10)
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            
            ft.Container(height=15),
            fila_kpis,
            ft.Container(height=15),
            contenedor_tabla
            
        ], expand=True),
        bgcolor="#f4f6f9", padding=30, expand=True
    )