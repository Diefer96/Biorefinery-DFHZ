# Modelo simplificado de una biorreinfinería que procesa residuos de banana y cacao
# Librería para la simulación: BioSTEAM (https://biosteam.readthedocs.io/)
# Autor: Diego Fernando Hinojosa Zambrano
# Correo: diefer9603@gmail.com
# Celular: +57 311 619 9834
import biosteam as bst
from biosteam import units
from biosteam import settings
from biosteam import main_flowsheet
import biorefineries as bf 
import thermosteam as tmo
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

bst.preferences.update(flow='kg/hr', T='degC', P='bar')

print(f"BioSTEAM versión: {bst.__version__}") 
class Compuesto:
    pass  # En Python 3, los paréntesis son opcionales

# se crea la instancia
d = Compuesto()

# Ahora sí puedes asignar atributos
d.water = tmo.Chemical('Water')
d.Glucose = tmo.Chemical('Glucose')
d.Ethanol = tmo.Chemical('Ethanol')
d.Xylose = tmo.Chemical('Xylose')
d.AceticAcid = tmo.Chemical('AceticAcid')



bst.nbtutorial() # Light-mode html diagrams and filter warnings
settings.set_thermo(['Water', 'Methanol'])
feed1 = bst.Stream(Water=50, Methanol=20)
feed1.price = 0.15 # USD/kg  # Valores de costo de la alimentación de feed1
settings.CEPCI = 815 # CEPCI para el año 2025 valor estimado de IA
settings.electricity_price = 0.12 # USD/kWh  # Precio de la electricidad (Consultarlo para el año 2025)
cooling_water = settings.get_cooling_agent('cooling_water')
#cooling_water.show() # A UtilityAgent
chilled_water = settings.get_cooling_agent('chilled_water')
#chilled_water.show() # A UtilityAgent
# se crea una unidad de flash para separar el agua del metanol

F1 = bst.Flash('F1', ins=feed1, V=0.1, P=101325)
F1.show()