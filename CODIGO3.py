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

# Función para limpiar y preparar los datos
def preparar_datos(df):
    """
    Limpia y prepara los datos del DataFrame
    """
    # Crear una copia para no modificar el original
    df_clean = df.copy()
    
    # Limpiar nombres de columnas (remover espacios y saltos de línea)
    df_clean.columns = df_clean.columns.str.replace('\n', ' ').str.strip()
    
    # Identificar las columnas correctas
    col_demanda = None
    col_latitud = None
    col_longitud = None
    
    for col in df_clean.columns:
        if 'Demanda' in col or 'cajas' in col:
            col_demanda = col
        elif 'Latitud' in col or 'latitud' in col:
            col_latitud = col
        elif 'Longitud' in col or 'longitud' in col:
            col_longitud = col
    
    # Verificar que se encontraron las columnas
    if not all([col_demanda, col_latitud, col_longitud]):
        print(f"❌ No se encontraron todas las columnas requeridas")
        print(f"Columnas disponibles: {list(df_clean.columns)}")
        return None
    
    # Renombrar columnas para consistencia
    df_clean = df_clean.rename(columns={
        col_demanda: 'Demanda_cajas_mes',
        col_latitud: 'Latitud',
        col_longitud: 'Longitud'
    })
    
    # Limpiar valores numéricos
    # Reemplazar comas por puntos en números (formato europeo)
    df_clean['Demanda_cajas_mes'] = df_clean['Demanda_cajas_mes'].astype(str).str.replace(',', '.').astype(float)
    df_clean['Latitud'] = df_clean['Latitud'].astype(str).str.replace(',', '.').astype(float)
    df_clean['Longitud'] = df_clean['Longitud'].astype(str).str.replace(',', '.').astype(float)
    
    return df_clean

# Función para calcular el centro de gravedad
def calcular_centro_gravedad(df):
    """
    Calcula el centro de gravedad ponderado por la demanda
    Fórmula: 
    Lat_cdg = Σ(Di * Lat_i) / Σ(Di)
    Lon_cdg = Σ(Di * Lon_i) / Σ(Di)
    """
    demanda_total = df['Demanda_cajas_mes'].sum()
    
    lat_cdg = np.sum(df['Demanda_cajas_mes'] * df['Latitud']) / demanda_total
    lon_cdg = np.sum(df['Demanda_cajas_mes'] * df['Longitud']) / demanda_total
    
    return lat_cdg, lon_cdg, demanda_total

# Función para crear la gráfica mejorada con seaborn
def graficar_puntos_y_centro(df, centro_lat, centro_lon):
    """
    Grafica los puntos de venta y el centro de gravedad usando seaborn
    """
    # Crear figura con tamaño adecuado
    fig, ax = plt.subplots(figsize=(14, 10))
    
    # Crear scatter plot con seaborn
    scatter = sns.scatterplot(
        data=df,
        x='Longitud',
        y='Latitud',
        size='Demanda_cajas_mes',
        sizes=(100, 800),  # Rango de tamaños
        hue='Demanda_cajas_mes',
        palette='viridis',
        alpha=0.7,
        edgecolor='black',
        linewidth=1.5,
        legend='brief',
        ax=ax
    )
    
    # Graficar el centro de gravedad
    ax.scatter(centro_lon, centro_lat, 
              s=400, 
              c='red', 
              marker='*', 
              edgecolors='darkred',
              linewidth=2,
              label='Centro de Gravedad',
              zorder=10,
              alpha=0.9)
    
    # Agregar etiquetas para los puntos de venta
    for idx, row in df.iterrows():
        # Extraer nombre de la ciudad (primera parte antes de la coma)
        ciudad_nombre = row['Ciudad'].split(',')[0] if ',' in row['Ciudad'] else row['Ciudad']
        
        ax.annotate(ciudad_nombre, 
                   (row['Longitud'], row['Latitud']),
                   xytext=(8, 8), 
                   textcoords='offset points',
                   fontsize=9,
                   fontweight='bold',
                   bbox=dict(boxstyle='round,pad=0.3', 
                            facecolor='white', 
                            edgecolor='gray',
                            alpha=0.7),
                   alpha=0.8)
    
    # Agregar anotación del centro de gravedad
    ax.annotate(f'Centro de Gravedad\n({centro_lat:.2f}°, {centro_lon:.2f}°)',
               (centro_lon, centro_lat),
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
    ax.set_xlabel('Longitud (°)', fontsize=14, fontweight='bold')
    ax.set_ylabel('Latitud (°)', fontsize=14, fontweight='bold')
    ax.set_title('Análisis de Localización - Centro de Gravedad\n' +
                'Puntos de Venta y Ubicación Óptima del Centro de Distribución', 
                fontsize=16, fontweight='bold', pad=20)
    
    # Ajustar límites con un margen
    lon_min, lon_max = df['Longitud'].min(), df['Longitud'].max()
    lat_min, lat_max = df['Latitud'].min(), df['Latitud'].max()
    lon_margin = (lon_max - lon_min) * 0.1
    lat_margin = (lat_max - lat_min) * 0.1
    ax.set_xlim(lon_min - lon_margin, lon_max + lon_margin)
    ax.set_ylim(lat_min - lat_margin, lat_max + lat_margin)
    
    # Mejorar la leyenda
    ax.legend(loc='upper left', frameon=True, fancybox=True, shadow=True, fontsize=11)
    
    # Agregar cuadrícula personalizada
    ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)
    
    # Agregar texto con información adicional
    demanda_total = df['Demanda_cajas_mes'].sum()
    info_text = f'Demanda Total: {demanda_total:,.0f} cajas/mes\n' + \
                f'Centro: ({centro_lat:.2f}°, {centro_lon:.2f}°)'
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
def graficar_mapa_distancias(df, centro_lat, centro_lon):
    """
    Crea un mapa de calor mostrando las distancias al centro de gravedad
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    
    # Calcular distancias (usando distancia euclidiana simple)
    demandas = df['Demanda_cajas_mes']
    distancias = []
    ciudades = []
    
    for idx, row in df.iterrows():
        # Extraer nombre de la ciudad
        ciudad_nombre = row['Ciudad'].split(',')[0] if ',' in row['Ciudad'] else row['Ciudad']
        
        # Calcular distancia euclidiana (en grados)
        distancia = np.sqrt((row['Latitud'] - centro_lat)**2 + 
                          (row['Longitud'] - centro_lon)**2)
        distancias.append(distancia)
        ciudades.append(ciudad_nombre)
    
    # Ordenar por distancia
    datos_ordenados = sorted(zip(ciudades, distancias, demandas), key=lambda x: x[1])
    ciudades_ord, distancias_ord, demandas_ord = zip(*datos_ordenados)
    
    # Gráfico de barras de distancias
    bars = ax1.bar(range(len(ciudades_ord)), distancias_ord, 
                   color=sns.color_palette("YlOrRd", len(ciudades_ord)))
    ax1.set_xlabel('Ciudad', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Distancia al Centro de Gravedad (grados)', fontsize=12, fontweight='bold')
    ax1.set_title('Distancias al Centro de Gravedad\n(Ordenadas por proximidad)', 
                  fontsize=14, fontweight='bold')
    ax1.set_xticks(range(len(ciudades_ord)))
    ax1.set_xticklabels(ciudades_ord, rotation=45, ha='right')
    ax1.grid(True, alpha=0.3, axis='y')
    
    # Añadir valores en las barras
    for i, (bar, dist) in enumerate(zip(bars, distancias_ord)):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
                f'{dist:.3f}', ha='center', va='bottom', fontsize=9)
    
    # Gráfico 2: Relación Demanda vs Distancia
    scatter = ax2.scatter(demandas, distancias, 
                         c=range(len(df)), cmap='viridis', 
                         s=200, alpha=0.6, edgecolors='black', linewidth=1.5)
    
    # Añadir etiquetas de puntos
    for idx, (ciudad, demanda, distancia) in enumerate(zip(ciudades, demandas, distancias)):
        ax2.annotate(ciudad, 
                    (demanda, distancia),
                    xytext=(5, 5), textcoords='offset points',
                    fontsize=9)
    
    ax2.set_xlabel('Demanda (cajas/mes)', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Distancia al Centro de Gravedad (grados)', fontsize=12, fontweight='bold')
    ax2.set_title('Relación Demanda vs Distancia al Centro', 
                  fontsize=14, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()
    
    # Guardar gráfico
    fig.savefig('distancias_analisis.png', dpi=300, bbox_inches='tight')
    print("📸 Gráfico de distancias guardado como 'distancias_analisis.png'")

# Función para mostrar resultados detallados
def mostrar_resultados(df, centro_lat, centro_lon, demanda_total):
    """
    Muestra los resultados del cálculo en formato tabla
    """
    print("\n" + "="*80)
    print("RESULTADOS DEL CÁLCULO DEL CENTRO DE GRAVEDAD")
    print("="*80)
    
    print(f"\n📊 Resumen de datos:")
    print(f"   Total de puntos de venta: {len(df)}")
    print(f"   Demanda total: {demanda_total:,.0f} cajas/mes")
    print(f"   Demanda promedio: {demanda_total/len(df):,.0f} cajas/mes/punto")
    
    print(f"\n📍 Coordenadas del Centro de Gravedad:")
    print(f"   Latitud: {centro_lat:.4f}°")
    print(f"   Longitud: {centro_lon:.4f}°")
    
    print("\n📈 Detalles por punto de venta (ordenados por distancia):")
    print("-"*80)
    print(f"{'Ciudad':<20} {'Demanda':<12} {'Latitud':<12} {'Longitud':<12} {'Distancia':<12} {'% Demanda':<10}")
    print("-"*80)
    
    distancias = []
    for idx, row in df.iterrows():
        ciudad_nombre = row['Ciudad'].split(',')[0] if ',' in row['Ciudad'] else row['Ciudad']
        distancia = np.sqrt((row['Latitud'] - centro_lat)**2 + 
                          (row['Longitud'] - centro_lon)**2)
        distancias.append((ciudad_nombre, 
                          row['Demanda_cajas_mes'],
                          row['Latitud'],
                          row['Longitud'],
                          distancia))
    
    # Ordenar por distancia
    distancias.sort(key=lambda x: x[4])
    
    for ciudad, demanda, lat, lon, distancia in distancias:
        porcentaje = (demanda / demanda_total) * 100
        print(f"{ciudad:<20} {demanda:<12,.0f} {lat:<12.4f} {lon:<12.4f} "
              f"{distancia:<12.4f} {porcentaje:<10.1f}%")
    
    print("-"*80)
    
    # Estadísticas adicionales
    distancias_vals = [d[4] for d in distancias]
    print(f"\n📐 Estadísticas de distancias (en grados):")
    print(f"   Distancia promedio: {np.mean(distancias_vals):.4f}")
    print(f"   Distancia mínima: {np.min(distancias_vals):.4f}")
    print(f"   Distancia máxima: {np.max(distancias_vals):.4f}")
    print(f"   Desviación estándar: {np.std(distancias_vals):.4f}")
    
    print(f"\n💡 Interpretación:")
    print(f"   El centro de gravedad se encuentra en ({centro_lat:.2f}°, {centro_lon:.2f}°)")
    print(f"   Este punto minimiza la suma ponderada de distancias: Σ(Di * di)")
    print(f"   Es la ubicación óptima teórica para el centro de distribución")
    
    # Identificar puntos clave
    punto_mas_cercano = distancias[0]
    punto_mas_lejano = distancias[-1]
    print(f"\n🎯 Puntos clave:")
    print(f"   Ciudad más cercana: {punto_mas_cercano[0]} (distancia: {punto_mas_cercano[4]:.4f}°)")
    print(f"   Ciudad más lejana: {punto_mas_lejano[0]} (distancia: {punto_mas_lejano[4]:.4f}°)")

# Función para convertir a coordenadas geográficas (si es necesario)
def convertir_coordenadas_geograficas(df):
    """
    Convierte coordenadas a formato numérico si es necesario
    """
    # Verificar si las coordenadas están en formato decimal con comas
    for col in ['Latitud', 'Longitud']:
        if col in df.columns:
            # Convertir a string y reemplazar comas por puntos
            df[col] = df[col].astype(str).str.replace(',', '.').astype(float)
    return df

# Programa principal
def main():
    print("🚀 Iniciando cálculo del Centro de Gravedad con visualización avanzada")
    print("📍 Adaptado para coordenadas geográficas (Latitud/Longitud)")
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
        
        # Preparar y limpiar los datos
        df = preparar_datos(df)
        
        if df is None:
            return
        
        # Convertir coordenadas a formato numérico
        df = convertir_coordenadas_geograficas(df)
        
        print("\n📊 Datos después de limpieza:")
        print(df.head())
        
        # Verificar que las columnas necesarias existen
        if not all(col in df.columns for col in ['Ciudad', 'Demanda_cajas_mes', 'Latitud', 'Longitud']):
            print("❌ El archivo no tiene las columnas requeridas después de la limpieza")
            print(f"Columnas encontradas: {list(df.columns)}")
            return
        
        # Calcular centro de gravedad
        centro_lat, centro_lon, demanda_total = calcular_centro_gravedad(df)
        
        # Mostrar resultados
        mostrar_resultados(df, centro_lat, centro_lon, demanda_total)
        
        # Graficar mapa principal
        print("\n📊 Generando gráfico principal...")
        graficar_puntos_y_centro(df, centro_lat, centro_lon)
        
        # Graficar análisis de distancias
        print("\n📊 Generando análisis de distancias...")
        graficar_mapa_distancias(df, centro_lat, centro_lon)
        
        print("\n✅ Proceso completado exitosamente!")
        print("📁 Se han generado dos gráficos en alta resolución:")
        print("   - centro_gravedad_plot.png (Mapa de ubicaciones geográficas)")
        print("   - distancias_analisis.png (Análisis de distancias)")
        
    except Exception as e:
        print(f"❌ Error al procesar el archivo: {e}")
        import traceback
        traceback.print_exc()

# Ejecutar el programa
if __name__ == "__main__":
    main()