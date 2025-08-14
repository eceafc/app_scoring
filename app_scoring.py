#!/usr/bin/env python
# coding: utf-8

# In[1]:


from codigo_de_ejecucion import *
import streamlit as st
from streamlit_echarts import st_echarts


# In[2]:


#CONFIGURACION DE LA PÁGINA
st.set_page_config(
     page_title = 'eDev Risk Score Analyzer',
     page_icon = 'logo edevices.jpg',
     layout = 'wide')


# In[3]:


#CONFIGURAR SIDEBAR
with st.sidebar:
    principal = st.number_input('Importe Solicitado', 500, 50000)
    finalidad = st.selectbox('Finalidad Préstamo', ['debt_consolidation','credit_card','home_improvement','other'])
    num_cuotas = st.radio('Número Cuotas', ['36 months','60 months'])
    antigüedad_empleo = st.selectbox('Antigúedad en el empleo', ['< 1 year','1 years','2 year','3 years','4 years','5 years','6 years','7 years','8 years','9 years','10+ years'
])
    ingresos = st.slider('Ingresos anuales', 20000, 300000)
    
#DATOS CONOCIDOS (fijadas como datos estaticos por simplicidad)
ingresos_verificados = 'Verified'
rating = 'B'
dti = 28
num_lineas_credito = 3
porc_uso_revolving = 50
tipo_interes = 7.26
imp_cuota = 500
num_derogatorios = 0
vivienda = 'MORTGAGE'



# In[4]:


#MAIN
st.title('EDEVICES RISK SCORE ANALYZER')


#CALCULAR

#Crear el registro
registro = pd.DataFrame({'ingresos_verificados':ingresos_verificados,
                         'vivienda':vivienda,
                         'finalidad':finalidad,
                         'num_cuotas':num_cuotas,
                         'antigüedad_empleo':antigüedad_empleo,
                         'rating':rating,
                         'ingresos':ingresos,
                         'dti':dti,
                         'num_lineas_credito':num_lineas_credito,
                         'porc_uso_revolving':porc_uso_revolving,
                         'principal':principal,
                         'tipo_interes':tipo_interes,
                         'imp_cuota':imp_cuota,
                         'num_derogatorios':num_derogatorios}
                        ,index=[0])


# In[7]:


#CALCULAR RIESGO
if st.sidebar.button('CALCULAR RIESGO'):
    try:
        #Ejecutar el scoring - CORREGIDO: la función devuelve 5 valores
        EL, kpi_pd, kpi_ead, kpi_lgd, kpi_el = ejecutar_proceso(registro)
        
        # Asegurar que todos los KPIs son enteros nativos de Python
        kpi_pd = int(kpi_pd) if not pd.isna(kpi_pd) else 0
        kpi_ead = int(kpi_ead) if not pd.isna(kpi_ead) else 0
        kpi_lgd = int(kpi_lgd) if not pd.isna(kpi_lgd) else 0
        kpi_el = int(kpi_el) if not pd.isna(kpi_el) else 0
        
        #Velocímetros - Opciones más compactas
        gauge_height = 250  # Altura reducida para los velocímetros
        
        pd_options = {
                "tooltip": {"formatter": "{a} <br/>{b} : {c}%"},
                "series": [
                    {
                        "name": "PD",
                        "type": "gauge",
                        "radius": "80%",  # Reducir el radio
                        "center": ["50%", "60%"],  # Centrar mejor
                        "axisLine": {"lineStyle": {"width": 8}},  # Línea más delgada
                        "progress": {"show": "true", "width": 8},
                        "detail": {
                            "valueAnimation": "true", 
                            "formatter": "{value}%",
                            "fontSize": 16
                        },
                        "data": [{"value": kpi_pd, "name": "PD"}],
                    }
                ],
                "grid": {"height": gauge_height}
            }

        ead_options = {
                "tooltip": {"formatter": "{a} <br/>{b} : {c}%"},
                "series": [
                    {
                        "name": "EAD",
                        "type": "gauge",
                        "radius": "80%",
                        "center": ["50%", "60%"],
                        "axisLine": {"lineStyle": {"width": 8}},
                        "progress": {"show": "true", "width": 8},
                        "detail": {
                            "valueAnimation": "true", 
                            "formatter": "{value}%",
                            "fontSize": 16
                        },
                        "data": [{"value": kpi_ead, "name": "EAD"}],
                    }
                ],
                "grid": {"height": gauge_height}
            }

        lgd_options = {
                "tooltip": {"formatter": "{a} <br/>{b} : {c}%"},
                "series": [
                    {
                        "name": "LGD",
                        "type": "gauge",
                        "radius": "80%",
                        "center": ["50%", "60%"],
                        "axisLine": {"lineStyle": {"width": 8}},
                        "progress": {"show": "true", "width": 8},
                        "detail": {
                            "valueAnimation": "true", 
                            "formatter": "{value}%",
                            "fontSize": 16
                        },
                        "data": [{"value": kpi_lgd, "name": "LGD"}],
                    }
                ],
                "grid": {"height": gauge_height}
            }
        
        # Layout compacto - Velocímetros en la parte superior
        st.markdown("### 📊 Métricas de Riesgo")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("**PD (%)**")
            st_echarts(options=pd_options, height=f"{gauge_height}px", key="pd_gauge")
        with col2:
            st.markdown("**EAD (%)**")
            st_echarts(options=ead_options, height=f"{gauge_height}px", key="ead_gauge")
        with col3:
            st.markdown("**LGD (%)**")
            st_echarts(options=lgd_options, height=f"{gauge_height}px", key="lgd_gauge")

        # Resultados en la parte inferior - Layout horizontal más compacto
        st.markdown("---")  # Línea separadora
        st.markdown("### 💰 Resultados del Análisis")
        
        col1, col2 = st.columns([1, 1])
        with col1:
            st.metric(
                label="💸 PÉRDIDA ESPERADA (€)", 
                value=f"{kpi_el:,}",
                help="Pérdida esperada calculada como PD × EAD × LGD × Principal"
            )
        with col2:
            st.metric(
                label="💼 COMISIÓN RECOMENDADA (€)", 
                value=f"{kpi_el * 3:,}",
                help="Comisión sugerida para cubrir el riesgo (3x pérdida esperada)"
            )
            
    except Exception as e:
        st.error(f"Error al calcular el riesgo: {str(e)}")
        st.write("Por favor, verifica que los archivos pickle estén disponibles y que los datos sean correctos.")

else:
    # Mensaje inicial más compacto
    st.info('📋 **Instrucciones:** Define los parámetros del préstamo en la barra lateral y haz click en "CALCULAR RIESGO"')
    
    # Mostrar solo la pérdida esperada estimada con parámetros por defecto
    st.markdown("### 💰 Estimación Inicial")
    st.metric(
        label="💸 PÉRDIDA ESPERADA ESTIMADA (€)", 
        value="Pendiente de cálculo",
        help="Se calculará cuando pulses 'CALCULAR RIESGO' con los parámetros seleccionados"
    )


# In[ ]:




