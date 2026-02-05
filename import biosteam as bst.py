import biosteam as bst
import numpy as np
import matplotlib.pyplot as plt
from biosteam import units, System
from biosteam import main_flowsheet as FSB
import graphviz as gv

# Codigo para crear un proceso simple de biotecnologia usando BioSTEAM

# Entradas
sugar_solution = bst.Stream('sugar_solution', flow=1000, units='kg/hr', composition={'glucose': 0.5, 'water': 0.5})
enzyme = bst.Stream('enzyme', flow=100, units='kg/hr', composition={'enzyme': 1.0})
Biomass = bst.Stream('Biomass', flow=500, units='kg/hr', composition={'biomass': 1.0})  
FSB.add_flows([sugar_solution, enzyme, Biomass])
# Unidades de proceso
fermenter = units.Fermenter('fermenter', ins=[sugar_solution, enzyme], outs=['fermented_broth'], tau=10)
separator = units.SolidLiquidSeparator('separator', ins=fermenter.outs[0], outs=['liquid_product', 'solid_waste'], split=0.9)
FSB.add_units([fermenter, separator])       
# Configurar y simular el sistema
system = System('biotech_process', path=(fermenter, separator))     
system.simulate()   
  
                                              
                                                                    