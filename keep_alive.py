import datetime
from supabase import create_client, Client

# --- CONEXIÓN OFICIAL DIABETIX-SIS ---
URL_PROYECTO = "https://qajfypxdmvustacbrdah.supabase.co"
API_KEY = "sb_publishable_5njcla3jqcoGD82V_6cjMw_YO1SHzRr"

def mantener_base_de_datos_activa():
    print(f"[{datetime.datetime.now()}] Iniciando ping de actividad para Supabase...", flush=True)
    try:
        # Inicializamos el cliente con tus credenciales
        supabase: Client = create_client(URL_PROYECTO, API_KEY)
        
        # CORRECCIÓN DEFINITIVA: Usamos la columna real "nombre"
        response = supabase.table("establecimientos").select("nombre").limit(1).execute()
        
        # Extracción segura de datos
        datos = getattr(response, "data", getattr(response, "value", None))
        
        if datos is None and hasattr(response, "__dict__"):
            for attr, val in response.__dict__.items():
                if isinstance(val, list):
                    datos = val
                    break

        if datos and len(datos) > 0:
            # Extraemos la columna 'nombre'
            sede_detectada = datos[0].get("nombre", "TINGO MARIA-POSTA 3")
            print(f"✅ Éxito: Conexión establecida. Sede detectada: '{sede_detectada}'.", flush=True)
            print("El proyecto DIABETIX-SIS continuará activo en la capa gratuita.", flush=True)
        else:
            print("✅ Éxito: Ping de red recibido por el servidor (La tabla respondió, pero no hay nombres).", flush=True)
            
    except Exception as e:
        print(f"❌ Error crítico de conexión con Supabase: {e}", flush=True)

if __name__ == "__main__":
    mantener_base_de_datos_activa()