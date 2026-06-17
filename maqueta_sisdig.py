import flet as ft

def main(page: ft.Page):
    page.title = "SISDIG-DM2 | Dashboard Clínico Moderno"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#0b0e14" # El fondo más profundo (Capa Z=0)
    page.padding = 0 
    page.window_width = 1350
    page.window_height = 800

    # =========================================================================
    # EL MOTOR 3D: SOMBRAS Y RELIEVES
    # =========================================================================
    sombra_flotante = ft.BoxShadow(
        spread_radius=1,
        blur_radius=20,
        color=ft.colors.with_opacity(0.2, "black"),
        offset=ft.Offset(0, 10),
    )

    # =========================================================================
    # 1. BARRA LATERAL IZQUIERDA (Sidebar)
    # =========================================================================
    sidebar = ft.Container(
        width=70,
        bgcolor="#11151d",
        padding=ft.padding.symmetric(vertical=20),
        content=ft.Column([
            ft.Icon(ft.icons.SHIELD_MOON, color="#9b59b6", size=35), # Logo
            ft.Divider(height=30, color="transparent"),
            ft.IconButton(ft.icons.SPACE_DASHBOARD, icon_color="#4a90e2", icon_size=22),
            ft.IconButton(ft.icons.PERSON_ADD_ALT_1, icon_color="white54", icon_size=22),
            ft.IconButton(ft.icons.NOTIFICATIONS_ACTIVE, icon_color="#e74c3c", icon_size=22),
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER)
    )

    # =========================================================================
    # 2. PANEL CENTRAL FLOTANTE (Dashboard General)
    # =========================================================================
    tabla_pacientes = ft.DataTable(
        heading_text_style=ft.TextStyle(color="#4a90e2", weight="bold", size=12),
        columns=[
            ft.DataColumn(ft.Text("DNI")),
            ft.DataColumn(ft.Text("Nombres")),
            ft.DataColumn(ft.Text("Teléfono")),
            ft.DataColumn(ft.Text("Email")),
            ft.DataColumn(ft.Text("Estado")),
            ft.DataColumn(ft.Text("Acc.")),
        ],
        rows=[
            ft.DataRow(cells=[
                ft.DataCell(ft.Text("505050", size=12)),
                ft.DataCell(ft.Text("Luis Perez de Perez", size=12)),
                ft.DataCell(ft.Text("9778865444", size=12)),
                ft.DataCell(ft.Text("luis@perez.com", size=12)),
                ft.DataCell(ft.Text("Activo", color="#2ecc71", size=12)),
                ft.DataCell(ft.Row([ft.Icon(ft.icons.EDIT, size=16, color="white70"), ft.Icon(ft.icons.DELETE, size=16, color="#e74c3c")])),
            ]),
            ft.DataRow(cells=[
                ft.DataCell(ft.Text("101010", size=12)),
                ft.DataCell(ft.Text("Maria Concha", size=12)),
                ft.DataCell(ft.Text("-", size=12)),
                ft.DataCell(ft.Text("-", size=12)),
                ft.DataCell(ft.Text("Inactivo", color="#e74c3c", size=12)),
                ft.DataCell(ft.Row([ft.Icon(ft.icons.EDIT, size=16, color="white70"), ft.Icon(ft.icons.DELETE, size=16, color="#e74c3c")])),
            ]),
            ft.DataRow(cells=[
                ft.DataCell(ft.Text("10101010", size=12)),
                ft.DataCell(ft.Text("Erika Davila Sotomayor", size=12)),
                ft.DataCell(ft.Text("-", size=12)),
                ft.DataCell(ft.Text("-", size=12)),
                ft.DataCell(ft.Text("Activo", color="#2ecc71", size=12)),
                ft.DataCell(ft.Row([ft.Icon(ft.icons.EDIT, size=16, color="white70"), ft.Icon(ft.icons.DELETE, size=16, color="#e74c3c")])),
            ])
        ]
    )

    panel_central = ft.Container(
        expand=True,
        bgcolor="#11151d",
        border_radius=15,
        margin=ft.margin.all(20),
        padding=30,
        shadow=sombra_flotante, 
        content=ft.Column([
            ft.Row([
                ft.Container(content=ft.Icon(ft.icons.BAR_CHART, color="#2ecc71", size=20), bgcolor=ft.colors.with_opacity(0.1, "#2ecc71"), padding=8, border_radius=8),
                ft.Text("Dashboard General", size=24, weight="bold")
            ]),
            ft.Divider(height=30, color="white10"),
            tabla_pacientes
        ])
    )

    # =========================================================================
    # 3. PANEL LATERAL DERECHO (Ficha Desplegable de Registro)
    # =========================================================================
    estilo_txt = {"height": 45, "text_size": 13, "content_padding": 10, "border_color": "white24", "cursor_color": "#2ecc71"}
    
    panel_derecho = ft.Container(
        width=350,
        bgcolor="#11151d",
        border_radius=ft.border_radius.only(top_left=20, bottom_left=20),
        margin=ft.margin.only(top=20, bottom=20),
        padding=25,
        shadow=sombra_flotante,
        content=ft.Column([
            ft.Row([
                ft.Text("Ficha Paciente", color="#2ecc71", weight="bold", size=16),
                ft.IconButton(ft.icons.CLOSE, icon_size=18, icon_color="white54")
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Divider(height=20, color="transparent"),
            
            ft.TextField(label="DNI", **estilo_txt),
            ft.TextField(label="Nombres Completos", **estilo_txt),
            ft.Row([
                ft.TextField(label="Correo Electrónico", expand=True, **estilo_txt),
                ft.TextField(label="Teléfono", expand=True, **estilo_txt),
            ]),
            ft.Row([
                ft.TextField(label="Edad", expand=1, **estilo_txt),
                ft.Dropdown(label="Sexo", expand=1, height=45, text_size=13, content_padding=10, border_color="white24"),
                ft.TextField(label="P. Abd.", expand=1, **estilo_txt),
            ]),
            ft.TextField(label="Diagnóstico", multiline=True, min_lines=3, border_color="white24", text_size=13),
            ft.Divider(height=10, color="transparent"),
            ft.Switch(label="Paciente Activo", value=True, active_color="#2ecc71"),
            
            ft.Container(expand=True), 
            
            # --- BOTÓN CORREGIDO ---
            ft.ElevatedButton(
                content=ft.Text("Guardar Registro", weight=ft.FontWeight.BOLD, color="#0b0e14", size=15),
                bgcolor="#2ecc71", 
                width=float('inf'), 
                height=50,
                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8))
            )
        ])
    )

    # =========================================================================
    # ENSAMBLAJE FINAL DE LOS PANELES
    # =========================================================================
    layout_principal = ft.Row([
        sidebar,
        panel_central,
        panel_derecho
    ], expand=True, spacing=0) 

    page.add(layout_principal)

ft.app(target=main)