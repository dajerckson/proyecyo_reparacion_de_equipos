import matplotlib
matplotlib.use('Agg')  # Para uso en servidor web
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import numpy as np
import base64
from io import BytesIO
from matplotlib import cm

def generar_grafico_barras_3d(ventas_data, periodo=""):
    """
    Genera un gráfico de barras 3D con datos de ventas - VERSIÓN MEJORADA
    """
    fig = plt.figure(figsize=(14, 8))
    ax = fig.add_subplot(111, projection='3d')
    
    # Preparar datos con nombres mejorados
    productos = []
    nombres_completos = []  # Para tooltips
    for item in ventas_data:
        nombre = item['articulo']
        nombres_completos.append(nombre)  # Guardar nombre completo
        
        # Acortar nombres largos para mejor visualización en etiquetas
        if len(nombre) > 20:
            nombre = nombre[:18] + "..."
        productos.append(nombre)
    
    cantidades = [item['cantidad_total'] for item in ventas_data]
    
    # Si no hay datos, crear un gráfico vacío
    if not cantidades:
        cantidades = [0]
        productos = ["Sin ventas"]
        nombres_completos = ["No hay datos de ventas"]
    
    # Configurar posiciones 3D
    x_pos = np.arange(len(productos))
    y_pos = np.zeros(len(productos))
    z_pos = np.zeros(len(productos))
    
    # Configurar dimensiones de las barras
    dx = dy = 0.8
    dz = cantidades
    
    # Crear colores gradient mejorados
    colors = cm.viridis(np.linspace(0, 1, len(productos)))
    
    # Crear barras 3D
    bars = ax.bar3d(x_pos, y_pos, z_pos, dx, dy, dz, 
                   color=colors, alpha=0.8, shade=True)
    
    # Configurar el gráfico con mejoras
    ax.set_xlabel('Productos', fontsize=12, fontweight='bold')
    ax.set_ylabel('')
    ax.set_zlabel('Cantidad Vendida', fontsize=12, fontweight='bold')
    
    # Título con período si está disponible - SOLO UNA FECHA
    titulo = 'Ventas por Producto - Vista 3D'
    if periodo:
        # Extraer solo la fecha final para mostrar
        if " - " in periodo:
            fecha_final = periodo.split(" - ")[1]
            titulo += f'\n{fecha_final}'
        else:
            titulo += f'\n{periodo}'
    
    ax.set_title(titulo, fontsize=14, fontweight='bold', pad=20)
    
    # Mejorar etiquetas del eje X
    ax.set_xticks(x_pos)
    ax.set_xticklabels(productos, rotation=45, ha='right', fontsize=9)
    
    # Añadir valores en las barras
    for i, (x, z) in enumerate(zip(x_pos, dz)):
        if z > 0:  # Solo añadir texto si hay ventas
            ax.text(x + dx/2, 0, z + 0.1, f'{int(z)}', 
                    ha='center', va='bottom', fontsize=8, fontweight='bold')
    
    # Mejorar la perspectiva
    ax.view_init(elev=25, azim=45)
    
    # Ajustar diseño
    plt.tight_layout()
    
    # Convertir a base64 para mostrar en HTML
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=120, bbox_inches='tight')
    buffer.seek(0)
    image_png = buffer.getvalue()
    buffer.close()
    
    graphic = base64.b64encode(image_png).decode('utf-8')
    plt.close(fig)
    
    return graphic

def generar_grafico_circular_3d(ventas_data):
    """
    Genera un gráfico circular 3D con datos ordenados - VERSIÓN MEJORADA
    """
    fig = plt.figure(figsize=(12, 8))
    
    # Crear un subplot 2D para el gráfico circular normal
    ax = fig.add_subplot(111)
    
    # Preparar datos y ordenarlos por cantidad (de mayor a menor)
    datos_ordenados = sorted(ventas_data, key=lambda x: x['cantidad_total'], reverse=True)
    
    productos = [item['articulo'] for item in datos_ordenados]
    cantidades = [item['cantidad_total'] for item in datos_ordenados]
    
    # Si no hay datos, crear un gráfico vacío
    if not cantidades:
        cantidades = [1]
        productos = ["Sin ventas"]
    
    # Colores - usar menos colores para mejor distinción
    colors = plt.cm.Set3(np.linspace(0, 1, len(productos)))
    
    # Crear gráfico circular 2D normal pero con efectos 3D
    wedges, texts, autotexts = ax.pie(cantidades, 
                                     colors=colors,
                                     autopct='%1.1f%%', 
                                     startangle=90,
                                     shadow=True, 
                                     explode=[0.02] * len(productos),  # Menos explosión
                                     wedgeprops={'edgecolor': 'w', 'linewidth': 1.5})
    
    # Mejorar las etiquetas de porcentaje
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontweight('bold')
        autotext.set_fontsize(9)
    
    # Mejorar las etiquetas de productos
    for text in texts:
        text.set_fontsize(8)
        text.set_fontweight('bold')
    
    ax.set_title('Distribución de Ventas - Vista 3D', fontsize=14, fontweight='bold', pad=20)
    
    # Añadir leyenda ordenada
    ax.legend(wedges, productos, title="Productos", 
              loc="center left", 
              bbox_to_anchor=(1, 0, 0.5, 1),
              fontsize=8,
              title_fontsize=9)
    
    # Asegurar que el gráfico sea circular
    ax.axis('equal')
    
    plt.tight_layout()
    
    # Convertir a base64
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
    buffer.seek(0)
    image_png = buffer.getvalue()
    buffer.close()
    
    graphic = base64.b64encode(image_png).decode('utf-8')
    plt.close(fig)
    
    return graphic

def generar_grafico_circular_3d_alternativo(ventas_data):
    """
    Alternativa: Gráfico de anillo 3D - VERSIÓN MEJORADA
    """
    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection='3d')
    
    # Preparar datos ordenados
    datos_ordenados = sorted(ventas_data, key=lambda x: x['cantidad_total'], reverse=True)
    
    productos = [item['articulo'] for item in datos_ordenados]
    cantidades = [item['cantidad_total'] for item in datos_ordenados]
    colors = plt.cm.viridis(np.linspace(0, 1, len(productos)))
    
    # Si no hay datos, mostrar mensaje
    if not cantidades or sum(cantidades) == 0:
        ax.text(0, 0, 0, 'No hay datos de ventas', 
                ha='center', va='center', fontsize=12, fontweight='bold')
        ax.set_xlim(-1, 1)
        ax.set_ylim(-1, 1)
        ax.set_zlim(-1, 1)
    else:
        # Crear un gráfico de anillo
        theta = np.linspace(0, 2*np.pi, 100)
        radius = 1
        
        # Crear capas para efecto 3D
        for i, (cantidad, color, producto) in enumerate(zip(cantidades, colors, productos)):
            # Calcular el ángulo para esta porción
            start_angle = 2 * np.pi * sum(cantidades[:i]) / sum(cantidades)
            end_angle = 2 * np.pi * sum(cantidades[:i+1]) / sum(cantidades)
            
            # Crear los puntos para esta porción
            theta_portion = np.linspace(start_angle, end_angle, 30)
            x = np.cos(theta_portion) * radius
            y = np.sin(theta_portion) * radius
            
            # Crear la porción en 3D
            z = np.zeros_like(x)
            ax.plot(x, y, z, color=color, linewidth=20, alpha=0.7)
            
            # Añadir etiqueta
            mid_angle = (start_angle + end_angle) / 2
            label_radius = 1.3
            label_x = np.cos(mid_angle) * label_radius
            label_y = np.sin(mid_angle) * label_radius
            
            # Acortar nombre para etiqueta
            nombre_corto = producto[:12] + "..." if len(producto) > 12 else producto
            ax.text(label_x, label_y, 0, nombre_corto, 
                    ha='center', va='center', fontsize=7, fontweight='bold',
                    bbox=dict(boxstyle="round,pad=0.2", facecolor='white', alpha=0.8))
    
    ax.set_xlim(-1.5, 1.5)
    ax.set_ylim(-1.5, 1.5)
    ax.set_zlim(-0.1, 0.1)
    ax.set_box_aspect([1,1,0.1])
    ax.view_init(elev=20, azim=75)
    ax.set_title('Distribución de Ventas - Vista 3D', fontsize=14, fontweight='bold')
    ax.axis('off')
    
    plt.tight_layout()
    
    # Convertir a base64
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
    buffer.seek(0)
    image_png = buffer.getvalue()
    buffer.close()
    
    graphic = base64.b64encode(image_png).decode('utf-8')
    plt.close(fig)
    
    return graphic

def generar_graficos_interactivos(ventas_data, top_items_data, periodo=""):
    """
    Genera ambos gráficos 3D con período específico
    """
    # Usa la versión mejorada del gráfico de barras con período
    grafico_barras = generar_grafico_barras_3d(top_items_data, periodo)
    grafico_circular = generar_grafico_circular_3d(top_items_data)
    
    return {
        'grafico_barras_3d': grafico_barras,
        'grafico_circular_3d': grafico_circular
    }