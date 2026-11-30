import numpy as np
import matplotlib.pyplot as plt
from pydantic import BaseModel, Field, ValidationError
from fastapi import FastAPI

# --- 1. MODELOS DE VALIDACIÓN CON PYDANTIC ---

class ElipseModel(BaseModel):
    h: float = Field(..., description="Centro X de la elipse")
    k: float = Field(..., description="Centro Y de la elipse")
    a: float = Field(..., gt=0, description="Semieje horizontal (debe ser > 0)")
    b: float = Field(..., gt=0, description="Semieje vertical (debe ser > 0)")

class LineaModel(BaseModel):
    m: float = Field(..., description="Pendiente de la recta")
    b: float = Field(..., description="Intersección con el eje Y")
    x_min: float = Field(..., description="Inicio del rango X")
    x_max: float = Field(..., description="Fin del rango X")

class ParabolaModel(BaseModel):
    h: float = Field(..., description="Vértice X de la parábola")
    k: float = Field(..., description="Vértice Y de la parábola")
    p: float = Field(..., ne=0, description="Distancia al foco (no puede ser 0)")
    x_min: float = Field(..., description="Inicio del rango X")
    x_max: float = Field(..., description="Fin del rango X")


# --- 2. FUNCIONES DE GRAFICACIÓN CON MATPLOTLIB ---

def graficar_elipse(datos: ElipseModel):
    theta = np.linspace(0, 2 * np.pi, 500)
    x = datos.h + datos.a * np.cos(theta)
    y = datos.k + datos.b * np.sin(theta)

    plt.figure(figsize=(6, 5))
    plt.plot(x, y, label=f"Elipse: ((x-{datos.h})^2)/{datos.a**2} + ((y-{datos.k})^2)/{datos.b**2} = 1", color='blue')
    plt.scatter([datos.h], [datos.k], color='red', zorder=5, label=f"Centro ({datos.h}, {datos.k})")
    
    # Focos
    if datos.a > datos.b:
        c = np.sqrt(datos.a**2 - datos.b**2)
        plt.scatter([datos.h - c, datos.h + c], [datos.k, datos.k], color='purple', zorder=5, label="Focos")
    else:
        c = np.sqrt(datos.b**2 - datos.a**2)
        plt.scatter([datos.h, datos.h], [datos.k - c, datos.k + c], color='purple', zorder=5, label="Focos")

    plt.title("Gráfica de la Elipse")
    plt.xlabel("X")
    plt.ylabel("Y")
    plt.axhline(0, color='black',linewidth=0.5)
    plt.axvline(0, color='black',linewidth=0.5)
    plt.grid(color = 'gray', linestyle = '--', linewidth = 0.5)
    plt.legend()
    plt.axis('equal')
    plt.show()

def graficar_linea(datos: LineaModel):
    x = np.linspace(datos.x_min, datos.x_max, 100)
    y = datos.m * x + datos.b

    plt.figure(figsize=(6, 5))
    plt.plot(x, y, label=f"Línea: y = {datos.m}x + {datos.b}", color='red')
    plt.title("Gráfica de la Línea Recta")
    plt.xlabel("X")
    plt.ylabel("Y")
    plt.axhline(0, color='black',linewidth=0.5)
    plt.axvline(0, color='black',linewidth=0.5)
    plt.grid(color = 'gray', linestyle = '--', linewidth = 0.5)
    plt.legend()
    plt.show()

def graficar_parabola(datos: ParabolaModel):
    # Parábola vertical: (x - h)^2 = 4p(y - k) => y = ((x - h)^2 / 4p) + k
    x = np.linspace(datos.x_min, datos.x_max, 500)
    y = ((x - datos.h)**2 / (4 * datos.p)) + datos.k

    plt.figure(figsize=(6, 5))
    plt.plot(x, y, label=f"Parábola vertical: (x-{datos.h})^2 = 4*{datos.p}*(y-{datos.k})", color='green')
    plt.scatter([datos.h], [datos.k], color='red', zorder=5, label=f"Vértice ({datos.h}, {datos.k})")
    plt.scatter([datos.h], [datos.k + datos.p], color='purple', zorder=5, label=f"Foco ({datos.h}, {datos.k + datos.p})")

    plt.title("Gráfica de la Parábola")
    plt.xlabel("X")
    plt.ylabel("Y")
    plt.axhline(0, color='black',linewidth=0.5)
    plt.axvline(0, color='black',linewidth=0.5)
    plt.grid(color = 'gray', linestyle = '--', linewidth = 0.5)
    plt.legend()
    plt.show()


# --- 3. LECTURA DE ARCHIVO Y EJECUCIÓN ---

def procesar_archivo():
    print("--- LEYENDO Y VALIDANDO DATOS DE datos.txt ---")
    try:
        with open("datos.txt", "r") as f:
            lineas = f.readlines()
        
        for linea in lineas:
            # 1. Limpiar los espacios en blanco de la línea
            linea = linea.strip()
            
            # 2. Ignorar líneas vacías o que empiecen con '#' (comentarios)
            if not linea or linea.startswith("#"):
                continue
                
            partes = [p.strip() for p in linea.split(",") if p.strip()]
            if not partes:
                continue
            
            tipo = partes[0].lower()
            valores = [float(x) for x in partes[1:]]

            if tipo == "elipse":
                datos = ElipseModel(h=valores[0], k=valores[1], a=valores[2], b=valores[3])
                print("✓ Elipse validada con éxito.")
                graficar_elipse(datos)

            elif tipo == "linea":
                datos = LineaModel(m=valores[0], b=valores[1], x_min=valores[2], x_max=valores[3])
                print("✓ Línea validada con éxito.")
                graficar_linea(datos)

            elif tipo == "parabola":
                datos = ParabolaModel(h=valores[0], k=valores[1], p=valores[2], x_min=valores[3], x_max=valores[4])
                print("✓ Parábola validada con éxito.")
                graficar_parabola(datos)
                
            else:
                print(f"⚠️ Tipo de figura no reconocido: {tipo}")

    except FileNotFoundError:
        print("❌ Error: No se encontró el archivo 'datos.txt'. Por favor créalo.")
    except ValidationError as e:
        print(f"❌ Error de validación de datos en Pydantic:\n{e}")
    except Exception as e:
        print(f"❌ Error al procesar el archivo: {e}")


# --- 4. INTEGRACIÓN CON FASTAPI PARA SWAGGER ---

app = FastAPI(title="Experto en Gráficas de Geometría Analítica", version="1.0")

@app.get("/", tags=["Consola"])
def ejecutar_aplicacion():
    """Ejecuta la lectura del archivo txt y muestra las gráficas"""
    procesar_archivo()
    return {"status": "Proceso de lectura de archivo y graficado finalizado"}

@app.post("/graficar/elipse", tags=["Geometría"])
def api_elipse(datos: ElipseModel):
    graficar_elipse(datos)
    return {"message": "Elipse graficada con éxito"}

@app.post("/graficar/linea", tags=["Geometría"])
def api_linea(datos: LineaModel):
    graficar_linea(datos)
    return {"message": "Línea recta graficada con éxito"}

@app.post("/graficar/parabola", tags=["Geometría"])
def api_parabola(datos: ParabolaModel):
    graficar_parabola(datos)
    return {"message": "Parábola graficada con éxito"}


if __name__ == "__main__":
    # Al ejecutar como script de consola tradicional
    procesar_archivo()