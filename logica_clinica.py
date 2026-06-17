# logica_clinica.py

def obtener_clasificacion_riesgo(glicemia=0, hba1c=0, inasistencias=0, tiene_pie_diabetico=False, dias_sin_datos=0):
    """
    Evalúa el estado del paciente basado en los protocolos del Módulo 5 y 6 
    del SISDIG-DM2[cite: 59, 70].
    """
    # CRITERIOS DE ALARMA (ROJO - ALTO RIESGO) [cite: 62, 63, 64, 65, 66, 67]
    if (glicemia > 250) or (hba1c > 9) or (inasistencias >= 2) or (tiene_pie_diabetico) or (dias_sin_datos > 30):
        return "Alarma"
    
    # CRITERIOS DE RIESGO MODERADO (AMARILLO) [cite: 33, 51]
    elif (131 <= glicemia <= 180) or (7 <= hba1c <= 9):
        return "Riesgo"
    
    # CRITERIOS DE CONTROLADO (VERDE) [cite: 50, 72]
    else:
        return "Controlado"