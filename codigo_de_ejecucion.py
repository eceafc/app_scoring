#!/usr/bin/env python
# coding: utf-8

# ## CODIGO DE EJECUCION

# *NOTA: Para poder usar este código de ejecución hay que lanzarlo desde exactamente el mismo entorno en el que fue creado.*
# 
# *Se puede instalar ese entorno en la nueva máquina usando el environment.yml que creamos en el set up del proyecto*
# 
# *Copiar el proyecto1.yml al directorio y en el terminal o anaconda prompt ejecutar:*
# 
# conda env create --file riesgos.yml --name riesgos

# In[12]:


#1.LIBRERIAS
import numpy as np
import pandas as pd
import pickle

from sklearn.preprocessing import OrdinalEncoder
from sklearn.preprocessing import OneHotEncoder
from sklearn.preprocessing import Binarizer
from sklearn.preprocessing import MinMaxScaler

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingRegressor

from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer
from sklearn.compose import make_column_transformer
from sklearn.pipeline import make_pipeline


#3.FUNCIONES DE SOPORTE
def calidad_datos(temp):
    temp['antigüedad_empleo'] = temp['antigüedad_empleo'].fillna('desconocido')
    for column in temp.select_dtypes('number').columns:
        temp[column] = temp[column].fillna(0)
    return temp

def creacion_variables(df):
    temp = df.copy()
    temp.vivienda = temp.vivienda.replace(['ANY','NONE','OTHER'],'MORTGAGE')
    temp.finalidad = temp.finalidad.replace(['wedding','educational','renewable_energy'],'otros')
    return(temp)

def ejecutar_proceso(df):

    # Columnas según tu entrenamiento
    var_ohe = ['ingresos_verificados', 'vivienda', 'finalidad', 'num_cuotas']
    var_oe = ['antigüedad_empleo', 'rating']

    #4.CALIDAD Y CREACION DE VARIABLES
    
    x_pd = creacion_variables(calidad_datos(df.copy()))
    x_ead = creacion_variables(calidad_datos(df.copy()))
    x_lgd = creacion_variables(calidad_datos(df.copy()))

    # Asegurar que las categóricas tengan formato str
    for col in var_ohe + var_oe:
        if col in x_pd.columns:
            x_pd[col] = x_pd[col].astype(str)
            x_ead[col] = x_ead[col].astype(str)
            x_lgd[col] = x_lgd[col].astype(str)
            
    #5.CARGA PIPES DE EJECUCION
    try:
        with open("pipe_ejecucion_pd.pickle", mode='rb') as file:
           pipe_ejecucion_pd = pickle.load(file)

        with open("pipe_ejecucion_ead.pickle", mode='rb') as file:
           pipe_ejecucion_ead = pickle.load(file)

        with open("pipe_ejecucion_lgd.pickle", mode='rb') as file:
           pipe_ejecucion_lgd = pickle.load(file)
    except FileNotFoundError as e:
        raise Exception(f"No se pudo encontrar el archivo pickle: {e}")

    #6.EJECUCION
    try:
        scoring_pd = pipe_ejecucion_pd.predict_proba(x_pd)[:, 1]
        ead = pipe_ejecucion_ead.predict(x_ead)
        lgd = pipe_ejecucion_lgd.predict(x_lgd)
    except Exception as e:
        raise Exception(f"Error en la predicción: {e}")

    #7.RESULTADO
    principal = x_pd['principal'].iloc[0]  # Tomar el primer valor
    EL = pd.DataFrame({'principal': [principal],
                       'pd': [scoring_pd[0]],
                       'ead': [ead[0]],
                       'lgd': [lgd[0]]})
 
    EL['perdida_esperada'] = (EL['pd'] * EL['principal'] * EL['ead'] * EL['lgd']).round(2)

    # Función segura para convertir a int
    def safe_int(value):
        if pd.isna(value):
            return 0
        try:
            return int(float(value))
        except (ValueError, TypeError):
            return 0

    # Calcular KPIs asegurando tipos nativos Python
    kpi_pd  = safe_int(EL['pd'].iloc[0] * 100)
    kpi_ead = safe_int(EL['ead'].iloc[0] * 100)
    kpi_lgd = safe_int(EL['lgd'].iloc[0] * 100)
    kpi_el  = safe_int(EL['principal'].iloc[0] * EL['pd'].iloc[0] * EL['ead'].iloc[0] * EL['lgd'].iloc[0])

    return EL, kpi_pd, kpi_ead, kpi_lgd, kpi_el

    return EL, kpi_pd, kpi_ead, kpi_lgd, kpi_el


# In[ ]:




