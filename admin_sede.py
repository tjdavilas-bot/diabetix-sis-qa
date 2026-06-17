import flet as ft
from supabase import create_client, Client

# --- CONEXIÓN ---
URL_PROYECTO = "https://qajfypxdmvustacbrdah.supabase.co"
API_KEY = "sb_publishable_5njcla3jqcoGD82V_6cjMw_YO1SHzRr"
supabase: Client = create_client(URL_PROYECTO, API_KEY)

# --- CONFIGURACIÓN DE LA SEDE ---
# Asegúrate de que este ID coincida con una sede real en tu Supabase
ID_SEDE_ACTUAL = "2461c1fa-0c03-43ce-8da8-b1040c5453f8" 
NOMBRE_SEDE = "Posta 1 Tingo Maria"

def main(page: ft.Page):
    page.title = f"Gestión de Personal | {NOMBRE_SEDE}"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#0b0e14"
    page.padding = 30
    
    limite_plan = 4 

    # --- ELEMENTOS DE UI ---
    txt_nombre = ft.TextField(label="Nombre Completo", border_color="#4a90e2", expand=True)
    txt_email = ft.TextField(label="Correo/Usuario", border_color="#4a90e2", expand=True)
    txt_pass = ft.TextField(label="Contraseña", password=True, can_reveal_password=True, border_color="#4a90e2", expand=True)
    
    lbl_contador = ft.Text("Usuarios: 0 / 4", size=20, weight="bold", color="#4a90e2")
    pb_progreso = ft.ProgressBar(width=400, color="#4a90e2", bgcolor="#1e232d", value=0)

    # --- LA GRILLA (DataTable) ---
    tabla_personal = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Nombre")),
            ft.DataColumn(ft.Text("Usuario")),
            ft.DataColumn(ft.Text("Estado")),
            ft.DataColumn(ft.Text("Acciones")),
        ],
        rows=[]
    )

    def cargar_personal():
        try:
            # 1. Obtener límite
            sede_info = supabase.table("establecimientos").select("limite_usuarios").eq("id", ID_SEDE_ACTUAL).execute()
            l_plan = sede_info.data[0]['limite_usuarios'] if sede_info.data else 4
            
            # 2. Consultar usuarios de ESTA sede (Rol 2 = Médico/Enfermera)
            res = supabase.table("usuarios").select("*").eq("id_establecimiento", ID_SEDE_ACTUAL).eq("rol_global", 2).execute()
            
            total_actual = len(res.data)
            lbl_contador.value = f"Usuarios: {total_actual} / {l_plan}"
            pb_progreso.value = total_actual / l_plan
            
            # Bloqueo de seguridad
            btn_crear.disabled = True if total_actual >= l_plan else False
            btn_crear.text = "LÍMITE ALCANZADO" if btn_crear.disabled else "REGISTRAR MÉDICO"

            # 3. Llenar la grilla
            tabla_personal.rows.clear()
            for user in res.data:
                tabla_personal.rows.append(ft.DataRow(cells=[
                    ft.DataCell(ft.Text(user.get("nombre_completo", ""))),
                    ft.DataCell(ft.Text(user.get("username", ""))),
                    ft.DataCell(ft.Icon(ft.icons.CHECK_CIRCLE, color="green" if user.get("estado") == "Activo" else "white60")),
                    ft.DataCell(ft.IconButton(ft.icons.DELETE_OUTLINE, icon_color="red700", on_click=lambda e, id=user['id']: eliminar_usuario(id)))
                ]))
            page.update()
        except Exception as ex: print(f"Error carga: {ex}")

    def crear_usuario(e):
        if not txt_nombre.value or not txt_email.value: return
        try:
            supabase.table("usuarios").insert({
                "nombre_completo": txt_nombre.value,
                "username": txt_email.value,
                "password": txt_pass.value,
                "rol_global": 2,
                "id_establecimiento": ID_SEDE_ACTUAL,
                "estado": "Activo"
            }).execute()
            
            txt_nombre.value = ""; txt_email.value = ""; txt_pass.value = ""
            cargar_personal()
            page.snack_bar = ft.SnackBar(ft.Text("Personal registrado"), bgcolor="#4a90e2")
            page.snack_bar.open = True
            page.update()
        except Exception as ex: print(f"Error: {ex}")

    def eliminar_usuario(id_user):
        try:
            supabase.table("usuarios").delete().eq("id", id_user).execute()
            cargar_personal()
        except: pass

    btn_crear = ft.ElevatedButton("REGISTRAR MÉDICO", bgcolor="#4a90e2", color="white", on_click=crear_usuario)

    # --- COMPOSICIÓN ---
    page.add(
        ft.Row([
            ft.Icon(ft.icons.LOCAL_HOSPITAL_ROUNDED, color="#4a90e2", size=40),
            ft.Column([
                ft.Text(NOMBRE_SEDE, size=24, weight="bold"),
                ft.Text("Gestión de Personal Autorizado", color="white60"),
            ], spacing=0)
        ]),
        ft.Container(
            content=ft.Column([lbl_contador, pb_progreso]),
            padding=20, bgcolor="#11151d", border_radius=15
        ),
        ft.Divider(height=40, color="transparent"),
        ft.Text("Nuevo Registro", size=18, weight="bold", color="#4a90e2"),
        ft.Row([txt_nombre, txt_email, txt_pass]),
        btn_crear,
        ft.Divider(height=40),
        ft.Text("Personal Registrado", size=18, weight="bold"),
        ft.Container(
            content=ft.Column([tabla_personal], scroll=ft.ScrollMode.ALWAYS),
            bgcolor="#11151d", border_radius=10, padding=10, expand=True
        )
    )

    cargar_personal()

ft.app(target=main, view=ft.AppView.WEB_BROWSER, port=8895)