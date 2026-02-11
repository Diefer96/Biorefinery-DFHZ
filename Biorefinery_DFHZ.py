"""Simulación de una biorrefinería lignocelulósica con BioSTEAM.
"""
# Modelo simplificado de una biorreinfinería que procesa residuos de banana y cacao
# Librería para la simulación: BioSTEAM (https://biosteam.readthedocs.io/)
# Autor: Diego Fernando Hinojosa Zambrano
# Correo: diefer9603@gmail.com
# Celular: +57 311 619 9834

# Ejemplo completo: Simulación de biorefinería de etanol de caña de azúcar con BioSTEAM

import biosteam as bst
from biosteam import units
import numpy as np

# Ignorar warnings y resetear preferencias locales de BioSTEAM
bst.nbtutorial()

# Definir químicos usando la base de datos de BioSTEAM
bst.settings.set_thermo(
    ['Water', 'Ethanol', 'Octane', 'Glucose', 'Sucrose', 'H3PO4', 'P4O10', 'CO2',
     'O2', 'N2', 'CH4', 'Cellulose', 'Hemicellulose', 'Lignin', 'Flocculant',
     'Solids', 'DryYeast', 'CaO', 'Ash'],
    db='BioSTEAM'  # Importante: Usa esta DB para evitar errores en propiedades críticas
)

# Configuraciones del proceso
bst.settings.CEPCI = 567  # CEPCI: 2013
bst.settings.electricity_price = 0.065  # USD/kWh

# Configuración de utilidades de vapor
steam_utility = bst.settings.get_agent('low_pressure_steam')
bst.settings.heating_agents = [steam_utility]
steam_utility.heat_transfer_efficiency = 0.9
steam_utility.T = 529.2  # K
steam_utility.P = 44e5  # Pa
steam_utility.regeneration_price = 0.0

# Configuración de utilidades de enfriamiento
bst.settings.get_agent('cooling_water').regeneration_price = 0
bst.settings.get_agent('chilled_water').heat_transfer_price = 0

# Precios de materiales crudos (USD/kg)
price = {
    'Sugar cane': 0.03455,  # 70% humedad
    'Water': 0.000353,
    'HCl': 0.205,
    'Lime': 0.077,
    'H3PO4': 0,
    'NaOH': 0.41,
    'Protease': 0.5,
    'Polymer': 0,
    'Steam': 0.017,
    'Ethanol': 0.789,
    'Waste': -0.33,
    'Gasoline': 0.756  # 2 USD/gal
}

# Establecer flowsheet
bst.main_flowsheet.set_flowsheet('sugarcane_ethanol')

# Definir grupos químicos
chemicals = bst.settings.chemicals
chemicals.define_group(
    name='Fiber',
    IDs=['Cellulose', 'Hemicellulose', 'Lignin'],
    composition=[0.4704, 0.2775, 0.2520],
    wt=True
)
chemicals.define_group(
    name='Sugar',
    IDs=['Sucrose', 'Glucose']
)

# Definir corrientes (streams)
sugarcane = bst.Stream(
    'sugarcane',
    Water=0.7,
    Glucose=0.01208,
    Sucrose=0.1369,
    Ash=0.006,
    Fiber=0.13,
    Solids=0.015,
    total_flow=370396,
    units='kg/hr',
    price=price['Sugar cane']
)

enzyme = bst.Stream(
    'enzyme',
    Cellulose=100,
    Water=900,
    units='kg/hr',
    price=price['Protease']
)

imbibition_water = bst.Stream(
    'imbibition_water',
    Water=87023.35,
    units='kg/hr',
    T=338.15
)

H3PO4 = bst.Stream(
    'H3PO4',
    H3PO4=74.23,
    Water=13.10,
    units='kg/hr',
    price=price['H3PO4']
)

lime = bst.Stream(
    'lime',
    CaO=333.00,
    Water=2200.00,
    units='kg/hr',
    price=price['Lime']
)

polymer = bst.Stream(
    'polymer',
    Flocculant=0.83,
    units='kg/hr',
    price=price['Polymer']
)

rvf_wash_water = bst.Stream(
    'rvf_wash_water',
    Water=16770,
    units='kg/hr',
    T=363.15
)

# Unidades de operación: Manejo de feedstock y extracción de jugo
U101 = units.ConveyingBelt('U101', ins=sugarcane)
U102 = units.MagneticSeparator('U102', ins=U101.outs[0])
U103 = units.Shredder('U103', ins=U102.outs[0])

T201 = units.EnzymeTreatment('T201', ins=(U103.outs[0], enzyme), T=323.15)

imbibition_water_recycle = bst.Stream('')
U201 = units.CrushingMill('U201', ins=(T201.outs[0], imbibition_water_recycle),
                          split=dict(Ash=0.92, Fiber=0.92, Sugar=0.04, Solids=1),
                          moisture_content=0.5)

U202 = units.ConveyingBelt('U202', ins=U201.outs[0], outs='Bagasse')

S201 = units.VibratingScreen('S201', ins=U201.outs[1],
                             split=dict(Ash=0.35, Fiber=0.35, Sugar=0.88, Water=0.88, Solids=0))

M201 = units.Mixer('M201', ins=(S201.outs[1], imbibition_water), outs=imbibition_water_recycle)

T202 = units.StorageTank('T202', ins=S201.outs[0], tau=4, vessel_material='Carbon steel')

H201 = units.HXutility('H201', ins=T202.outs[0], T=343.15)

T203 = units.MixTank('T203', ins=(H201.outs[0], H3PO4))

P201 = units.Pump('P201', ins=T203.outs[0])

T204 = units.MixTank('T204', ins=(P201.outs[0], lime), tau=0.10)

T205 = units.MixTank('T205', ins=T204.outs[0], tau=0.10)
P202 = units.Pump('P202', ins=T205.outs[0])

RVF_recycle = bst.Stream('')
M202 = units.Mixer('M202', ins=(P202.outs[0], RVF_recycle))

H202 = units.HXutility('H202', ins=M202.outs[0], T=372.15)

T206 = units.MixTank('T206', ins=(H202.outs[0], polymer))
T206.tau = 0.10

C201 = units.Clarifier('C201', ins=T206.outs[0],
                       split=dict(Ash=0, CaO=0, Fiber=0, Flocculant=0.522,
                                  Sugar=0.522, H3PO4=0.522, Water=0.522))

C202 = units.RVF('C202', ins=(C201.outs[1], rvf_wash_water),
                 outs=('filter_cake', ''),
                 moisture_content=0.80,
                 split=dict(Ash=0.85, CaO=0.85, Fiber=0.85, Sugar=0.01))
P203 = units.Pump('P203', ins=C202.outs[1], outs=RVF_recycle)

S202 = units.VibratingScreen('S202', ins=C201.outs[0],
                             outs=('', 'fiber_fines'),
                             split=dict(Ash=1.0, CaO=1.0, Fiber=1.0,
                                        Flocculant=0.0, Sugar=0.998,
                                        H3PO4=1.0, Water=0.998))
S202.mesh_opening = 2

# Especificaciones adicionales
@U103.add_specification(run=True)
def correct_flows():
    feedstock = U101.ins[0]
    F_mass = feedstock.F_mass
    enzyme.imass['Cellulose', 'Water'] = 0.003 * F_mass * np.array([0.1, 0.9])
    lime.imass['CaO', 'Water'] = 0.001 * F_mass * np.array([0.046, 0.954])
    H3PO4.imass['H3PO4', 'Water'] = 0.00025 * F_mass
    imbibition_water.imass['Water'] = 0.25 * F_mass

@P202.add_specification(run=True)
def correct_wash_water():
    solids = P202.ins[0].imol['Ash', 'CaO', 'Fiber'].sum()
    rvf_wash_water.imol['Water'] = 0.0574 * solids

# Corrientes para producción de etanol
stripping_water = bst.Stream('stripping_water', Water=5000, units='kg/hr')
denaturant = bst.Stream('denaturant', Octane=230.69, units='kg/hr', price=price['Gasoline'])
yeast = bst.Stream('yeast', Water=24700, DryYeast=10300, units='kg/hr')
ethanol = bst.Stream('ethanol', price=price['Ethanol'])

# Unidades para producción de etanol
S301 = units.Splitter('S301', ins=S202.outs[0], split=0.10)
F301 = units.MultiEffectEvaporator('F301', ins=S301.outs[1],
                                   P=(101325, 73581, 50892, 32777),
                                   V_definition='First-effect',
                                   V=0.1)
P306 = units.Pump('P306', ins=F301.outs[0])

M301 = units.Mixer('M301', ins=(P306.outs[0], S301.outs[0]))
F301.target_sugar_concentration = 0.23

@F301.add_bounded_numerical_specification(x0=0, x1=1, xtol=1e-5, ytol=1e-2)
def sugar_concentration_at_fraction_evaporated(V):
    F301.V = V
    F301.run_until(M301, inclusive=True)
    sugar_concentration = M301.outs[0].get_mass_fraction('Sugar')
    return F301.target_sugar_concentration - sugar_concentration

H301 = units.HXutility('H301', ins=M301.outs[0], T=295.15)

T305 = units.MixTank('T305', ins=yeast)
T305.tau = 0.1

R301 = units.Fermentation('R301', ins=(H301.outs[0], T305.outs[0]), outs=('CO2', ''), tau=9,
                          efficiency=0.90, N=4)
R301.cell_growth_reaction.X = 0.0
T301 = units.StorageTank('T301', ins=R301.outs[1], tau=4, vessel_material='Carbon steel')
T301.line = 'Beer tank'

D301 = units.VentScrubber('D301', ins=(stripping_water, R301.outs[0]),
                          outs=('vent', ''),
                          gas=('CO2',))

C301 = units.SolidsCentrifuge('C301', ins=T301.outs[0], outs=('recycle_yeast', ''),
                              moisture_content=0.5,
                              split=(1, 0.99999, 0.99),
                              order=('Ethanol', 'Glucose', 'DryYeast'),
                              solids=('DryYeast',))
C301.split[:] = 1. - C301.split

M302 = units.Mixer('M302', ins=(C301.outs[1], D301.outs[1]))
P301 = units.Pump('P301', ins=M302.outs[0])

bottoms_product = bst.Stream('')
H302 = units.HXprocess('H302', ins=(P301.outs[0], bottoms_product), U=1.28)

D302 = units.BinaryDistillation(
    'D302', ins=H302.outs[0], P=2.1 * 101325,
    Lr=0.99993, Hr=0.8735,
    LHK=('Ethanol', 'Water'),
    k=1.1,
    Rmin=0.001
)
D302.tray_material = 'Stainless steel 304'
D302.vessel_material = 'Stainless steel 304'
D302.reboiler.U = 1.85
P302 = units.Pump('P302', ins=D302.outs[1], outs=bottoms_product)

molecular_sieve_recycle = bst.Stream('')
M303 = units.Mixer('M303', ins=(D302.outs[0], molecular_sieve_recycle))

D303 = units.BinaryDistillation(
    'D303', ins=M303.outs[0],
    P=10 * 101325,
    y_top=0.80805, x_bot=3.91e-06,
    k=1.15,
    LHK=('Ethanol', 'Water'),
    tray_material='Stainless steel 304',
    vessel_material='Stainless steel 304',
    is_divided=True
)
D303.reboiler.U = 1.85
P303 = units.Pump('P303', ins=D303.outs[1])

H303 = units.HXutility('H303', ins=D303.outs[0], T=115 + 273.15, V=1, heat_only=True)

U301 = units.MolecularSieve('U301', ins=H303.outs[0], outs=(molecular_sieve_recycle, ''),
                            split=dict(Ethanol=0.1621, Water=0.925))

H304 = units.HXutility('H304', ins=U301.outs[1], V=0, T=340.)
T302 = units.StorageTank('T302', ins=H304.outs[0], tau=7*24,
                         vessel_type='Floating roof',
                         vessel_material='Carbon steel')
P304 = units.Pump('P304', ins=T302.outs[0])

T303 = units.StorageTank('T303', ins=denaturant, tau=7*24,
                         vessel_type='Floating roof',
                         vessel_material='Carbon steel')
P305 = units.Pump('P305', ins=T303.outs[0])

T304 = units.MixTank('T304', ins=(P305.outs[0], P304.outs[0]), outs=ethanol)
T304.tau = 0.10

M305 = units.Mixer('M305', ins=(P303.outs[0], F301.outs[1]), outs='wastewater')

# Crear el sistema completo
system = bst.System('sugarcane_sys', path=bst.main_flowsheet.to_objects())

# Simular el sistema
system.simulate()

# Análisis tecnoeconómico básico (TEA)
tea = bst.TEA(system=system,
              IRR=0.15,
              duration=30,
              income_tax=0.21,
              operating_days=200,
              lang_factor=3,
              construction_schedule=(8, 12, 10),
              WC_over_FCI=0.05,
              labor_cost=2.5e6,
              fringe_benefits=0.4,
              property_tax=0.001,
              property_insurance=0.005,
              maintenance=0.01,
              administration=0.005)

# Imprimir resultados clave
print('\nResultados de la simulación:')
print(system)
print('\nCosto mínimo de venta de etanol (MESP):', tea.solve_price(ethanol), 'USD/kg')
print('Costo de producción total:', tea.production_cost / 1e6, 'millones USD/año')
print('Inversión de capital fija:', tea.FCI / 1e6, 'millones USD')

# Opcional: Diagrama del flowsheet
system.diagram(kind='cluster')