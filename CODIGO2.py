# Instalar librerías necesarias
!pip install openpyxl seaborn

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from google.colab import files
import io

# Configurar estilo de seaborn para mejor calidad
sns.set_style("whitegrid")
sns.set_context("notebook", font_scale=1.2)
plt.rcParams['figure.dpi'] = 300  # Alta resolución
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['font.size'] = 12
plt.rcParams['axes.labelsize'] = 14
plt.rcParams['axes.titlesize'] = 16
plt.rcParams['legend.fontsize'] = 11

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

# Función para crear la gráfica mejorada con seaborn
def graficar_puntos_y_centro(df, centro_x, centro_y):
    """
    Grafica los puntos de venta y el centro de gravedad usando seaborn
    """
    # Crear figura con tamaño adecuado
    fig, ax = plt.subplots(figsize=(14, 10))
    
    # Crear un mapa de colores basado en la demanda
    demandas = df['Demanda (Di)\ncajas/mes']
    colores = sns.color_palette("viridis", as_cmap=True)
    
    # Crear scatter plot con seaborn
    scatter = sns.scatterplot(
        data=df,
        x='Coordenada X',
        y='Coordenada Y',
        size='Demanda (Di)\ncajas/mes',
        sizes=(100, 800),  # Rango de tamaños
        hue='Demanda (Di)\ncajas/mes',
        palette='viridis',
        alpha=0.7,
        edgecolor='black',
        linewidth=1.5,
        legend='brief',
        ax=ax
    )
    
    # Graficar el centro de gravedad
    ax.scatter(centro_x, centro_y, 
              s=400, 
              c='red', 
              marker='*', 
              edgecolors='darkred',
              linewidth=2,
              label='Centro de Gravedad',
              zorder=10,
              alpha=0.9)
    
    # Agregar etiquetas para los puntos de venta con mejor formato
    for idx, row in df.iterrows():
        # Añadir sombra a las etiquetas para mejor legibilidad
        ax.annotate(row['Punto de Venta'], 
                   (row['Coordenada X'], row['Coordenada Y']),
                   xytext=(8, 8), 
                   textcoords='offset points',
                   fontsize=9,
                   fontweight='bold',
                   bbox=dict(boxstyle='round,pad=0.3', 
                            facecolor='white', 
                            edgecolor='gray',
                            alpha=0.7),
                   alpha=0.8)
    
    # Agregar anotación del centro de gravedad con estilo mejorado
    ax.annotate(f'Centro de Gravedad\n({centro_x:.1f}, {centro_y:.1f})',
               (centro_x, centro_y),
               xytext=(15, 15),
               textcoords='offset points',
               fontsize=11,
               fontweight='bold',
               color='darkred',
               bbox=dict(boxstyle='round,pad=0.5', 
                        facecolor='lightyellow', 
                        edgecolor='red',
                        linewidth=2,
                        alpha=0.9),
               arrowprops=dict(arrowstyle='->',
                             connectionstyle='arc3,rad=0',
                             color='red',
                             linewidth=1.5))
    
    # Configurar el gráfico
    ax.set_xlabel('Coordenada X', fontsize=14, fontweight='bold')
    ax.set_ylabel('Coordenada Y', fontsize=14, fontweight='bold')
    ax.set_title('Análisis de Localización - Centro de Gravedad\n' +
                'Puntos de Venta y Ubicación Óptima del Centro de Distribución', 
                fontsize=16, fontweight='bold', pad=20)
    
    # Ajustar límites con un margen
    x_min, x_max = df['Coordenada X'].min(), df['Coordenada X'].max()
    y_min, y_max = df['Coordenada Y'].min(), df['Coordenada Y'].max()
    x_margin = (x_max - x_min) * 0.1
    y_margin = (y_max - y_min) * 0.1
    ax.set_xlim(x_min - x_margin, x_max + x_margin)
    ax.set_ylim(y_min - y_margin, y_max + y_margin)
    
    # Mejorar la leyenda
    ax.legend(loc='upper left', frameon=True, fancybox=True, shadow=True, fontsize=11)
    
    # Agregar cuadrícula personalizada
    ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)
    
    # Agregar texto con información adicional
    demanda_total = df['Demanda (Di)\ncajas/mes'].sum()
    info_text = f'Demanda Total: {demanda_total:,.0f} cajas/mes\n' + \
                f'Centro: ({centro_x:.1f}, {centro_y:.1f})'
    ax.text(0.02, 0.98, info_text, transform=ax.transAxes, 
            fontsize=10, verticalalignment='top',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='lightblue', alpha=0.8))
    
    plt.tight_layout()
    plt.show()
    
    # Guardar gráfico en alta resolución
    fig.savefig('centro_gravedad_plot.png', dpi=300, bbox_inches='tight', 
                facecolor='white', edgecolor='none')
    print("📸 Gráfico guardado como 'centro_gravedad_plot.png'")

# Función para crear gráfico de mapa de calor de distancias
def graficar_mapa_distancias(df, centro_x, centro_y):
    """
    Crea un mapa de calor mostrando las distancias al centro de gravedad
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    
    # Gráfico 1: Distancias al centro de gravedad
    demandas = df['Demanda (Di)\ncajas/mes']
    distancias = []
    puntos = []
    
    for idx, row in df.iterrows():
        distancia = np.sqrt((row['Coordenada X'] - centro_x)**2 + 
                          (row['Coordenada Y'] - centro_y)**2)
        distancias.append(distancia)
        puntos.append(row['Punto de Venta'])
    
    # Ordenar por distancia
    datos_ordenados = sorted(zip(puntos, distancias, demandas), key=lambda x: x[1])
    puntos_ord, distancias_ord, demandas_ord = zip(*datos_ordenados)
    
    # Gráfico de barras de distancias
    bars = ax1.bar(range(len(puntos_ord)), distancias_ord, 
                   color=sns.color_palette("YlOrRd", len(puntos_ord)))
    ax1.set_xlabel('Punto de Venta', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Distancia al Centro de Gravedad', fontsize=12, fontweight='bold')
    ax1.set_title('Distancias al Centro de Gravedad\n(Ordenadas por proximidad)', 
                  fontsize=14, fontweight='bold')
    ax1.set_xticks(range(len(puntos_ord)))
    ax1.set_xticklabels(puntos_ord, rotation=45, ha='right')
    ax1.grid(True, alpha=0.3, axis='y')
    
    # Añadir valores en las barras
    for i, (bar, dist) in enumerate(zip(bars, distancias_ord)):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                f'{dist:.1f}', ha='center', va='bottom', fontsize=9)
    
    # Gráfico 2: Relación Demanda vs Distancia
    scatter = ax2.scatter(demandas, distancias, 
                         c=range(len(df)), cmap='viridis', 
                         s=200, alpha=0.6, edgecolors='black', linewidth=1.5)
    
    # Añadir etiquetas de puntos
    for idx, row in df.iterrows():
        ax2.annotate(row['Punto de Venta'], 
                    (demandas.iloc[idx], distancias[idx]),
                    xytext=(5, 5), textcoords='offset points',
                    fontsize=9)
    
    ax2.set_xlabel('Demanda (cajas/mes)', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Distancia al Centro de Gravedad', fontsize=12, fontweight='bold')
    ax2.set_title('Relación Demanda vs Distancia al Centro', 
                  fontsize=14, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()
    
    # Guardar gráfico
    fig.savefig('distancias_analisis.png', dpi=300, bbox_inches='tight')
    print("📸 Gráfico de distancias guardado como 'distancias_analisis.png'")

# Función para mostrar resultados detallados
def mostrar_resultados(df, centro_x, centro_y, demanda_total):
    """
    Muestra los resultados del cálculo en formato tabla
    """
    print("\n" + "="*70)
    print("RESULTADOS DEL CÁLCULO DEL CENTRO DE GRAVEDAD")
    print("="*70)
    
    print(f"\n📊 Resumen de datos:")
    print(f"   Total de puntos de venta: {len(df)}")
    print(f"   Demanda total: {demanda_total:,.0f} cajas/mes")
    print(f"   Demanda promedio: {demanda_total/len(df):,.0f} cajas/mes/punto")
    
    print(f"\n📍 Coordenadas del Centro de Gravedad:")
    print(f"   X = {centro_x:.2f}")
    print(f"   Y = {centro_y:.2f}")
    
    print("\n📈 Detalles por punto de venta (ordenados por distancia):")
    print("-"*70)
    print(f"{'Punto':<10} {'Demanda':<12} {'X':<8} {'Y':<8} {'Distancia':<12} {'% Demanda':<10}")
    print("-"*70)
    
    distancias = []
    for idx, row in df.iterrows():
        distancia = np.sqrt((row['Coordenada X'] - centro_x)**2 + 
                          (row['Coordenada Y'] - centro_y)**2)
        distancias.append((row['Punto de Venta'], 
                          row['Demanda (Di)\ncajas/mes'],
                          row['Coordenada X'],
                          row['Coordenada Y'],
                          distancia))
    
    # Ordenar por distancia
    distancias.sort(key=lambda x: x[4])
    
    for punto, demanda, x, y, distancia in distancias:
        porcentaje = (demanda / demanda_total) * 100
        print(f"{punto:<10} {demanda:<12,.0f} {x:<8.0f} {y:<8.0f} "
              f"{distancia:<12.2f} {porcentaje:<10.1f}%")
    
    print("-"*70)
    
    # Estadísticas adicionales
    distancias_vals = [d[4] for d in distancias]
    print(f"\n📐 Estadísticas de distancias:")
    print(f"   Distancia promedio: {np.mean(distancias_vals):.2f}")
    print(f"   Distancia mínima: {np.min(distancias_vals):.2f}")
    print(f"   Distancia máxima: {np.max(distancias_vals):.2f}")
    print(f"   Desviación estándar: {np.std(distancias_vals):.2f}")
    
    print(f"\n💡 Interpretación:")
    print(f"   El centro de gravedad se encuentra en ({centro_x:.1f}, {centro_y:.1f})")
    print(f"   Este punto minimiza la suma ponderada de distancias: Σ(Di * di)")
    print(f"   Es la ubicación óptima teórica para el centro de distribución")
    
    # Identificar puntos clave
    punto_mas_cercano = distancias[0]
    punto_mas_lejano = distancias[-1]
    print(f"\n🎯 Puntos clave:")
    print(f"   Punto más cercano: {punto_mas_cercano[0]} (distancia: {punto_mas_cercano[4]:.2f})")
    print(f"   Punto más lejano: {punto_mas_lejano[0]} (distancia: {punto_mas_lejano[4]:.2f})")

# Programa principal
def main():
    print("🚀 Iniciando cálculo del Centro de Gravedad con visualización avanzada")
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
        
        # Graficar mapa principal
        print("\n📊 Generando gráfico principal...")
        graficar_puntos_y_centro(df, centro_x, centro_y)
        
        # Graficar análisis de distancias
        print("\n📊 Generando análisis de distancias...")
        graficar_mapa_distancias(df, centro_x, centro_y)
        
        print("\n✅ Proceso completado exitosamente!")
        print("📁 Se han generado dos gráficos en alta resolución:")
        print("   - centro_gravedad_plot.png (Mapa de ubicaciones)")
        print("   - distancias_analisis.png (Análisis de distancias)")
        
    except Exception as e:
        print(f"❌ Error al procesar el archivo: {e}")

# Ejecutar el programa
if __name__ == "__main__":
    main()