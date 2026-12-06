from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import joblib
import pandas as pd
import os

# Título institucional
app = FastAPI(title="Auditor Inteligente de Eficiencia Energética")

# Configurar la carpeta de plantillas HTML
from pathlib import Path
BASE_DIR = Path(_file_).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

# Cargar el modelo de IA
modelo_ia = None
if os.path.exists('modelo_consumo_francia.pkl'):
    modelo_ia = joblib.load('modelo_consumo_francia.pkl')

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    # Se pasa la variable request DENTRO del diccionario de contexto
    return templates.TemplateResponse(request=request, name="index.html", context={"resultados": None})

@app.post("/calcular", response_class=HTMLResponse)
async def calcular(
    request: Request,
    nombre: str = Form(...),
    consumo: float = Form(...),
    pago: float = Form(...),
    refris: int = Form(...),
    focos: int = Form(...)
):
    # Lógica de la IA Real
    if modelo_ia:
        potencia_promedio_kw = consumo / (30 * 24)
        intensidad_promedio = (potencia_promedio_kw * 1000) / 235 
        
        datos_entrada = pd.DataFrame([[potencia_promedio_kw, 235.0, intensidad_promedio]], 
                                     columns=['Global_active_power', 'Voltage', 'Global_intensity'])
        
        prediccion_ia_kw = modelo_ia.predict(datos_entrada)[0]
        consumo_predicho = max(prediccion_ia_kw * 24 * 30, consumo * 0.4)
    else:
        consumo_predicho = consumo * 0.85

    # Cálculos financieros
    costo_optimizado = consumo_predicho * 2.50
    ahorro = max(pago - costo_optimizado, 0)
    emisiones = consumo * 0.417
    
    # Lógica del Semáforo
    if consumo >= 700:
        estado = "ROJO"
        color = "#FF4B4B"
        clase_css = "rojo"
        recomendacion = f"Consumo crítico. Cambia focos a LED y revisa tus {refris} refrigeradores."
    elif consumo >= 500:
        estado = "AMARILLO"
        color = "#FFD700"
        clase_css = "amarillo"
        recomendacion = "Apaga equipos en horas no laborales y considera cambiar la iluminación."
    else:
        estado = "VERDE"
        color = "#00FFAA"
        clase_css = "verde"
        recomendacion = "Tu consumo es casi óptimo. ¡Sigue así!"

    resultados = {
        "nombre": nombre,
        "consumo": consumo,
        "prediccion": round(consumo_predicho, 2),
        "ahorro": round(ahorro, 2),
        "emisiones": round(emisiones, 2),
        "estado": estado,
        "color": color,
        "clase_css": clase_css,
        "recomendacion": recomendacion
    }

    return templates.TemplateResponse(request=request, name="index.html", context={"resultados": resultados})

if __name__ == "_main_":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
