import flet as ft
from supabase import Client
from database import supabase as db_supabase

# Estilos Ejecutivos
COLOR_PRIMARY = "#4a90e2"
COLOR_SUCCESS = "#3ecf8e"
COLOR_DANGER = "#ff4d4d"
COLOR_DISABLED = "#555555"


def crear_vista_admin_dios(page: ft.Page, client: Client = db_supabase) -> ft.Container:
    page.title = "DIABETIX GLOBAL | MODO DIOS PRO"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#0b0e14"

    id_sede_editando = ft.Text("")

    def mostrar_mensaje(texto, color=COLOR_SUCCESS):
        page.snack_bar = ft.SnackBar(ft.Text(texto), bgcolor=color)
        page.snack_bar.open = True
        page.update()

    def cerrar_sesion(_=None):
        try:
            client.auth.sign_out()
        except Exception:
            pass

        page.session.clear()
        page.controls.clear()
        page.theme_mode = ft.ThemeMode.LIGHT
        page.padding = 0
        page.spacing = 0

        from login import crear_vista_login, _resolver_rol
        from main import _redirigir_por_rol

        def al_iniciar_sesion(user, rol=None):
            rol_resuelto = rol if rol is not None else _resolver_rol(user)
            _redirigir_por_rol(page, user, rol_resuelto)

        page.add(crear_vista_login(page, client, on_login_success=al_iniciar_sesion))
        page.update()

    # =========================================================
    # LÓGICA DE UBICACIÓN
    # =========================================================
    def cargar_paises():
        try:
            res = client.table("paises").select("*").order("nombre").execute()
            drop_pais.options = [ft.dropdown.Option(key=str(p["id"]), text=p["nombre"]) for p in res.data]
            page.update()
        except Exception as ex:
            print(f"Error cargando países: {ex}")

    def cambio_pais(e):
        if drop_pais.value:
            res = (
                client.table("ciudades")
                .select("*")
                .eq("id_pais", drop_pais.value)
                .order("nombre")
                .execute()
            )
            drop_ciudad.options = [ft.dropdown.Option(key=str(c["id"]), text=c["nombre"]) for c in res.data]
            drop_ciudad.disabled = False
        else:
            drop_ciudad.disabled = True
        drop_ciudad.value = None
        page.update()

    # =========================================================
    # VISTA 1: SEDES (CON PROTECCIÓN DE DATOS)
    # =========================================================
    tabla_sedes = ft.DataTable(
        column_spacing=12,
        divider_thickness=0.5,
        columns=[
            ft.DataColumn(ft.Text("ESTABLECIMIENTO", size=10, weight="bold", color=COLOR_PRIMARY)),
            ft.DataColumn(ft.Text("CIUDAD / PAÍS", size=10, weight="bold", color=COLOR_PRIMARY)),
            ft.DataColumn(ft.Text("PLAN", size=10, weight="bold", color=COLOR_PRIMARY)),
            ft.DataColumn(ft.Text("GESTIÓN", size=10, weight="bold", color=COLOR_PRIMARY)),
            ft.DataColumn(ft.Text("ST", size=10, weight="bold", color=COLOR_PRIMARY)),
        ],
        rows=[],
    )

    def cargar_sedes(e=None):
        try:
            res = (
                client.table("establecimientos")
                .select("*, ciudades(nombre), paises(nombre)")
                .order("nombre")
                .execute()
            )
            tabla_sedes.rows.clear()

            for s in res.data:
                estado_db = s.get("estado_suscripcion", "Desactivado")
                es_activo = estado_db == "Activo"
                color_txt = "white" if es_activo else COLOR_DISABLED

                # Blindaje contra nulos (Evita el KeyError)
                rel_ciudad = s.get("ciudades") if s.get("ciudades") else {}
                rel_pais = s.get("paises") if s.get("paises") else {}

                txt_ciudad = rel_ciudad.get("nombre", "N/A") if isinstance(rel_ciudad, dict) else "N/A"
                txt_pais = rel_pais.get("nombre", "N/A") if isinstance(rel_pais, dict) else "N/A"
                ubicacion_full = f"{txt_ciudad} / {txt_pais}"

                sw = ft.Switch(
                    value=es_activo,
                    active_color=COLOR_SUCCESS,
                    inactive_thumb_color=COLOR_DANGER,
                    scale=0.75,
                    on_change=lambda e, i=s["id"], est=estado_db: toggle_sede_estado(i, est),
                )

                tabla_sedes.rows.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(ft.Text(s["nombre"].upper(), size=11, color=color_txt)),
                            ft.DataCell(ft.Text(ubicacion_full, size=11, color=color_txt)),
                            ft.DataCell(ft.Text(s.get("tipo", "Básico"), size=11, color=color_txt)),
                            ft.DataCell(
                                ft.IconButton(
                                    ft.icons.EDIT_NOTE_ROUNDED,
                                    icon_size=18,
                                    icon_color=COLOR_PRIMARY,
                                    on_click=lambda e, s=s: preparar_edicion(s),
                                )
                            ),
                            ft.DataCell(sw),
                        ]
                    )
                )
            page.update()
        except Exception as ex:
            print(f"Error en tabla: {ex}")

    def toggle_sede_estado(id_sede, estado_actual):
        nuevo_valor = "Desactivado" if estado_actual == "Activo" else "Activo"
        client.table("establecimientos").update({"estado_suscripcion": nuevo_valor}).eq("id", id_sede).execute()
        cargar_sedes()

    def preparar_edicion(s):
        txt_nombre_sede.value = s["nombre"]
        drop_pais.value = str(s.get("id_pais", ""))
        cambio_pais(None)
        drop_ciudad.value = str(s.get("id_ciudad", ""))
        drop_plan.value = s.get("tipo", "Básico")
        id_sede_editando.value = s["id"]
        btn_crear.text = "ACTUALIZAR"
        btn_crear.bgcolor = COLOR_PRIMARY
        page.update()

    # --- CAMPOS COMPACTOS ---
    style_compact = {
        "height": 30,
        "text_size": 11,
        "border_color": "#1e232d",
        "focused_border_color": COLOR_PRIMARY,
        "bgcolor": "#0f1218",
        "content_padding": ft.padding.only(left=8, right=8, bottom=12),
        "label_style": ft.TextStyle(size=10, color="white60"),
    }

    txt_nombre_sede = ft.TextField(label="ESTABLECIMIENTO", expand=3, **style_compact)
    drop_pais = ft.Dropdown(label="PAÍS", expand=1, on_change=cambio_pais, **style_compact)
    drop_ciudad = ft.Dropdown(label="CIUDAD", expand=1, disabled=True, **style_compact)
    drop_plan = ft.Dropdown(
        label="PLAN",
        expand=1,
        options=[ft.dropdown.Option("Básico"), ft.dropdown.Option("Premium")],
        **style_compact,
    )

    def guardar(e):
        if not txt_nombre_sede.value or not drop_ciudad.value:
            mostrar_mensaje("Complete Nombre y Ubicación", COLOR_DANGER)
            return

        datos = {
            "nombre": txt_nombre_sede.value,
            "id_pais": int(drop_pais.value),
            "id_ciudad": int(drop_ciudad.value),
            "tipo": drop_plan.value,
        }

        if id_sede_editando.value:
            client.table("establecimientos").update(datos).eq("id", id_sede_editando.value).execute()
            id_sede_editando.value = ""
            btn_crear.text = "REGISTRAR"
            btn_crear.bgcolor = COLOR_SUCCESS
        else:
            datos["estado_suscripcion"] = "Activo"
            client.table("establecimientos").insert(datos).execute()

        txt_nombre_sede.value = ""
        drop_pais.value = None
        drop_ciudad.value = None
        drop_plan.value = None
        cargar_sedes()

    btn_crear = ft.ElevatedButton("REGISTRAR", bgcolor=COLOR_SUCCESS, color="black", height=30, on_click=guardar)

    cargar_paises()
    cargar_sedes()

    return ft.Container(
        expand=True,
        bgcolor="#0b0e14",
        padding=20,
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Row(
                            [
                                ft.Icon(ft.icons.SECURITY_ROUNDED, color=COLOR_DANGER),
                                ft.Text("DIABETIX | ADMIN PRO", size=18, weight="bold", color="white"),
                            ]
                        ),
                        ft.ElevatedButton(
                            "Cerrar sesión",
                            icon=ft.icons.LOGOUT_ROUNDED,
                            bgcolor="#1e232d",
                            color="#fca5a5",
                            height=32,
                            on_click=cerrar_sesion,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.Row([txt_nombre_sede, drop_pais, drop_ciudad, drop_plan], spacing=8),
                ft.Row([btn_crear], alignment=ft.MainAxisAlignment.START),
                ft.Container(
                    content=ft.Column([tabla_sedes], scroll=ft.ScrollMode.ALWAYS),
                    bgcolor="#11151d",
                    padding=10,
                    expand=True,
                ),
            ],
            expand=True,
            spacing=12,
        ),
    )


def main(page: ft.Page):
    page.padding = 0
    page.spacing = 0
    page.add(crear_vista_admin_dios(page, db_supabase))
    page.update()


if __name__ == "__main__":
    ft.app(target=main, view=ft.AppView.WEB_BROWSER, port=8895)