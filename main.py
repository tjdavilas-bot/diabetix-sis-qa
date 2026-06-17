import flet as ft
from database import supabase, ID_SEDE_ACTUAL
from fact_riesgo import crear_vista_fact_riesgo
from dashboard import crear_vista_dashboard
from pacientes import crear_vista_pacientes
from monitoreo import crear_vista_monitoreo
from evaluacion import crear_vista_evaluacion 

# 1. NUEVA IMPORTACIÓN: Traemos el módulo de reportes
from reportes import crear_vista_reportes

def main(page: ft.Page):
    page.title = "SISDIG Web Portal"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#f4f6f9"  
    
    page.padding = 0
    page.spacing = 0

    STETHOSCOPE_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><path fill="#a38cf4" d="M432 0h-16c-26.5 0-48 21.5-48 48v114.7c0 35.3-28.7 64-64 64s-64-28.7-64-64V48c0-26.5-21.5-48-48-48h-16c-26.5 0-48 21.5-48 48v114.7C128 231.5 184.5 288 256 288s128-56.5 128-125.3V48c0-26.5-21.5-48-48-48zM256 320c-80.4 0-148.5-51.4-171.2-123.1C35.2 216.5 0 268.1 0 328c0 75.1 60.9 136 136 136h240c75.1 0 136-60.9 136-136 0-59.9-35.2-111.5-84.8-131.1C404.5 268.6 336.4 320 256 320z"/></svg>"""

    content_area = ft.Container(expand=True, padding=0)
    textos_menu = []

    def cambiar_vista(vista_id):
        if vista_id == "dashboard":
            content_area.content = crear_vista_dashboard(page, supabase, ID_SEDE_ACTUAL)
        elif vista_id == "pacientes":
            content_area.content = crear_vista_pacientes(page, supabase, ID_SEDE_ACTUAL)
        elif vista_id == "evaluacion":
            content_area.content = crear_vista_evaluacion(page, supabase, ID_SEDE_ACTUAL)
        elif vista_id == "monitoreo":
            content_area.content = crear_vista_monitoreo(page, supabase, ID_SEDE_ACTUAL)
        elif vista_id == "riesgo":
            content_area.content = crear_vista_fact_riesgo(page, supabase, ID_SEDE_ACTUAL)
        # 2. NUEVA RUTA: Agregamos el enrutador para los reportes
        elif vista_id == "reportes": 
            content_area.content = crear_vista_reportes(page, supabase, ID_SEDE_ACTUAL)
        page.update()

    def handle_sidebar_hover(e):
        sidebar.width = 200 if e.data == "true" else 70
        for t in textos_menu: t.visible = (e.data == "true")
        page.update()

    def create_menu_item(icon, text, vista_id, icon_color="white"):
        txt = ft.Text(text, visible=False, weight="w500", color="white", size=13)
        textos_menu.append(txt)
        return ft.Container(
            content=ft.Row([ft.Icon(icon, color=icon_color, size=20), txt], spacing=15),
            padding=ft.padding.only(left=22, top=12, bottom=12),
            border_radius=10,
            on_click=lambda _: cambiar_vista(vista_id),
            on_hover=lambda e: setattr(e.control, "bgcolor", "white10" if e.data=="true" else "transparent") or page.update()
        )

    # --- MENÚ LATERAL ---
    sidebar = ft.Container(
        content=ft.Column([
            ft.Container(height=20),
            
            ft.Container(
                content=ft.Column([
                    ft.Image(src=STETHOSCOPE_SVG, width=30),
                    ft.Text("SISDIG", size=11, weight="bold", color="#4a90e2", text_align=ft.TextAlign.CENTER)
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER), 
                alignment=ft.alignment.center
            ),
            
            ft.Divider(height=20, color="white10"),
            create_menu_item(ft.icons.DASHBOARD_ROUNDED, "Dashboard", "dashboard", "#3ecf8e"),
            create_menu_item(ft.icons.PERSON_SEARCH_ROUNDED, "Pacientes", "pacientes", "#4a90e2"),
            create_menu_item(ft.icons.MEDICAL_INFORMATION, "Evaluación Clínica", "evaluacion", "#a38cf4"), 
            create_menu_item(ft.icons.MONITOR_HEART, "Monitoreo", "monitoreo", "#f1c40f"),
            create_menu_item(ft.icons.NOTIFICATIONS_ACTIVE_OUTLINED, "Alertas", "riesgo", "#f44336"),
            
            # 3. NUEVO BOTÓN: Agregamos el ítem visual al menú lateral
            create_menu_item(ft.icons.INSERT_CHART_OUTLINED, "Reportes MINSA", "reportes", "#00bcd4"),

        ], spacing=10),
        width=70, 
        bgcolor="#1e293b", 
        animate=ft.Animation(400, "decelerate"),
        on_hover=handle_sidebar_hover,
        border_radius=ft.border_radius.only(top_right=20, bottom_right=20),
        shadow=ft.BoxShadow(blur_radius=15, color=ft.colors.with_opacity(0.2, "black"))
    )

    page.add(ft.Row([sidebar, content_area], spacing=0, expand=True))
    
    cambiar_vista("dashboard")

ft.app(target=main, view=ft.AppView.WEB_BROWSER)