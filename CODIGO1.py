# Instalar librerías necesarias (en Colab ya vienen la mayoría)
!pip install openpyxl

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from google.colab import files
import io

# Función para cargar el archivo
def cargar_archivo():
    print("Por favor, selecciona el archivo Excel:")
    uploaded = files.upload()
    
    for filename in uploaded.keys():
        print(f"Archivo cargado: {filename}")
        return filename
    
    return None

# Función para calcular el centro de gravedad
def calcular_centro_gravedad(df):
    """
    Calcula el centro de gravedad ponderado por la demanda
    Fórmula: 
    X_cdg = Σ(Di * Xi) / Σ(Di)
    Y_cdg = Σ(Di * Yi) / Σ(Di)
    """
    demanda_total = df['Demanda (Di)\ncajas/mes'].sum()
    
    x_cdg = np.sum(df['Demanda (Di)\ncajas/mes'] * df['Coordenada X']) / demanda_total
    y_cdg = np.sum(df['Demanda (Di)\ncajas/mes'] * df['Coordenada Y']) / demanda_total
    
    return x_cdg, y_cdg, demanda_total

# Función para crear la gráfica
def graficar_puntos_y_centro(df, centro_x, centro_y):
    """
    Grafica los puntos de venta y el centro de gravedad
    """
    plt.figure(figsize=(12, 8))
    
    # Crear scatter plot para los puntos de venta
    # El tamaño del punto es proporcional a la demanda
    sizes = df['Demanda (Di)\ncajas/mes'] / 10  # Escalar para mejor visualización
    
    scatter = plt.scatter(df['Coordenada X'], 
                         df['Coordenada Y'], 
                         s=sizes, 
                         c='blue', 
                         alpha=0.6,
                         edgecolors='black',
                         linewidth=1)
    
    # Graficar el centro de gravedad
    plt.scatter(centro_x, centro_y, 
               s=200, 
               c='red', 
               marker='*', 
               edgecolors='black',
               linewidth=2,
               label='Centro de Gravedad',
               zorder=5)
    
    # Agregar etiquetas para los puntos de venta
    for idx, row in df.iterrows():
        plt.annotate(row['Punto de Venta'], 
                    (row['Coordenada X'], row['Coordenada Y']),
                    xytext=(5, 5), 
                    textcoords='offset points',
                    fontsize=8,
                    alpha=0.7)
    
    # Agregar anotación del centro de gravedad
    plt.annotate(f'Centro\n({centro_x:.1f}, {centro_y:.1f})',
                (centro_x, centro_y),
                xytext=(10, 10),
                textcoords='offset points',
                fontsize=10,
                fontweight='bold',
                color='red',
                bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.7))
    
    # Configurar la gráfica
    plt.xlabel('Coordenada X', fontsize=12)
    plt.ylabel('Coordenada Y', fontsize=12)
    plt.title('Ubicación de Puntos de Venta y Centro de Gravedad\n(Tamaño del punto proporcional a la demanda)', 
              fontsize=14, fontweight='bold')
    plt.grid(True, alpha=0.3)
    plt.legend()
    
    # Agregar una leyenda adicional para los tamaños
    plt.text(0.02, 0.98, 
             '● Tamaño del punto = Demanda\n★ Centro de Gravedad', 
             transform=plt.gca().transAxes,
             fontsize=10,
             verticalalignment='top',
             bbox=dict(boxstyle='round,pad=0.5', facecolor='white', alpha=0.8))
    
    plt.tight_layout()
    plt.show()

# Función para mostrar resultados detallados
def mostrar_resultados(df, centro_x, centro_y, demanda_total):
    """
    Muestra los resultados del cálculo en formato tabla
    """
    print("\n" + "="*60)
    print("RESULTADOS DEL CÁLCULO DEL CENTRO DE GRAVEDAD")
    print("="*60)
    
    print(f"\n📊 Resumen de datos:")
    print(f"   Total de puntos de venta: {len(df)}")
    print(f"   Demanda total: {demanda_total:,.0f} cajas/mes")
    
    print(f"\n📍 Coordenadas del Centro de Gravedad:")
    print(f"   X = {centro_x:.2f}")
    print(f"   Y = {centro_y:.2f}")
    
    print("\n📈 Detalles por punto de venta:")
    print("-"*60)
    print(f"{'Punto':<8} {'Demanda':<12} {'X':<8} {'Y':<8} {'Distancia al centro':<20}")
    print("-"*60)
    
    for idx, row in df.iterrows():
        distancia = np.sqrt((row['Coordenada X'] - centro_x)**2 + 
                          (row['Coordenada Y'] - centro_y)**2)
        print(f"{row['Punto de Venta']:<8} {row['Demanda (Di)\ncajas/mes']:<12,.0f} "
              f"{row['Coordenada X']:<8.0f} {row['Coordenada Y']:<8.0f} "
              f"{distancia:<20.2f}")
    
    print("-"*60)
    print(f"\n💡 Interpretación:")
    print(f"   El centro de gravedad se encuentra en ({centro_x:.1f}, {centro_y:.1f})")
    print(f"   Este punto minimiza la distancia ponderada por la demanda")
    print(f"   Es la ubicación óptima para el centro de distribución considerando la demanda")

# Programa principal
def main():
    print("🚀 Iniciando cálculo del Centro de Gravedad")
    print("-"*50)
    
    # Cargar el archivo
    filename = cargar_archivo()
    
    if filename is None:
        print("❌ No se cargó ningún archivo")
        return
    
    try:
        # Leer el archivo Excel
        df = pd.read_excel(filename, engine='openpyxl')
        
        # Mostrar las primeras filas para verificar
        print("\n✅ Archivo cargado correctamente. Primeras filas:")
        print(df.head())
        
        # Verificar que las columnas necesarias existen
        columnas_requeridas = ['Punto de Venta', 'Demanda (Di)\ncajas/mes', 'Coordenada X', 'Coordenada Y']
        if not all(col in df.columns for col in columnas_requeridas):
            print("❌ El archivo no tiene las columnas requeridas")
            print(f"Columnas encontradas: {list(df.columns)}")
            return
        
        # Calcular centro de gravedad
        centro_x, centro_y, demanda_total = calcular_centro_gravedad(df)
        
        # Mostrar resultados
        mostrar_resultados(df, centro_x, centro_y, demanda_total)
        
        # Graficar
        print("\n📊 Generando gráfica...")
        graficar_puntos_y_centro(df, centro_x, centro_y)
        
        print("\n✅ Proceso completado exitosamente!")
        
    except Exception as e:
        print(f"❌ Error al procesar el archivo: {e}")

# Ejecutar el programa
if __name__ == "__main__":
    main()