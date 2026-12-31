import flet as ft
from supabase import Client
from database import supabase as db_supabase, ID_SEDE_ACTUAL


def _resolver_rol(user: dict) -> int:
    """Prioriza 'rol' (0=DIOS, 1=Establecimiento) y usa 'rol_global' como respaldo."""
    raw_rol = user.get("rol")
    if raw_rol is None or str(raw_rol).strip() == "":
        raw_rol = user.get("rol_global")

    if raw_rol is None:
        return -1

    try:
        return int(str(raw_rol).strip())
    except (TypeError, ValueError):
        return -1


def construir_login_controls(
    page: ft.Page,
    client: Client = db_supabase,
    on_login_success=None,
):
    page.title = "DIABETIX-SIS | Login"
    page.theme_mode = ft.ThemeMode.DARK
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.bgcolor = "#0b0e14"

    txt_user = ft.TextField(
        label="Email / Usuario",
        border_color="#3ecf8e",
        width=300,
    )
    txt_pass = ft.TextField(
        label="Contraseña",
        password=True,
        can_reveal_password=True,
        border_color="#3ecf8e",
        width=300,
    )

    def mostrar_snack(texto, color="#3ecf8e"):
        page.snack_bar = ft.SnackBar(ft.Text(texto), bgcolor=color)
        page.snack_bar.open = True
        page.update()

    def acceder(e):
        email = (txt_user.value or "").strip()
        pwd = txt_pass.value or ""

        if not email or not pwd:
            mostrar_snack("Completa los datos")
            return

        try:
            res = (
                client.table("usuarios")
                .select("*")
                .eq("username", email)
                .eq("password", pwd)
                .execute()
            )

            if res.data:
                user = res.data[0]
                estado = str(user.get("estado") or "").strip().lower()
                if estado == "inactivo":
                    mostrar_snack("Usuario inactivo. Contacta al administrador.", "red700")
                    return

                rol = _resolver_rol(user)
                nombre = user.get("nombre_completo") or email
                sede_id = (
                    user.get("id_establecimiento")
                    or user.get("id_sede")
                    or ID_SEDE_ACTUAL
                )

                page.session.set("usuario", user)
                page.session.set("rol_resuelto", rol)
                page.session.set("id_sede", sede_id)
                page.session.set("active_view", "dashboard")

                mostrar_snack(f"Bienvenido {nombre}", "#3ecf8e")

                if callable(on_login_success):
                    on_login_success(user, rol)
                elif rol == 0:
                    mostrar_snack("Cargando Panel DIOS...")
                    page.controls.clear()
                    page.theme_mode = ft.ThemeMode.LIGHT
                    page.bgcolor = "#f4f6f9"
                    page.padding = 0
                    page.spacing = 0
                    try:
                        from admin_dios import crear_vista_admin_dios
                        page.add(crear_vista_admin_dios(page, client))
                    except ImportError:
                        from admin_dios import main as admin_dios_main
                        admin_dios_main(page)
                    page.update()
                elif rol == 1:
                    mostrar_snack("Cargando Panel Establecimiento...")
                    from main import construir_portal
                    construir_portal(page, user)
                else:
                    mostrar_snack(
                        f"Rol de usuario no reconocido (rol={user.get('rol')}, rol_global={user.get('rol_global')})",
                        "red700",
                    )
            else:
                mostrar_snack("Usuario o clave incorrectos", "red700")
        except Exception as ex:
            mostrar_snack(f"Error: {ex}", "red700")

    return [
        ft.Icon(ft.icons.SHIELD_MOON_ROUNDED, size=80, color="#3ecf8e"),
        ft.Text("DIABETIX-SIS", size=28, weight="bold", color="white"),
        ft.Text("Ingreso al Sistema de Monitoreo", color="white60"),
        ft.Container(height=20),
        txt_user,
        txt_pass,
        ft.Container(height=10),
        ft.ElevatedButton(
            "ENTRAR AL SISTEMA",
            bgcolor="#3ecf8e",
            color="black",
            width=300,
            height=45,
            on_click=acceder,
        ),
    ]


def crear_vista_login(
    page: ft.Page,
    client: Client = db_supabase,
    on_login_success=None,
) -> ft.Container:
    return ft.Container(
        content=ft.Column(
            controls=construir_login_controls(
                page=page,
                client=client,
                on_login_success=on_login_success,
            ),
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=10,
        ),
        expand=True,
        bgcolor="#0b0e14",
        alignment=ft.alignment.center,
    )


def main(page: ft.Page):
    page.window_width = 400
    page.window_height = 550
    page.add(*construir_login_controls(page, db_supabase))


if __name__ == "__main__":
    ft.app(target=main, view=ft.AppView.WEB_BROWSER, port=8889)