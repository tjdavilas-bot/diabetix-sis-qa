import os
import flet as ft
from database import supabase, ID_SEDE_ACTUAL
from fact_riesgo import crear_vista_fact_riesgo
from dashboard import crear_vista_dashboard
from pacientes import crear_vista_pacientes
from monitoreo import crear_vista_monitoreo
from evaluacion import crear_vista_evaluacion
from reportes import crear_vista_reportes


def _obtener_sede_usuario(usuario: dict | None) -> str:
    if isinstance(usuario, dict):
        return (
            usuario.get("id_establecimiento")
            or usuario.get("id_sede")
            or ID_SEDE_ACTUAL
        )
    return ID_SEDE_ACTUAL


def construir_portal(page: ft.Page, usuario: dict | None = None):
    page.title = "SISDIG Web Portal"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#f4f6f9"
    page.padding = 0
    page.spacing = 0
    page.horizontal_alignment = ft.CrossAxisAlignment.START
    page.vertical_alignment = ft.MainAxisAlignment.START
    page.controls.clear()

    sede_actual = (
        page.session.get("id_sede")
        or _obtener_sede_usuario(usuario)
    )

    # Contenedor principal donde se inyectan las interfaces
    content_area = ft.Container(expand=True, bgcolor="#f4f6f9")

    # =======================================================
    # LÓGICA DE NAVEGACIÓN Y "ESTADO ACTIVO" PERMANENTE
    # =======================================================
    menu_items = []

    def cambiar_vista(vista_id):
        page.session.set("active_view", vista_id)

        for item in menu_items:
            icono = item.content.controls[0]
            texto = item.content.controls[1]

            if item.data == vista_id:
                item.bgcolor = "#334155"
                item.border = ft.border.only(left=ft.border.BorderSide(4, icono.color))
                texto.color = "white"
            else:
                item.bgcolor = "transparent"
                item.border = None
                texto.color = "#94a3b8"

            item.update()

        if vista_id == "dashboard":
            content_area.content = crear_vista_dashboard(page, supabase, sede_actual)
        elif vista_id == "pacientes":
            content_area.content = crear_vista_pacientes(page, supabase, sede_actual)
        elif vista_id == "evaluacion":
            content_area.content = crear_vista_evaluacion(page, supabase, sede_actual)
        elif vista_id == "monitoreo":
            content_area.content = crear_vista_monitoreo(page, supabase, sede_actual)
        elif vista_id == "riesgo":
            content_area.content = crear_vista_fact_riesgo(page, supabase, sede_actual)
        elif vista_id == "reportes":
            content_area.content = crear_vista_reportes(page, supabase, sede_actual)

        content_area.update()

    # =======================================================
    # CONSTRUCTOR DE BOTONES DEL MENÚ (Anti-Desbordamiento)
    # =======================================================
    def create_menu_item(icon_name, text, vista_id, icon_color):
        item_text = ft.Text(
            text,
            color="#94a3b8",
            size=12,
            weight="bold",
            opacity=0,
            animate_opacity=200,
            max_lines=1,
            overflow=ft.TextOverflow.ELLIPSIS,
        )

        item_container = ft.Container(
            content=ft.Row(
                [
                    ft.Icon(icon_name, color=icon_color, size=20),
                    item_text,
                ],
                alignment=ft.MainAxisAlignment.START,
                spacing=15,
                wrap=False,
            ),
            width=240,
            padding=ft.padding.symmetric(vertical=12, horizontal=23),
            border_radius=0,
            ink=True,
            data=vista_id,
            on_click=lambda _: cambiar_vista(vista_id),
        )

        def on_hover(e):
            if page.session.get("active_view") != vista_id:
                e.control.bgcolor = "#1e293b" if e.data == "true" else "transparent"
                e.control.update()

        item_container.on_hover = on_hover
        menu_items.append(item_container)
        return item_container

    # =======================================================
    # LOGO Y ESTRUCTURA DEL PANEL LATERAL
    # =======================================================
    logo_text = ft.Text(
        "SISDIG",
        size=12,
        weight="bold",
        color="#e2e8f0",
        text_align=ft.TextAlign.CENTER,
        opacity=0,
        animate_opacity=200,
    )

    logo_container = ft.Container(
        content=ft.Column(
            [
                ft.Container(
                    content=ft.Image(
                        src="logo_diabetix.png",
                        width=36,
                        height=36,
                        fit=ft.ImageFit.CONTAIN,
                    ),
                    bgcolor="white",
                    padding=6,
                    border_radius=12,
                    shadow=ft.BoxShadow(
                        blur_radius=10,
                        color=ft.colors.with_opacity(0.2, "black"),
                        offset=ft.Offset(0, 3),
                    ),
                ),
                logo_text,
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=6,
        ),
        width=70,
        alignment=ft.alignment.center,
        padding=ft.padding.only(top=20, bottom=10),
        animate=ft.Animation(300, "decelerate"),
    )

    usuario_label = (
        (usuario.get("username") or usuario.get("nombre_completo"))
        if isinstance(usuario, dict)
        else ""
    )
    user_text = ft.Text(
        usuario_label,
        color="#64748b",
        size=11,
        opacity=0,
        animate_opacity=200,
        max_lines=1,
        overflow=ft.TextOverflow.ELLIPSIS,
    )

    logout_text = ft.Text(
        "Cerrar sesión",
        color="#fca5a5",
        size=12,
        weight="bold",
        opacity=0,
        animate_opacity=200,
        max_lines=1,
        overflow=ft.TextOverflow.ELLIPSIS,
    )

    def cerrar_sesion(_=None):
        try:
            supabase.auth.sign_out()
        except Exception:
            pass

        page.session.clear()
        page.controls.clear()
        page.theme_mode = ft.ThemeMode.DARK
        page.bgcolor = "#0b0e14"
        page.padding = 0
        page.spacing = 0

        from login import crear_vista_login, _resolver_rol

        def al_iniciar_sesion(user, rol=None):
            rol_resuelto = rol if rol is not None else _resolver_rol(user)
            _redirigir_por_rol(page, user, rol_resuelto)

        page.add(crear_vista_login(page, supabase, on_login_success=al_iniciar_sesion))
        page.update()

    logout_button = ft.Container(
        content=ft.Row(
            [
                ft.Icon(ft.icons.LOGOUT_ROUNDED, color="#ef4444", size=20),
                logout_text,
            ],
            alignment=ft.MainAxisAlignment.START,
            spacing=15,
            wrap=False,
        ),
        width=240,
        padding=ft.padding.symmetric(vertical=12, horizontal=23),
        border_radius=0,
        ink=True,
        on_click=cerrar_sesion,
    )

    sidebar_content = ft.Column(
        [
            logo_container,
            ft.Divider(height=20, color="white10"),
            create_menu_item(ft.icons.DASHBOARD_ROUNDED, "Dashboard", "dashboard", "#3ecf8e"),
            create_menu_item(ft.icons.PERSON_SEARCH_ROUNDED, "Pacientes", "pacientes", "#4a90e2"),
            create_menu_item(ft.icons.MEDICAL_INFORMATION, "Evaluación Clínica", "evaluacion", "#a38cf4"),
            create_menu_item(ft.icons.MONITOR_HEART, "Monitoreo", "monitoreo", "#f1c40f"),
            create_menu_item(ft.icons.NOTIFICATIONS_ACTIVE_OUTLINED, "Alertas", "riesgo", "#f44336"),
            create_menu_item(ft.icons.INSERT_CHART_OUTLINED, "Reportes MINSA", "reportes", "#00bcd4"),
            ft.Divider(height=20, color="white10"),
            ft.Container(
                content=user_text,
                padding=ft.padding.symmetric(horizontal=23, vertical=4),
            ),
            logout_button,
        ],
        spacing=5,
    )

    sidebar = ft.Container(
        content=sidebar_content,
        width=70,
        bgcolor="#0f172a",
        animate=ft.Animation(300, "decelerate"),
        clip_behavior=ft.ClipBehavior.HARD_EDGE,
    )

    # --- EFECTO EXPANSIÓN FLUIDA Y ANIMACIÓN DE TEXTOS ---
    def sidebar_hover(e):
        es_expandido = e.data == "true"
        nuevo_ancho = 240 if es_expandido else 70
        sidebar.width = nuevo_ancho
        logo_container.width = nuevo_ancho
        logo_text.opacity = 1 if es_expandido else 0
        user_text.opacity = 1 if es_expandido else 0
        logout_text.opacity = 1 if es_expandido else 0

        for item in menu_items:
            texto_menu = item.content.controls[1]
            texto_menu.opacity = 1 if es_expandido else 0
            texto_menu.update()

        sidebar.update()
        logo_container.update()
        logo_text.update()
        user_text.update()
        logout_text.update()

    sidebar.on_hover = sidebar_hover

    page.add(
        ft.Row(
            [
                sidebar,
                content_area,
            ],
            expand=True,
            spacing=0,
        )
    )

    cambiar_vista("dashboard")
    page.update()


def _redirigir_por_rol(page: ft.Page, user: dict, rol: int):
    page.session.set("usuario", user)
    page.session.set("rol_resuelto", rol)
    page.session.set("id_sede", _obtener_sede_usuario(user))

    if rol == 0:
        page.controls.clear()
        page.bgcolor = "#f4f6f9"
        page.padding = 0
        page.spacing = 0
        try:
            from admin_dios import crear_vista_admin_dios
            page.add(crear_vista_admin_dios(page, supabase))
        except ImportError:
            from admin_dios import main as admin_dios_main
            admin_dios_main(page)
        page.update()
    else:
        construir_portal(page, user)


def main(page: ft.Page):
    usuario = page.session.get("usuario")
    if not usuario:
        page.controls.clear()
        page.theme_mode = ft.ThemeMode.DARK
        page.bgcolor = "#0b0e14"
        page.padding = 0
        page.spacing = 0

        from login import crear_vista_login, _resolver_rol

        def al_iniciar_sesion(user, rol=None):
            rol_resuelto = rol if rol is not None else _resolver_rol(user)
            _redirigir_por_rol(page, user, rol_resuelto)

        page.add(crear_vista_login(page, supabase, on_login_success=al_iniciar_sesion))
        page.update()
        return

    rol = page.session.get("rol_resuelto")
    if rol is None:
        from login import _resolver_rol
        rol = _resolver_rol(usuario)
    _redirigir_por_rol(page, usuario, rol)


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8550"))
    is_cloud = os.getenv("RENDER") is not None or os.getenv("RAILWAY_ENVIRONMENT") is not None
    ft.app(
        target=main,
        host="0.0.0.0",
        port=port,
        view=None if is_cloud else ft.AppView.WEB_BROWSER,
        assets_dir="assets",
    )