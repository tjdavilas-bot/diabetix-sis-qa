import flet as ft
from supabase import create_client, Client

# --- CONEXIÓN ---
URL_PROYECTO = "https://qajfypxdmvustacbrdah.supabase.co"
API_KEY = "sb_publishable_5njcla3jqcoGD82V_6cjMw_YO1SHzRr"
supabase: Client = create_client(URL_PROYECTO, API_KEY)

def main(page: ft.Page):
    page.title = "DIABETIX-SIS | Login"
    page.window_width = 400
    page.window_height = 550
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.bgcolor = "#0b0e14"

    def acceder(e):
        email = txt_user.value
        pwd = txt_pass.value

        if not email or not pwd:
            mostrar_snack("Completa los datos")
            return

        try:
            # Buscamos en tu tabla 'usuarios' de la imagen image_7e94be.png
            res = supabase.table("usuarios").select("*").eq("username", email).eq("password", pwd).execute()

            if res.data:
                user = res.data[0]
                rol = user.get("rol_global") # Ajusta al nombre exacto de tu columna de rol
                nombre = user.get("nombre_completo")
                
                page.snack_bar = ft.SnackBar(ft.Text(f"Bienvenido {nombre}"), bgcolor="#3ecf8e")
                page.snack_bar.open = True
                
                # --- LÓGICA DE REDIRECCIÓN ---
                if rol == 0:
                    mostrar_snack("Cargando Panel DIOS...")
                    # Aquí llamaríamos a admin_dios.py
                elif rol == 1:
                    mostrar_snack("Cargando Panel Establecimiento...")
                    # Aquí llamaríamos al panel del Dr. Pizango
                page.update()
            else:
                mostrar_snack("Usuario o clave incorrectos", "red700")
        except Exception as ex:
            mostrar_snack(f"Error: {ex}", "red700")

    def mostrar_snack(texto, color="#3ecf8e"):
        page.snack_bar = ft.SnackBar(ft.Text(texto), bgcolor=color)
        page.snack_bar.open = True
        page.update()

    # --- DISEÑO ---
    txt_user = ft.TextField(label="Email / Usuario", border_color="#3ecf8e", width=300)
    txt_pass = ft.TextField(label="Contraseña", password=True, can_reveal_password=True, border_color="#3ecf8e", width=300)

    page.add(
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
            on_click=acceder
        )
    )

ft.app(target=main, view=ft.AppView.WEB_BROWSER, port=8889)