# Instalar librerías necesarias
!pip install openpyxl folium plotly branca

import pandas as pd
import numpy as np
import folium
from folium import plugins
from folium.plugins import HeatMap, MarkerCluster, MeasureControl
import plotly.graph_objects as go
import matplotlib.pyplot as plt
import seaborn as sns
from google.colab import files
from IPython.display import IFrame, display

# Configurar estilo para gráficos estáticos
sns.set_style("whitegrid")
plt.rcParams['figure.dpi'] = 150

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
    df_clean = df.copy()
    df_clean.columns = df_clean.columns.str.replace('\n', ' ').str.strip()
    
    col_demanda = None
    col_latitud = None
    col_longitud = None
    col_ciudad = None
    
    for col in df_clean.columns:
        if 'Demanda' in col or 'cajas' in col:
            col_demanda = col
        elif 'Latitud' in col or 'latitud' in col:
            col_latitud = col
        elif 'Longitud' in col or 'longitud' in col:
            col_longitud = col
        elif 'Ciudad' in col or 'ciudad' in col:
            col_ciudad = col
    
    if not all([col_demanda, col_latitud, col_longitud, col_ciudad]):
        print(f"❌ No se encontraron todas las columnas requeridas")
        print(f"Columnas disponibles: {list(df_clean.columns)}")
        return None
    
    df_clean = df_clean.rename(columns={
        col_demanda: 'Demanda_cajas_mes',
        col_latitud: 'Latitud',
        col_longitud: 'Longitud',
        col_ciudad: 'Ciudad'
    })
    
    df_clean['Demanda_cajas_mes'] = df_clean['Demanda_cajas_mes'].astype(str).str.replace(',', '.').astype(float)
    df_clean['Latitud'] = df_clean['Latitud'].astype(str).str.replace(',', '.').astype(float)
    df_clean['Longitud'] = df_clean['Longitud'].astype(str).str.replace(',', '.').astype(float)
    df_clean['Ciudad_limpia'] = df_clean['Ciudad'].apply(lambda x: x.split(',')[0] if ',' in str(x) else str(x))
    
    return df_clean

# Función para calcular el centro de gravedad
def calcular_centro_gravedad(df):
    demanda_total = df['Demanda_cajas_mes'].sum()
    lat_cdg = np.sum(df['Demanda_cajas_mes'] * df['Latitud']) / demanda_total
    lon_cdg = np.sum(df['Demanda_cajas_mes'] * df['Longitud']) / demanda_total
    return lat_cdg, lon_cdg, demanda_total

# Función para crear mapa interactivo con Folium
def crear_mapa_folium(df, centro_lat, centro_lon):
    """
    Crea un mapa interactivo usando Folium
    """
    map_center = [df['Latitud'].mean(), df['Longitud'].mean()]
    
    m = folium.Map(location=map_center, zoom_start=4, 
                   tiles='OpenStreetMap',
                   control_scale=True)
    
    # Capas adicionales
    folium.TileLayer('CartoDB positron', name='Mapa Claro', attr='CartoDB').add_to(m)
    folium.TileLayer('CartoDB dark_matter', name='Mapa Oscuro', attr='CartoDB').add_to(m)
    folium.TileLayer('OpenStreetMap', name='Mapa Callejero', attr='OpenStreetMap').add_to(m)
    
    folium.LayerControl().add_to(m)
    marker_cluster = MarkerCluster(name='Puntos de Venta').add_to(m)
    
    demanda_max = df['Demanda_cajas_mes'].max()
    demanda_min = df['Demanda_cajas_mes'].min()
    
    for idx, row in df.iterrows():
        if row['Demanda_cajas_mes'] > 400:
            color = 'red'
        elif row['Demanda_cajas_mes'] > 300:
            color = 'orange'
        elif row['Demanda_cajas_mes'] > 200:
            color = 'green'
        else:
            color = 'blue'
        
        popup_text = f"""
        <div style="font-family: Arial; font-size: 12px;">
            <b>{row['Ciudad_limpia']}</b><br>
            <b>Demanda:</b> {row['Demanda_cajas_mes']:,.0f} cajas/mes<br>
            <b>Latitud:</b> {row['Latitud']:.4f}°<br>
            <b>Longitud:</b> {row['Longitud']:.4f}°
        </div>
        """
        
        folium.Marker(
            location=[row['Latitud'], row['Longitud']],
            popup=folium.Popup(popup_text, max_width=200),
            tooltip=row['Ciudad_limpia'],
            icon=folium.Icon(color=color, icon='info-sign')
        ).add_to(marker_cluster)
    
    popup_cdg = f"""
    <div style="font-family: Arial; font-size: 12px;">
        <b>⭐ CENTRO DE GRAVEDAD ⭐</b><br>
        <b>Ubicación óptima para el centro de distribución</b><br>
        <b>Latitud:</b> {centro_lat:.4f}°<br>
        <b>Longitud:</b> {centro_lon:.4f}°<br>
        <b>Demanda total:</b> {df['Demanda_cajas_mes'].sum():,.0f} cajas/mes
    </div>
    """
    
    folium.Marker(
        location=[centro_lat, centro_lon],
        popup=folium.Popup(popup_cdg, max_width=250),
        tooltip='Centro de Gravedad',
        icon=folium.Icon(color='red', icon='star', prefix='fa')
    ).add_to(m)
    
    folium.Circle(
        radius=200000,
        location=[centro_lat, centro_lon],
        color='red',
        fill=True,
        fill_opacity=0.1,
        popup='Radio de influencia (200 km)',
        weight=2
    ).add_to(m)
    
    for idx, row in df.iterrows():
        folium.PolyLine(
            locations=[[centro_lat, centro_lon], [row['Latitud'], row['Longitud']]],
            color='gray',
            weight=1,
            opacity=0.3,
            dash_array='5, 5'
        ).add_to(m)
    
    heat_data = [[row['Latitud'], row['Longitud'], row['Demanda_cajas_mes']] 
                 for idx, row in df.iterrows()]
    HeatMap(heat_data, radius=20, blur=15, min_opacity=0.3, 
            name='Mapa de Calor (Demanda)').add_to(m)
    
    MeasureControl(position='topleft', 
                   primary_length_unit='kilometers',
                   secondary_length_unit='miles').add_to(m)
    plugins.Fullscreen().add_to(m)
    plugins.LocateControl().add_to(m)
    
    return m

# Función para crear mapa interactivo con Plotly (corregida)
def crear_mapa_plotly(df, centro_lat, centro_lon):
    """
    Crea un mapa interactivo usando Plotly - Versión corregida
    """
    fig = go.Figure()
    
    # Normalizar tamaños
    demandas_norm = (df['Demanda_cajas_mes'] - df['Demanda_cajas_mes'].min()) / \
                    (df['Demanda_cajas_mes'].max() - df['Demanda_cajas_mes'].min())
    tamanos = 15 + demandas_norm * 35  # Tamaños entre 15 y 50
    
    # Agregar los puntos de venta
    fig.add_trace(go.Scattermapbox(
        lat=df['Latitud'],
        lon=df['Longitud'],
        mode='markers+text',
        marker=dict(
            size=tamanos,
            color=df['Demanda_cajas_mes'],
            colorscale='Viridis',
            showscale=True,
            colorbar=dict(
                title="Demanda<br>(cajas/mes)",
                thickness=20,
                len=0.5
            ),
            opacity=0.7
        ),
        text=df['Ciudad_limpia'],
        textposition='top center',
        textfont=dict(size=10, color='darkblue'),
        hovertemplate='<b>%{text}</b><br>' +
                      '<b>Demanda:</b> %{marker.size:.0f} cajas/mes<br>' +
                      '<b>Latitud:</b> %{lat:.4f}°<br>' +
                      '<b>Longitud:</b> %{lon:.4f}°<br>' +
                      '<extra></extra>',
        name='Puntos de Venta'
    ))
    
    # Agregar el centro de gravedad
    fig.add_trace(go.Scattermapbox(
        lat=[centro_lat],
        lon=[centro_lon],
        mode='markers+text',
        marker=dict(
            size=25,
            color='red',
            symbol='star'
        ),
        text=['Centro de Gravedad'],
        textposition='top center',
        textfont=dict(size=12, color='red'),
        hovertemplate='<b>⭐ CENTRO DE GRAVEDAD ⭐</b><br>' +
                      '<b>Latitud:</b> %{lat:.4f}°<br>' +
                      '<b>Longitud:</b> %{lon:.4f}°<br>' +
                      '<b>Demanda Total:</b> {:.0f} cajas/mes<br>'.format(df['Demanda_cajas_mes'].sum()) +
                      '<extra></extra>',
        name='Centro de Gravedad'
    ))
    
    # Configurar el diseño del mapa
    fig.update_layout(
        mapbox=dict(
            style='open-street-map',
            center=dict(lat=df['Latitud'].mean(), lon=df['Longitud'].mean()),
            zoom=3,
            pitch=0
        ),
        title=dict(
            text='<b>Análisis de Localización - Centro de Gravedad</b><br>' +
                 '<span style="font-size: 12px;">Ubicación óptima del centro de distribución</span>',
            x=0.5,
            xanchor='center',
            font=dict(size=16)
        ),
        showlegend=True,
        legend=dict(
            x=0.01,
            y=0.99,
            bgcolor='rgba(255, 255, 255, 0.8)',
            bordercolor='black',
            borderwidth=1
        ),
        hovermode='closest',
        width=1000,
        height=700,
        margin=dict(l=0, r=0, t=60, b=0)
    )
    
    # Agregar anotación con información adicional
    fig.add_annotation(
        x=0.02,
        y=0.98,
        xref='paper',
        yref='paper',
        text=f'<b>📊 Estadísticas:</b><br>' +
             f'Demanda Total: {df["Demanda_cajas_mes"].sum():,.0f} cajas/mes<br>' +
             f'N° de Puntos: {len(df)}<br>' +
             f'Centro: ({centro_lat:.2f}°, {centro_lon:.2f}°)',
        showarrow=False,
        font=dict(size=10),
        bgcolor='rgba(255, 255, 255, 0.8)',
        bordercolor='black',
        borderwidth=1,
        borderpad=4,
        align='left'
    )
    
    return fig

# Función para crear gráficos estáticos complementarios
def crear_graficos_estaticos(df, centro_lat, centro_lon):
    """
    Crea gráficos estáticos adicionales para análisis
    """
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # 1. Gráfico de barras de demandas
    ax1 = axes[0, 0]
    ciudades_ordenadas = df.sort_values('Demanda_cajas_mes', ascending=True)
    colors = plt.cm.YlOrRd(np.linspace(0.3, 0.9, len(df)))
    ax1.barh(ciudades_ordenadas['Ciudad_limpia'], ciudades_ordenadas['Demanda_cajas_mes'], color=colors)
    ax1.set_xlabel('Demanda (cajas/mes)', fontsize=10)
    ax1.set_title('Demanda por Ciudad', fontsize=12, fontweight='bold')
    ax1.grid(True, alpha=0.3, axis='x')
    
    for i, (idx, row) in enumerate(ciudades_ordenadas.iterrows()):
        ax1.text(row['Demanda_cajas_mes'] + 5, i, f"{row['Demanda_cajas_mes']:,.0f}", 
                va='center', fontsize=9)
    
    # 2. Gráfico circular de participación
    ax2 = axes[0, 1]
    sizes = df['Demanda_cajas_mes']
    labels = df['Ciudad_limpia']
    colors_circle = plt.cm.Set3(np.linspace(0, 1, len(df)))
    wedges, texts, autotexts = ax2.pie(sizes, labels=labels, colors=colors_circle,
                                        autopct='%1.1f%%', startangle=90)
    ax2.set_title('Participación por Demanda', fontsize=12, fontweight='bold')
    
    # 3. Distancias al centro de gravedad
    ax3 = axes[1, 0]
    distancias = []
    for idx, row in df.iterrows():
        dist = np.sqrt((row['Latitud'] - centro_lat)**2 + (row['Longitud'] - centro_lon)**2)
        distancias.append(dist)
    
    df_temp = df.copy()
    df_temp['Distancia'] = distancias
    df_temp = df_temp.sort_values('Distancia')
    
    bars = ax3.barh(df_temp['Ciudad_limpia'], df_temp['Distancia'], color='steelblue', alpha=0.7)
    ax3.set_xlabel('Distancia al Centro (grados)', fontsize=10)
    ax3.set_title('Distancias al Centro de Gravedad', fontsize=12, fontweight='bold')
    ax3.grid(True, alpha=0.3, axis='x')
    
    for i, (idx, row) in enumerate(df_temp.iterrows()):
        ax3.text(row['Distancia'] + 0.05, i, f"{row['Distancia']:.3f}°", 
                va='center', fontsize=9)
    
    # 4. Relación Demanda vs Distancia
    ax4 = axes[1, 1]
    scatter = ax4.scatter(df['Demanda_cajas_mes'], distancias, 
                          c=distancias, cmap='YlOrRd', 
                          s=100, alpha=0.6, edgecolors='black', linewidth=1)
    plt.colorbar(scatter, ax=ax4, label='Distancia (grados)')
    
    for idx, row in df.iterrows():
        ax4.annotate(row['Ciudad_limpia'], 
                    (row['Demanda_cajas_mes'], distancias[idx]),
                    xytext=(5, 5), textcoords='offset points',
                    fontsize=8)
    
    ax4.set_xlabel('Demanda (cajas/mes)', fontsize=10)
    ax4.set_ylabel('Distancia al Centro (grados)', fontsize=10)
    ax4.set_title('Relación Demanda vs Distancia', fontsize=12, fontweight='bold')
    ax4.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()
    
    return fig

# Función para mostrar resultados detallados
def mostrar_resultados(df, centro_lat, centro_lon, demanda_total):
    """
    Muestra los resultados del cálculo en formato tabla
    """
    print("\n" + "="*85)
    print("RESULTADOS DEL CÁLCULO DEL CENTRO DE GRAVEDAD")
    print("="*85)
    
    print(f"\n📊 Resumen de datos:")
    print(f"   Total de puntos de venta: {len(df)}")
    print(f"   Demanda total: {demanda_total:,.0f} cajas/mes")
    print(f"   Demanda promedio: {demanda_total/len(df):,.0f} cajas/mes/punto")
    print(f"   Demanda máxima: {df['Demanda_cajas_mes'].max():,.0f} cajas/mes")
    print(f"   Demanda mínima: {df['Demanda_cajas_mes'].min():,.0f} cajas/mes")
    
    print(f"\n📍 Coordenadas del Centro de Gravedad:")
    print(f"   Latitud: {centro_lat:.4f}°")
    print(f"   Longitud: {centro_lon:.4f}°")
    
    print("\n📈 Detalles por punto de venta (ordenados por distancia):")
    print("-"*85)
    print(f"{'Ciudad':<20} {'Demanda':<12} {'Latitud':<12} {'Longitud':<12} {'Distancia':<12} {'% Demanda':<10}")
    print("-"*85)
    
    distancias = []
    for idx, row in df.iterrows():
        distancia = np.sqrt((row['Latitud'] - centro_lat)**2 + 
                          (row['Longitud'] - centro_lon)**2)
        distancias.append((row['Ciudad_limpia'], 
                          row['Demanda_cajas_mes'],
                          row['Latitud'],
                          row['Longitud'],
                          distancia))
    
    distancias.sort(key=lambda x: x[4])
    
    for ciudad, demanda, lat, lon, distancia in distancias:
        porcentaje = (demanda / demanda_total) * 100
        print(f"{ciudad:<20} {demanda:<12,.0f} {lat:<12.4f} {lon:<12.4f} "
              f"{distancia:<12.4f} {porcentaje:<10.1f}%")
    
    print("-"*85)
    
    distancias_vals = [d[4] for d in distancias]
    print(f"\n📐 Estadísticas de distancias (en grados):")
    print(f"   Distancia promedio: {np.mean(distancias_vals):.4f}")
    print(f"   Distancia mínima: {np.min(distancias_vals):.4f}")
    print(f"   Distancia máxima: {np.max(distancias_vals):.4f}")
    print(f"   Desviación estándar: {np.std(distancias_vals):.4f}")
    
    punto_mas_cercano = distancias[0]
    punto_mas_lejano = distancias[-1]
    punto_mayor_demanda = max(distancias, key=lambda x: x[1])
    punto_menor_demanda = min(distancias, key=lambda x: x[1])
    
    print(f"\n🎯 Puntos clave:")
    print(f"   Ciudad más cercana al centro: {punto_mas_cercano[0]} (distancia: {punto_mas_cercano[4]:.4f}°)")
    print(f"   Ciudad más lejana al centro: {punto_mas_lejano[0]} (distancia: {punto_mas_lejano[4]:.4f}°)")
    print(f"   Ciudad con mayor demanda: {punto_mayor_demanda[0]} ({punto_mayor_demanda[1]:,.0f} cajas/mes)")
    print(f"   Ciudad con menor demanda: {punto_menor_demanda[0]} ({punto_menor_demanda[1]:,.0f} cajas/mes)")
    
    print(f"\n💡 Interpretación:")
    print(f"   El centro de gravedad se encuentra en ({centro_lat:.2f}°, {centro_lon:.2f}°)")
    print(f"   Este punto minimiza la suma ponderada de distancias: Σ(Di * di)")
    print(f"   Es la ubicación óptima teórica para el centro de distribución")

# Programa principal
def main():
    print("🚀 Iniciando cálculo del Centro de Gravedad con mapas reales")
    print("📍 Visualización geográfica interactiva")
    print("-"*50)
    
    filename = cargar_archivo()
    
    if filename is None:
        print("❌ No se cargó ningún archivo")
        return
    
    try:
        df = pd.read_excel(filename, engine='openpyxl')
        
        print("\n✅ Archivo cargado correctamente. Primeras filas:")
        print(df.head())
        
        df = preparar_datos(df)
        
        if df is None:
            return
        
        print("\n📊 Datos después de limpieza:")
        print(df[['Ciudad_limpia', 'Demanda_cajas_mes', 'Latitud', 'Longitud']].head())
        
        centro_lat, centro_lon, demanda_total = calcular_centro_gravedad(df)
        
        mostrar_resultados(df, centro_lat, centro_lon, demanda_total)
        
        # Crear y mostrar mapa con Folium
        print("\n🗺️ Generando mapa interactivo con Folium...")
        mapa_folium = crear_mapa_folium(df, centro_lat, centro_lon)
        mapa_folium.save('mapa_centro_gravedad_folium.html')
        print("📁 Mapa Folium guardado como 'mapa_centro_gravedad_folium.html'")
        
        # Mostrar el mapa en Colab
        display(IFrame('mapa_centro_gravedad_folium.html', width=1000, height=600))
        
        # Crear y mostrar mapa con Plotly
        print("\n🗺️ Generando mapa interactivo con Plotly...")
        mapa_plotly = crear_mapa_plotly(df, centro_lat, centro_lon)
        mapa_plotly.show()
        
        # Guardar mapa Plotly como HTML
        mapa_plotly.write_html('mapa_centro_gravedad_plotly.html')
        print("📁 Mapa Plotly guardado como 'mapa_centro_gravedad_plotly.html'")
        
        # Crear gráficos estáticos complementarios
        print("\n📊 Generando gráficos estáticos complementarios...")
        graficos_estaticos = crear_graficos_estaticos(df, centro_lat, centro_lon)
        
        print("\n✅ Proceso completado exitosamente!")
        print("\n📁 Archivos generados:")
        print("   - mapa_centro_gravedad_folium.html (Mapa interactivo con Folium)")
        print("   - mapa_centro_gravedad_plotly.html (Mapa interactivo con Plotly)")
        print("\n💡 Los mapas interactivos permiten:")
        print("   - Zoom y desplazamiento")
        print("   - Clic en puntos para ver información detallada")
        print("   - Capas adicionales")
        print("   - Medición de distancias")
        print("   - Mapa de calor de demanda")
        
    except Exception as e:
        print(f"❌ Error al procesar el archivo: {e}")
        import traceback
        traceback.print_exc()

# Ejecutar el programa
if __name__ == "__main__":
    main()