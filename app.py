import streamlit as st
from streamlit_option_menu import option_menu

# 1. Configuración de la página
st.set_page_config(page_title="DIABETIX-SIS", page_icon="🩺", layout="wide")

# 2. CSS "Ninja" para el Sidebar oficial
# Este código detecta si el sidebar está colapsado y oculta el texto
st.markdown("""
    <style>
    /* Estilo general del Sidebar */
    [data-testid="stSidebar"] {
        background-color: #171717 !important;
    }

    /* OCULTAR TEXTO CUANDO EL SIDEBAR SE CIERRA */
    /* Cuando el ancho es pequeño (colapsado), forzamos opacidad 0 al texto */
    [data-testid="stSidebar"][aria-expanded="false"] .nav-link-text {
        display: none !important;
    }

    /* Ajuste de los iconos para que no se muevan */
    .nav-link {
        display: flex !important;
        align-items: center !important;
        justify-content: flex-start !important;
        padding: 10px 15px !important;
    }

    /* Color de selección estilo Supabase */
    .nav-link-selected {
        background-color: #2e2e2e !important;
        color: #3ecf8e !important;
        border-left: 4px solid #3ecf8e !important;
    }
    
    /* Quitar el borde blanco nativo de Streamlit */
    [data-testid="stSidebarNav"] { display: none; }
    </style>
""", unsafe_allow_html=True)

# 3. Menú Lateral usando el componente oficial dentro del Sidebar
with st.sidebar:
    # Logo o Rayo
    st.markdown("<h1 style='text-align: center; color: #3ecf8e;'>⚡</h1>", unsafe_allow_html=True)
    st.write("---")
    
    # Este componente es el más estable para lo que buscas
    selected = option_menu(
        menu_title=None, 
        options=["Dashboard", "Pacientes", "Alertas", "Ajustes"], 
        icons=["grid-fill", "people-fill", "bell-fill", "gear-fill"], 
        menu_icon="cast", 
        default_index=0,
        styles={
            "container": {"padding": "0!important", "background-color": "transparent"},
            "icon": {"color": "#8b8b8b", "font-size": "20px"}, 
            "nav-link": {
                "font-size": "16px", 
                "text-align": "left", 
                "margin": "10px", 
                "color": "#8b8b8b",
                "--hover-color": "#2e2e2e"
            },
            "nav-link-selected": {"background-color": "#2e2e2e"},
        }
    )

# 4. Lógica de Contenido
if selected == "Dashboard":
    st.title("📊 Dashboard General")
    st.write(f"Bienvenido de nuevo, Tom.") #
    
    # Tabla de ejemplo con tus datos
    data = {
        "id": ["9311e575...", "c4d354e7..."],
        "nombres": ["Hilda Ponce Villarán", "Prueba, Prueba Prueba"],
        "dni": ["09876543", "10508227"]
    }
    st.table(data)

elif selected == "Pacientes":
    st.title("👥 Gestión de Pacientes")
    st.info("Formulario para nuevos registros")
    with st.form("registro"):
        st.text_input("Nombre Completo")
        st.form_submit_button("Guardar")