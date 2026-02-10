"""Simulación de una biorrefinería lignocelulósica con BioSTEAM.
"""
# Modelo simplificado de una biorreinfinería que procesa residuos de banana y cacao
# Librería para la simulación: BioSTEAM (https://biosteam.readthedocs.io/)
# Autor: Diego Fernando Hinojosa Zambrano
# Correo: diefer9603@gmail.com
# Celular: +57 311 619 9834

import biosteam as bst
from biosteam import units, main_flowsheet
import matplotlib.pyplot as plt
import numpy as np
import graphviz as gv
import pandas as pd

# ========== 1. CONFIGURACIÓN TERMODINÁMICA ==========
# Definir componentes personalizados (no estándares)
# Propiedades de tutoriales BioSTEAM y literatura típica
bst.Chemical(
    'Cellulose',
    formula='C6H10O5',   # Fórmula repetida
    Hf=-975708.8,        # J/mol (calor de formación)
    Cp=1.364,            # kJ/kg·K (capacidad calorífica)
    rho=1540,            # kg/m³ (densidad)
    phase='s',           # Sólido
    default=True,        # Usa defaults para otras props (ej. viscosidad como agua)
    search_db=False      # No buscar en db estándar
)

bst.Chemical(
    'Hemicellulose',
    formula='C5H8O4',    # Fórmula repetida (xilano típico)
    Hf=-761600,          # J/mol aproximado
    Cp=1.364,            # Similar a celulosa
    rho=1540,
    phase='s',
    default=True,
    search_db=False
)

bst.Chemical(
    'Lignin',
    formula='C9H10O2',   # Fórmula simplificada (unidad típica)
    Hf=-487000,          # J/mol aproximado
    Cp=1.4,              # kJ/kg·K aproximado
    rho=1400,            # kg/m³
    phase='s',
    default=True,
    search_db=False
)

bst.Chemical(
    'Solids',
    formula='SiO2',      # Ej. inorgánicos como sílice, ajusta si es ash
    Hf=0,                # Neutro para simulación simple
    Cp=0.8,              # Aproximado
    rho=2000,
    phase='s',
    default=True,
    search_db=False
)

bst.Chemical(
    'Enzyme',
    formula='C6H12O6',   # Simplificado como proteína/glucosa-like, ajusta
    Hf=-1000000,         # Aproximado
    Cp=1.5,
    rho=1200,
    phase='l',           # Líquido en solución
    default=True,
    search_db=False
)

# Lista de componentes (estándares + customs)
componentes = [
    'Water', 'Ethanol', 'Glucose', 'Xylose', 'AceticAcid',
    'Furfural', 'HMF', 'Cellulose', 'Hemicellulose', 'Lignin',
    'CO2', 'O2', 'N2', 'CH4', 'Enzyme'
]

# Set thermo sin db específica para usar los definidos
bst.settings.set_thermo(componentes)  # Quita db='BioSTEAM'

# ========== 2. DEFINIR MATERIAS PRIMAS ==========
Banana = bst.Stream(
    name='Banana',
    Water=0.10,          # 10% humedad
    Cellulose=0.35,      # 35% celulosa
    Hemicellulose=0.25,  # 25% hemicelulosa
    Lignin=0.20,         # 20% lignina
    Solids=0.10,         # 10% sólidos inorgánicos
    total_flow=10000,    # kg/h
    T=25 + 273.15        # 25°C en Kelvin
)

agua = bst.Stream(name='Agua_Pretratamiento', Water=8000, T=121+273.15)  # 121°C
acido = bst.Stream(name='Acido_Diluido', Water=1990, AceticAcid=10)     # 0.5% ácido

# ========== 3. CONSTRUIR EL DIAGRAMA DE FLUJO ==========
main_flowsheet.clear()  # Limpiar diagrama previo

# Pretratamiento ácido (despolimeriza hemicelulosa)
R1 = units.MixTank('R1', ins=[Banana, agua, acido])
R1.T = 160 + 273.15  # 160°C
R1.tau = 30          # 30 minutos residencia

# Separación sólido-líquido post-pretratamiento
S1 = units.SolidCentrifuge('S1', ins=R1-0, split={
    'Cellulose': 0.88,
    'Hemicellulose': 0.15,  # La mayoría se hidrolizó
    'Lignin': 0.85,
    'AceticAcid': 0.05,
    'Water': 0.40
})

# Hidrólisis enzimática (celulosa → glucosa)
enzima = bst.Stream('Enzima_Celulasa', Enzyme=10, Water=990)
R2 = units.EnzymeTreatment('R2', ins=[S1-0, enzima], T=50+273.15, tau=48)

# Separación final (lignina vs azúcares)
S2 = units.FilterPress('S2', ins=R2-0, split={
    'Lignin': 0.97,
    'Solids': 0.99,
    'Glucose': 0.02,
    'Water': 0.10
})

# ========== 4. SIMULAR Y MOSTRAR RESULTADOS ==========
sistema = bst.System(
    'Biorrefineria_Banana',
    streams=[Banana, agua, acido, enzima],
    units=[R1, S1, R2, S2]
)
sistema.simulate()

print("=" * 60)
print("BIORREFINERÍA LIGNOCELULÓSICA - RESULTADOS")
print("=" * 60)

# Mostrar composición de corrientes clave
corrientes_importantes = {
    "1. Entrada Banana": Banana,
    "2. Licor Pretratamiento (C5)": S1.outs[1],
    "3. Hidrolizado (C6)": R2.outs[0],
    "4. Lignina (Sólidos)": S2.outs[1]
}

for nombre, corriente in corrientes_importantes.items():
    print(f"\n{nombre}:")
    print(f"  Flujo másico: {corriente.F_mass:.1f} kg/h")
    if 'Glucose' in corriente.imass:
        print(f"  Glucosa: {corriente.imass['Glucose']:.1f} kg/h")
    if 'Xylose' in corriente.imass:
        print(f"  Xilosa: {corriente.imass['Xylose']:.1f} kg/h")
    if 'Lignin' in corriente.imass:
        print(f"  Lignina: {corriente.imass['Lignin']:.1f} kg/h")

# ========== 5. GENERAR DIAGRAMA (OPCIONAL) ==========
try:
    diagrama = sistema.diagram()
    diagrama.save('biorrefineria_esquema.png', dpi=300)
    print("\n✓ Diagrama guardado como 'biorrefineria_esquema.png'")
except Exception as e:
    print(f"\n⚠ Diagrama no generado (Graphviz no instalado): {e}")

print("\n✅ Simulación completada. Revisa resultados arriba.")