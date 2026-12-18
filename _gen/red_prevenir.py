#!/usr/bin/env python3
"""Bloque «En la red · prevenir.si»: enlaces a prevenir.si desde webs de la red con temas cercanos.

Uso: python3 red_prevenir.py <sitio> <carpeta_de_la_web>
Inserta (o actualiza) el bloque antes de </main> en las páginas configuradas para ese sitio.
Es idempotente: el bloque va entre <!-- prevenir.si:inicio --> y <!-- prevenir.si:fin -->.
"""
import os, re, sys

P = 'https://prevenir.si'

# Páginas de prevenir.si: clave -> (ruta ES, título ES, nota ES, ruta EN, título EN, nota EN)
PV = {
 'rcmed':  ('/seguros/responsabilidad-civil-medica/', 'Responsabilidad civil sanitaria', 'Qué cubre el seguro de RC de médicos, enfermeras y otros profesionales.',
            '/en/insurance/medical-malpractice-insurance/', 'Medical malpractice insurance', 'What liability cover for doctors, nurses and other clinicians includes.'),
 'dep':    ('/seguros/dependencia/', 'Seguro de dependencia', 'Cómo funciona, qué paga y cómo encaja con las ayudas públicas.',
            '/en/insurance/long-term-care-insurance/', 'Long-term care insurance', 'How it works, what it pays and how it fits with public support.'),
 'caidas': ('/prevencion/caidas-y-accidentes-en-casa/', 'Caídas y accidentes en casa', 'Prevención práctica para mayores y familias, y qué seguros entran en juego.',
            '/en/prevention/falls-and-home-accidents/', 'Falls and home accidents', 'Practical prevention for older people and families, and which policies apply.'),
 'salud':  ('/seguros/salud/', 'Seguro de salud', 'Cuadro médico, copagos, carencias y letra pequeña, sin rodeos.',
            '/en/insurance/health-insurance/', 'Health insurance', 'Provider networks, co-payments, waiting periods and the small print.'),
 'olvido': ('/derechos/cuestionario-de-salud-y-olvido-oncologico/', 'Cuestionario de salud y olvido oncológico', 'Qué hay que declarar y cuándo no pueden preguntarte por un cáncer superado.',
            '/en/rights/health-questionnaire-and-right-to-be-forgotten/', 'Health questionnaire and the right to be forgotten', 'What to declare, and when insurers cannot ask about a past cancer.'),
 'preex':  ('/guias/enfermedades-preexistentes/', 'Enfermedades preexistentes', 'Qué son y qué debes declarar al contratar un seguro.',
            '/en/guides/pre-existing-conditions/', 'Pre-existing conditions', 'What they are and what you must declare when you buy a policy.'),
 'incap':  ('/seguros/incapacidad-permanente/', 'Seguro de incapacidad permanente', 'Qué grados cubre y en qué se diferencia de la pensión pública.',
            '/en/insurance/permanent-disability-insurance/', 'Permanent disability insurance', 'Which degrees it covers and how it differs from the state pension.'),
 'edad':   ('/guias/exclusion-por-edad-seguro-medico/', '¿Pueden excluirme de un seguro médico por mi edad?', 'Límites de edad, renovaciones y subidas de precio.',
            '/en/guides/age-and-health-insurance/', 'Can a health insurer exclude me because of my age?', 'Age limits, renewals and price rises.'),
 'compsal':('/herramientas/comparador-seguros-de-salud/', 'Comparador de seguros de salud', 'Compara dos pólizas punto por punto, sin datos personales.',
            '/en/tools/health-insurance-comparison/', 'Health insurance comparison', 'Compare two policies point by point, with no personal data.'),
 'viaje':  ('/seguros/viaje/', 'Seguro de viaje', 'Asistencia médica fuera de casa, repatriación y tarjeta sanitaria europea.',
            '/en/insurance/travel-insurance/', 'Travel insurance', 'Medical care abroad, repatriation and the European health card.'),
 'jubil':  ('/guias/seguros-para-jubilados/', 'Qué seguros necesita una persona jubilada', 'Los que conviene revisar, mantener o dar de baja al jubilarse.',
            '/en/guides/insurance-for-retirees/', 'What insurance does a retired person need?', 'What to review, keep or cancel when you retire.'),
 'oblig':  ('/seguros/obligatorios/', 'Seguros obligatorios en España', 'Cuáles exige la ley: coche, perros, caza, comunidades y profesiones.',
            None, None, None),
 'reclam': ('/derechos/reclamar-a-la-aseguradora/', 'Cómo reclamar a la aseguradora', 'Servicio de atención al cliente, Banco de España y vía judicial.',
            None, None, None),
 'nopaga': ('/guias/mi-seguro-no-quiere-pagar/', 'Qué hacer si tu seguro no quiere pagar', 'Pasos, plazos y documentos para defender tu siniestro.',
            None, None, None),
 'desist': ('/derechos/desistimiento-y-contratacion-a-distancia/', 'Desistimiento y contratación a distancia', 'Los días que tienes para echarte atrás de un seguro contratado online.',
            None, None, None),
 'defjur': ('/seguros/defensa-juridica/', 'Seguro de defensa jurídica', 'Abogado y procurador pagados: qué cubre y qué límites tiene.',
            None, None, None),
 'cartas': ('/herramientas/modelos-de-carta/', 'Modelos de carta para el seguro', 'Baja, reclamación y queja, listos para rellenar.',
            None, None, None),
 'vida':   ('/seguros/vida/', 'Seguro de vida', 'Capital, beneficiarios, exclusiones y cuándo tiene sentido.',
            '/en/insurance/life-insurance/', 'Life insurance', 'Sum assured, beneficiaries, exclusions and when it makes sense.'),
 'ahorro': ('/seguros/ahorro-y-modalidades-de-vida/', 'Seguros de ahorro y modalidades de vida', 'PIAS, SIALP, unit linked y rentas vitalicias explicados.',
            None, None, None),
 'hipo':   ('/derechos/hipoteca-y-seguros-vinculados/', 'Hipoteca y seguros vinculados', 'Qué seguros puede exigirte el banco y cuáles puedes cambiar.',
            None, None, None),
 'simhip': ('/herramientas/simulador-hipoteca-y-seguros/', 'Simulador de hipoteca con seguros vinculados', 'Calcula si la bonificación del tipo compensa el coste de los seguros.',
            None, None, None),
 'pagos':  ('/seguros/proteccion-de-pagos/', 'Seguro de protección de pagos', 'Qué cubre si no puedes pagar un préstamo por paro o baja.',
            None, None, None),
 'prev':   ('/prevencion/', 'Prevención de riesgos', 'En casa, en la carretera, de viaje y en internet.',
            '/en/prevention/', 'Risk prevention', 'At home, on the road, when travelling and online.'),
 'vial':   ('/prevencion/seguridad-vial/', 'Seguridad vial', 'Qué reduce de verdad los accidentes y qué hacer si ocurre uno.',
            '/en/prevention/road-safety/', 'Road safety', 'What really reduces crashes, and what to do if one happens.'),
 'viajar': ('/prevencion/viajar-seguro/', 'Viajar seguro', 'Salud, documentos y seguro antes de salir.',
            '/en/prevention/safe-travel/', 'Safe travel', 'Health, documents and insurance before you leave.'),
 'derech': ('/derechos/', 'Tus derechos como asegurado', 'Baja, impago, peritaje, plazos y reclamaciones.',
            '/en/rights/', 'Your rights as a policyholder', 'Cancelling, unpaid premiums, loss adjusters, deadlines and complaints.'),
 'necesito':('/herramientas/que-seguros-necesito/', 'Cuestionario: ¿qué seguros necesito?', 'Una orientación en dos minutos según tu situación.',
            None, None, None),
}

# Catalán (Leypedia /ca/): mismas páginas en castellano, con el texto del bloque en catalán.
CA = {
 'oblig':  ('Assegurances obligatòries a Espanya', 'Quines exigeix la llei: cotxe, gossos, caça, comunitats i professions.'),
 'reclam': ('Com reclamar a l’asseguradora', 'Servei d’atenció al client, Banc d’Espanya i via judicial.'),
 'nopaga': ('Què fer si l’assegurança no vol pagar', 'Passos, terminis i documents per defensar el sinistre.'),
 'desist': ('Desistiment i contractació a distància', 'Els dies que tens per fer-te enrere d’una assegurança contractada en línia.'),
 'defjur': ('Assegurança de defensa jurídica', 'Advocat i procurador pagats: què cobreix i quins límits té.'),
 'cartas': ('Models de carta per a l’assegurança', 'Baixa, reclamació i queixa, a punt per omplir.'),
 'derech': ('Els teus drets com a assegurat', 'Baixa, impagament, peritatge, terminis i reclamacions.'),
 'hipo':   ('Hipoteca i assegurances vinculades', 'Quines assegurances et pot exigir el banc i quines pots canviar.'),
}


PV.update({
 'dental': ('/seguros/dental/', 'Seguro dental', 'Qué incluye, franquicias, carencias y si compensa frente a pagar cada tratamiento.',
            '/en/insurance/dental-insurance/', 'Dental insurance', 'What it includes, waiting periods and whether it beats paying per treatment.'),
 'accdep': ('/seguros/accidentes-deportivos/', 'Seguro de accidentes deportivos', 'Federativo, de club o propio: qué cubre cuando te lesionas haciendo deporte.',
            '/en/insurance/sports-accident-insurance/', 'Sports accident insurance', 'Federation, club or personal cover: what pays when you get injured.'),
 'acc':    ('/seguros/accidentes/', 'Seguro de accidentes', 'Fallecimiento, invalidez y gastos médicos por accidente: cómo funciona.',
            '/en/insurance/personal-accident-insurance/', 'Personal accident insurance', 'Death, disability and medical costs after an accident: how it works.'),
 'trafico':('/siniestros/accidente-de-trafico/', 'Qué hacer tras un accidente de tráfico', 'Parte amistoso, lesiones, baremo y plazos para reclamar.',
            '/en/claims/road-accident/', 'What to do after a road accident', 'Accident report, injuries, compensation tables and claim deadlines.'),
 'bici':   ('/seguros/bicicletas-y-movilidad-personal/', 'Seguro de bicicletas y patinetes', 'Responsabilidad civil, robo y accidentes en bici o patinete eléctrico.',
            '/en/insurance/bicycle-and-e-scooter-insurance/', 'Bicycle and e-scooter insurance', 'Liability, theft and accidents on a bike or e-scooter.'),
 'inund':  ('/prevencion/inundaciones-y-temporales/', 'Inundaciones, DANA y temporales', 'Cómo prepararse en casa antes de una alerta y qué hacer durante.',
            '/en/prevention/floods-and-storms/', 'Floods and storms', 'How to prepare at home before an alert and what to do during it.'),
 'siniund':('/siniestros/inundacion-y-temporal/', 'Si tu casa se inunda', 'Pasos tras una inundación o un temporal y cómo reclamar los daños.',
            '/en/claims/floods-and-storms/', 'If your home floods', 'Steps after a flood or storm and how to claim for the damage.'),
 'consorcio':('/derechos/consorcio-de-compensacion-de-seguros/', 'Consorcio de Compensación de Seguros', 'Quién paga los daños por DANA, inundación extraordinaria o terremoto.',
            '/en/rights/insurance-compensation-consortium/', 'Spain’s Insurance Compensation Consortium', 'Who pays for damage from extraordinary floods, storms or earthquakes.'),
 'robos':  ('/prevencion/robos-en-casa/', 'Cómo evitar robos en casa', 'Puertas, ventanas, vacaciones y qué hacer si te roban.',
            '/en/prevention/preventing-burglary/', 'Preventing burglary', 'Doors, windows, holidays and what to do after a break-in.'),
 'hogar':  ('/seguros/hogar/', 'Seguro de hogar', 'Continente, contenido, responsabilidad civil y daños por agua.',
            '/en/insurance/home-insurance/', 'Home insurance', 'Buildings, contents, liability and water damage.'),
 'alquiler':('/seguros/alquiler-e-impago/', 'Seguro de alquiler e impago', 'Para propietarios e inquilinos: qué cubre y qué no.',
            '/en/insurance/rental-and-rent-guarantee-insurance/', 'Rent guarantee insurance', 'For landlords and tenants: what it covers and what it does not.'),
 'comunidad':('/seguros/comunidad-de-propietarios/', 'Seguro de la comunidad de propietarios', 'Qué cubre el seguro del edificio y qué paga el de cada vecino.',
            '/en/insurance/building-insurance-for-owners-associations/', 'Building insurance for owners’ associations', 'What the building policy covers and what each owner’s policy pays.'),
 'vivtur': ('/seguros/viviendas-turisticas/', 'Seguro para viviendas turísticas', 'Lo que exige la normativa y lo que no cubre un seguro de hogar normal.',
            '/en/insurance/holiday-let-insurance/', 'Holiday let insurance', 'What the rules require and what ordinary home insurance leaves out.'),
 'embarc': ('/seguros/embarcaciones/', 'Seguro de embarcaciones y motos de agua', 'Responsabilidad civil obligatoria, daños propios y amarre.',
            '/en/insurance/boat-and-jet-ski-insurance/', 'Boat and jet ski insurance', 'Compulsory liability, own damage and mooring.'),
 'cancel': ('/seguros/cancelacion-de-viaje/', 'Seguro de cancelación de viaje', 'Qué causas cubre y cuándo conviene contratarlo.',
            '/en/insurance/trip-cancellation-insurance/', 'Trip cancellation insurance', 'Which reasons it covers and when to buy it.'),
})
CA.update({
 'viaje':  ('Assegurança de viatge', 'Assistència mèdica fora de casa, repatriació i targeta sanitària europea.'),
 'viajar': ('Viatjar segur', 'Salut, documents i assegurança abans de sortir.'),
 'cancel': ('Assegurança de cancel·lació de viatge', 'Quines causes cobreix i quan convé contractar-la.'),
 'vial':   ('Seguretat viària', 'Què redueix de debò els accidents i què fer si en passa un.'),
 'bici':   ('Assegurança de bicicletes i patinets', 'Responsabilitat civil, robatori i accidents en bici o patinet elèctric.'),
 'inund':  ('Inundacions, DANA i temporals', 'Com preparar-se a casa abans d’una alerta i què fer durant.'),
 'siniund':('Si la teva casa s’inunda', 'Passos després d’una inundació o un temporal i com reclamar els danys.'),
 'robos':  ('Com evitar robatoris a casa', 'Portes, finestres, vacances i què fer si et roben.'),
 'hogar':  ('Assegurança de la llar', 'Continent, contingut, responsabilitat civil i danys per aigua.'),
 'alquiler':('Assegurança de lloguer i impagament', 'Per a propietaris i llogaters: què cobreix i què no.'),
 'comunidad':('Assegurança de la comunitat de propietaris', 'Què cobreix l’assegurança de l’edifici i què paga la de cada veí.'),
 'vivtur': ('Assegurança per a habitatges turístics', 'El que exigeix la normativa i el que no cobreix una assegurança de llar normal.'),
 'embarc': ('Assegurança d’embarcacions i motos d’aigua', 'Responsabilitat civil obligatòria, danys propis i amarrament.'),
 'acc':    ('Assegurança d’accidents', 'Defunció, invalidesa i despeses mèdiques per accident.'),
})

TXT = {
 'es': ('En la red · prevenir.si', 'Ir a prevenir.si, seguros con las cosas claras →', P + '/'),
 'en': ('Across the network · prevenir.si', 'Visit prevenir.si, insurance made clear →', P + '/en/'),
 'ca': ('A la xarxa · prevenir.si', 'Anar a prevenir.si (en castellà) →', P + '/'),
}

CSS = ('<style>.pvsi{margin:32px 0 12px;padding:22px 24px;border:1px solid color-mix(in srgb,currentColor 16%,transparent);'
       'border-radius:14px;background:color-mix(in srgb,currentColor 3%,transparent);text-align:left}'
       '.pvsi .pvk{font-size:12px;letter-spacing:.08em;text-transform:uppercase;opacity:.7;margin:0 0 6px;font-weight:600}'
       '.pvsi h2{font-size:clamp(20px,2.4vw,26px);line-height:1.25;margin:0 0 6px}'
       '.pvsi .pvi{margin:0 0 14px;opacity:.85;max-width:none}'
       '.pvsi ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px 22px}'
       '.pvsi li{margin:0;padding:0}.pvsi li::before{content:none}'
       '.pvsi li a{font-weight:600;line-height:1.35}.pvsi li span{display:block;font-size:14px;line-height:1.45;opacity:.75;margin-top:2px}'
       '.pvsi .pvc{margin:16px 0 0;font-weight:600}</style>')

# Sitio -> envoltorio (abre, cierra) y páginas: ruta -> (idioma, título, entradilla, [claves])
SITES = {
 'enfermeria.si': {
  'wrap': ('<section class="block"><div class="wrap">', '</div></section>'),
  'pages': {
   'index.html': ('es', 'Seguros y derechos que tocan a los cuidados',
                  'prevenir.si explica los seguros con claridad: la responsabilidad civil de la profesión, la dependencia, las caídas en casa y lo que hay que declarar al contratar.',
                  ['rcmed', 'dep', 'caidas', 'salud', 'preex', 'incap']),
   'cuidados-en-casa/index.html': ('es', 'Cuidar en casa también es prevenir',
                  'Para familias y cuidadores: cómo evitar caídas y accidentes, qué paga un seguro de dependencia y qué hacer si algo sale mal.',
                  ['caidas', 'dep', 'jubil', 'prev']),
   'cronicos/index.html': ('es', 'Enfermedad crónica y seguros',
                  'Qué hay que declarar en el cuestionario de salud, cuándo pueden negarte un seguro y qué derechos tienes.',
                  ['preex', 'olvido', 'salud', 'edad']),
   'etapas-de-la-vida/index.html': ('es', 'Seguros en cada etapa de la vida',
                  'De la infancia a la jubilación: qué seguros conviene revisar y cómo prevenir accidentes en casa.',
                  ['jubil', 'caidas', 'dep', 'vida']),
  }},
 'atencionprimaria.org': {
  'wrap': ('<section><div class="wrap">', '</div></section>'),
  'pages': {
   'index.html': ('es', 'Seguros de salud, explicados sin letra pequeña',
                  'prevenir.si, de la misma red, cuenta con claridad qué cubre un seguro de salud, qué hay que declarar al contratarlo y cómo prevenir accidentes en casa.',
                  ['salud', 'preex', 'edad', 'compsal', 'caidas', 'viaje']),
   'en/index.html': ('en', 'Health insurance, explained without the small print',
                  'prevenir.si, from the same network, explains what health insurance covers, what to declare when you buy it and how to prevent accidents at home.',
                  ['salud', 'preex', 'edad', 'compsal', 'caidas', 'viaje']),
   'derechos/index.html': ('es', 'Tus derechos también como asegurado',
                  'Si además de la sanidad pública tienes un seguro: qué te pueden preguntar, cuándo no pueden excluirte y cómo reclamar.',
                  ['olvido', 'preex', 'edad', 'derech']),
   'en/rights/index.html': ('en', 'Your rights as a policyholder too',
                  'If you also have private insurance: what insurers can ask, when they cannot exclude you and how to complain.',
                  ['olvido', 'preex', 'edad', 'derech']),
   'preparar-la-visita/index.html': ('es', 'Antes de viajar o contratar un seguro',
                  'Lo que conviene saber de tu seguro de salud o de viaje, explicado en prevenir.si.',
                  ['viaje', 'viajar', 'salud', 'compsal']),
   'en/prepare-your-visit/index.html': ('en', 'Before you travel or buy a policy',
                  'What to know about your health or travel insurance, explained on prevenir.si.',
                  ['viaje', 'viajar', 'salud', 'compsal']),
  }},
 'leypedia.com': {
  'wrap': ('<div class="home-block"><div class="wrap">', '</div></div>'),
  'pages': {
   'index.html': ('es', 'Seguros: lo que dice la ley, explicado',
                  'prevenir.si, de la misma red, explica los seguros obligatorios, tus derechos como asegurado y cómo reclamar cuando la aseguradora no paga.',
                  ['oblig', 'reclam', 'nopaga', 'desist', 'defjur', 'cartas']),
   'quejas-y-reclamaciones/index.html': ('es', 'Si la reclamación es contra una aseguradora',
                  'Las quejas ante un seguro tienen su propio camino: servicio de atención al cliente, Banco de España y plazos de pago.',
                  ['reclam', 'nopaga', 'cartas', 'derech']),
   'contratos/index.html': ('es', 'Antes de firmar un seguro',
                  'Un seguro también es un contrato: cómo leer la póliza, cuándo puedes desistir y qué seguros exige la ley.',
                  ['desist', 'oblig', 'hipo', 'defjur']),
   'ca/index.html': ('ca', 'Assegurances: el que diu la llei, explicat',
                  'prevenir.si, de la mateixa xarxa, explica les assegurances obligatòries, els teus drets com a assegurat i com reclamar quan l’asseguradora no paga.',
                  ['oblig', 'reclam', 'nopaga', 'desist', 'defjur', 'cartas']),
   'ca/queixes-i-reclamacions/index.html': ('ca', 'Si la reclamació és contra una asseguradora',
                  'Les queixes davant una assegurança tenen el seu propi camí: servei d’atenció al client, Banc d’Espanya i terminis de pagament.',
                  ['reclam', 'nopaga', 'cartas', 'derech']),
   'ca/contractes/index.html': ('ca', 'Abans de signar una assegurança',
                  'Una assegurança també és un contracte: quan pots desistir, quines exigeix la llei i què passa amb la hipoteca.',
                  ['desist', 'oblig', 'hipo', 'defjur']),
  }},
 'saberparainvertir.com': {
  'wrap': ('<section class="pvsi-wrap"><div class="in">', '</div></section>'),
  'pages': {
   'index.html': ('es', 'Proteger lo que ahorras',
                  'Invertir empieza por no perder: prevenir.si explica con claridad los seguros de vida y ahorro, los vinculados a la hipoteca y cuáles necesitas de verdad.',
                  ['vida', 'ahorro', 'hipo', 'simhip', 'jubil', 'necesito']),
   'jubilacion/index.html': ('es', 'Jubilación y seguros',
                  'Rentas vitalicias, PIAS y SIALP, y los seguros que conviene revisar al jubilarse.',
                  ['ahorro', 'jubil', 'vida', 'dep']),
   'inmobiliaria/index.html': ('es', 'Hipoteca y seguros vinculados',
                  'Antes de firmar: qué seguros puede exigirte el banco y si la bonificación compensa.',
                  ['hipo', 'simhip', 'pagos', 'vida']),
  }},
 'epidemiopedia.com': {
  'wrap': ('<section class="wrap section">', '</section>'),
  'pages': {
   'index.html': ('es', 'De la prevención poblacional a la de cada día',
                  'prevenir.si, de la misma red, lleva la prevención a la vida diaria: caídas en casa, seguridad vial, viajes y los seguros que entran en juego.',
                  ['prev', 'caidas', 'vial', 'viajar', 'viaje', 'salud']),
   'en/index.html': ('en', 'From population prevention to everyday prevention',
                  'prevenir.si, from the same network, brings prevention into daily life: falls at home, road safety, travel and the insurance involved.',
                  ['prev', 'caidas', 'vial', 'viajar', 'viaje', 'salud']),
   'prevencion-y-salud-publica/index.html': ('es', 'Prevención en la vida diaria',
                  'Accidentes en casa, en la carretera y de viaje: guías prácticas de prevención en prevenir.si.',
                  ['prev', 'caidas', 'vial', 'viajar']),
   'en/prevention/index.html': ('en', 'Prevention in everyday life',
                  'Accidents at home, on the road and when travelling: practical prevention guides on prevenir.si.',
                  ['prev', 'caidas', 'vial', 'viajar']),
  }},
 'oncolopedia.com': {
  'wrap': ('<section class="wrap section">', '</section>'),
  'pages': {
   'index.html': ('es', 'Después de un cáncer: seguros y derechos',
                  'prevenir.si, de la misma red, explica qué hay que declarar al contratar un seguro, el derecho al olvido oncológico y qué cubren los seguros de vida, salud e incapacidad.',
                  ['olvido', 'preex', 'vida', 'salud', 'incap', 'dep']),
   'en/index.html': ('en', 'After cancer: insurance and your rights',
                  'prevenir.si, from the same network, explains what to declare when you buy insurance, the right to be forgotten and what life, health and disability cover includes.',
                  ['olvido', 'preex', 'vida', 'salud', 'incap', 'dep']),
   'vivir-con-cancer/index.html': ('es', 'Seguros y derecho al olvido oncológico',
                  'Cuándo no pueden preguntarte por un cáncer superado y qué hacer si te niegan un seguro.',
                  ['olvido', 'preex', 'vida', 'incap']),
   'en/living-with-cancer/index.html': ('en', 'Insurance and the right to be forgotten',
                  'When insurers cannot ask about a past cancer, and what to do if you are refused cover.',
                  ['olvido', 'preex', 'vida', 'incap']),
   'vivir-con-cancer/trabajo-y-derechos/index.html': ('es', 'Seguros tras un cáncer',
                  'El derecho al olvido oncológico explicado desde el lado del seguro.',
                  ['olvido', 'preex', 'vida', 'incap']),
   'en/living-with-cancer/work-and-rights/index.html': ('en', 'Insurance after cancer',
                  'The right to be forgotten, explained from the insurance side.',
                  ['olvido', 'preex', 'vida', 'incap']),
  }},
}


W_SEC = ('<section class="wrap section">', '</section>')
def _med(es_home, en_home, es_sec, en_sec, keys_home, keys_sec, es_sec_path, en_sec_path):
    return {'wrap': W_SEC, 'pages': {
        'index.html': ('es',) + es_home + (keys_home,),
        'en/index.html': ('en',) + en_home + (keys_home,),
        es_sec_path + '/index.html': ('es',) + es_sec + (keys_sec,),
        en_sec_path + '/index.html': ('en',) + en_sec + (keys_sec,),
    }}
SITES.update({
 'oralpedia.org': _med(
   ('Seguro dental: lo que conviene saber', 'prevenir.si, de la misma red, explica qué incluye un seguro dental, sus carencias y franquicias, y cuándo compensa frente a pagar cada tratamiento.'),
   ('Dental insurance: what to know', 'prevenir.si, from the same network, explains what dental insurance includes, its waiting periods and excesses, and when it beats paying per treatment.'),
   ('Antes de pagar un tratamiento dental', 'Implantes, ortodoncia o prótesis: qué cubre un seguro dental y cómo comparar pólizas.'),
   ('Before you pay for dental treatment', 'Implants, braces or dentures: what dental insurance covers and how to compare policies.'),
   ['dental', 'salud', 'compsal', 'preex'], ['dental', 'salud', 'compsal', 'preex'], 'tratamientos', 'en/treatments'),
 'traumatolopedia.com': _med(
   ('Lesiones, accidentes y seguros', 'prevenir.si, de la misma red, explica qué cubren los seguros de accidentes y de deporte, qué hacer tras un accidente de tráfico y cuándo entra la incapacidad permanente.'),
   ('Injuries, accidents and insurance', 'prevenir.si, from the same network, explains what accident and sports cover pays, what to do after a road accident and when permanent disability applies.'),
   ('Si te lesionas haciendo deporte', 'Seguro federativo, de club o propio: qué paga y qué no cuando te lesionas.'),
   ('If you get injured playing sport', 'Federation, club or personal cover: what pays and what does not when you get injured.'),
   ['accdep', 'acc', 'trafico', 'incap', 'bici', 'caidas'], ['accdep', 'acc', 'bici', 'incap'], 'deporte', 'en/sport'),
 'pediatripedia.com': _med(
   ('Niños seguros en casa, en el coche y de viaje', 'prevenir.si, de la misma red, explica cómo prevenir accidentes infantiles en casa y en la carretera, y qué cubren los seguros de salud y de viaje con niños.'),
   ('Keeping children safe at home, in the car and abroad', 'prevenir.si, from the same network, explains how to prevent childhood accidents at home and on the road, and what health and travel insurance cover with children.'),
   ('Prevenir los accidentes infantiles', 'Caídas, quemaduras, intoxicaciones y sillas del coche: prevención práctica en prevenir.si.'),
   ('Preventing childhood accidents', 'Falls, burns, poisoning and car seats: practical prevention on prevenir.si.'),
   ['caidas', 'vial', 'salud', 'viaje', 'acc', 'prev'], ['caidas', 'vial', 'acc', 'prev'], 'urgencias', 'en/emergencies'),
 'gynecolopedia.com': _med(
   ('Embarazo, parto y seguro de salud', 'prevenir.si, de la misma red, explica las carencias del parto en los seguros de salud, qué hay que declarar al contratar y cómo comparar pólizas.'),
   ('Pregnancy, birth and health insurance', 'prevenir.si, from the same network, explains maternity waiting periods in health insurance, what to declare when you buy a policy and how to compare them.'),
   ('El seguro de salud en el embarazo', 'Carencias del parto, cuadro médico y viajes durante el embarazo.'),
   ('Health insurance in pregnancy', 'Maternity waiting periods, provider networks and travelling while pregnant.'),
   ['salud', 'compsal', 'preex', 'viaje'], ['salud', 'compsal', 'preex', 'viaje'], 'obstetricia', 'en/obstetrics'),
 'geneticapedia.com': _med(
   ('Genética y seguros: qué te pueden preguntar', 'prevenir.si, de la misma red, explica el cuestionario de salud, qué hay que declarar al contratar un seguro de vida o de salud y tus derechos como asegurado.'),
   ('Genetics and insurance: what insurers can ask', 'prevenir.si, from the same network, explains the health questionnaire, what to declare for life or health cover and your rights as a policyholder.'),
   ('Tests genéticos y seguros', 'Qué se declara en el cuestionario de salud y qué protege la ley.'),
   ('Genetic tests and insurance', 'What goes on the health questionnaire and what the law protects.'),
   ['olvido', 'preex', 'vida', 'salud'], ['olvido', 'preex', 'vida', 'derech'], 'genetica-y-sociedad', 'en/genetics-and-society'),
 'neurolopedia.com': _med(
   ('Enfermedad neurológica, dependencia y seguros', 'prevenir.si, de la misma red, explica el seguro de dependencia, la incapacidad permanente, qué declarar al contratar y cómo prevenir caídas en casa.'),
   ('Neurological illness, long-term care and insurance', 'prevenir.si, from the same network, explains long-term care and disability cover, what to declare when you buy a policy and how to prevent falls at home.'),
   ('Cuidar el cerebro también es prevenir', 'Caídas, casco en bici o patinete y seguridad vial: prevención práctica en prevenir.si.'),
   ('Brain health is also about prevention', 'Falls, helmets on bikes and e-scooters, and road safety: practical prevention on prevenir.si.'),
   ['dep', 'incap', 'preex', 'caidas'], ['caidas', 'vial', 'bici', 'dep'], 'cuidar-el-cerebro', 'en/brain-health'),
 'cardiolopedia.com': _med(
   ('Corazón y seguros, sin letra pequeña', 'prevenir.si, de la misma red, explica qué declarar tras un infarto o con una enfermedad cardiaca, y qué cubren los seguros de vida, salud e incapacidad.'),
   ('Your heart and insurance, without the small print', 'prevenir.si, from the same network, explains what to declare after a heart attack or with heart disease, and what life, health and disability cover includes.'),
   ('Seguros con una enfermedad cardiaca', 'Qué hay que declarar, cuándo te pueden poner recargos y qué cubren.'),
   ('Insurance with heart disease', 'What to declare, when insurers can load the premium and what is covered.'),
   ['preex', 'vida', 'incap', 'salud', 'viaje'], ['preex', 'vida', 'incap', 'salud'], 'cuidar-el-corazon', 'en/heart-health'),
 'planetpedia.net': {'wrap': ('<section class="wrap">', '</section>'), 'pages': {
   'tierra/atmosfera-y-clima/index.html': ('es', 'Cuando el tiempo se vuelve un riesgo', 'DANA, inundaciones y temporales: cómo prepararse en casa y quién paga los daños, en prevenir.si.', ['inund', 'siniund', 'consorcio', 'hogar']),
   'tierra/atmosfera-y-clima/tormentas-y-huracanes/index.html': ('es', 'Tormentas y temporales en casa', 'Cómo prepararse, qué hacer si tu casa se inunda y quién paga los daños extraordinarios.', ['inund', 'siniund', 'consorcio', 'hogar']),
   'tierra/atmosfera-y-clima/cambio-climatico/index.html': ('es', 'Clima extremo y prevención', 'Más episodios de lluvia torrencial y temporales: cómo preparar tu casa y qué cubre el seguro.', ['inund', 'consorcio', 'hogar', 'siniund']),
   'en/earth/atmosphere-and-climate/index.html': ('en', 'When weather becomes a risk', 'Floods and storms: how to prepare at home and who pays for the damage, on prevenir.si.', ['inund', 'siniund', 'consorcio', 'hogar']),
   'en/earth/atmosphere-and-climate/storms-and-hurricanes/index.html': ('en', 'Storms at home', 'How to prepare, what to do if your home floods and who pays for extraordinary damage.', ['inund', 'siniund', 'consorcio', 'hogar']),
   'en/earth/atmosphere-and-climate/climate-change/index.html': ('en', 'Extreme weather and prevention', 'More torrential rain and storms: how to prepare your home and what insurance covers.', ['inund', 'consorcio', 'hogar', 'siniund']),
 }},
})

def _guide(wrap, pages):
    out = {}
    for (es, ca, en), (t_es, i_es, t_ca, i_ca, t_en, i_en, keys) in pages:
        out[es + '/index.html'] = ('es', t_es, i_es, keys)
        out[ca + '/index.html'] = ('ca', t_ca, i_ca, keys)
        out[en + '/index.html'] = ('en', t_en, i_en, keys)
    return {'wrap': wrap, 'pages': out}

CASA = ('Tu casa, protegida', 'Seguro de hogar, alquiler, comunidad de vecinos y cómo prepararse ante temporales y robos, explicado en prevenir.si.',
        'La teva casa, protegida', 'Assegurança de la llar, lloguer, comunitat de veïns i com preparar-se davant temporals i robatoris, explicat a prevenir.si (en castellà).',
        'Your home, protected', 'Home, rental and building insurance, and how to prepare for storms and burglary, explained on prevenir.si.')
SITES.update({
 'badalona.si': _guide(('<div class="w">', '</div>'), [
   (('informacion-practica', 'ca/informacion-practica', 'en/informacion-practica'), CASA + (['hogar', 'alquiler', 'comunidad', 'inund', 'robos', 'siniund'],)),
   (('puerto-de-badalona', 'ca/puerto-de-badalona', 'en/puerto-de-badalona'),
    ('Navegar con seguro', 'Lo que exige la ley a barcos y motos de agua, y cómo viajar tranquilo, en prevenir.si.',
     'Navegar amb assegurança', 'El que exigeix la llei a vaixells i motos d’aigua, i com viatjar tranquil, a prevenir.si (en castellà).',
     'Sailing insured', 'What the law requires for boats and jet skis, and how to travel with peace of mind, on prevenir.si.',
     ['embarc', 'acc', 'viajar', 'viaje'])),
 ]),
 'gavamar.si': _guide(('<div class="w">', '</div>'), [
   (('informacion-practica', 'ca/informacion-practica', 'en/informacion-practica'), CASA + (['hogar', 'inund', 'robos', 'siniund'],)),
   (('vivir-en-gava-mar', 'ca/vivir-en-gava-mar', 'en/vivir-en-gava-mar'), CASA + (['hogar', 'alquiler', 'comunidad', 'vivtur', 'inund', 'robos'],)),
 ]),
 'vilafranca.si': _guide(('<div class="site-container">', '</div>'), [
   (('vivir-en-vilafranca', 'ca/viure-a-vilafranca', 'en/living-in-vilafranca'), CASA + (['hogar', 'alquiler', 'comunidad', 'robos', 'inund'],)),
   (('planifica-tu-visita', 'ca/planifica-la-visita', 'en/plan-your-visit'),
    ('Antes de viajar', 'Seguro de viaje y de cancelación, y consejos para moverte seguro, en prevenir.si.',
     'Abans de viatjar', 'Assegurança de viatge i de cancel·lació, i consells per moure’t segur, a prevenir.si (en castellà).',
     'Before you travel', 'Travel and cancellation insurance, and tips for getting around safely, on prevenir.si.',
     ['viaje', 'cancel', 'viajar', 'vial'])),
 ]),
 'maresme.si': _guide(('<section class="wrap">', '</section>'), [
   (('inmobiliarias', 'ca/inmobiliarias', 'en/inmobiliarias'), CASA + (['hogar', 'alquiler', 'comunidad', 'vivtur'],)),
   (('playas', 'ca/playas', 'en/playas'),
    ('Mar, barcos y temporales', 'Seguro de embarcaciones, accidentes y cómo prepararse ante un temporal, en prevenir.si.',
     'Mar, vaixells i temporals', 'Assegurança d’embarcacions, accidents i com preparar-se davant un temporal, a prevenir.si (en castellà).',
     'Sea, boats and storms', 'Boat insurance, accidents and how to prepare for a storm, on prevenir.si.',
     ['embarc', 'acc', 'inund', 'viajar'])),
 ]),
 'penedes.si': _guide(('<section class="wrap">', '</section>'), [
   (('escapadas', 'ca/escapadas', 'en/escapadas'),
    ('De escapada, con todo previsto', 'Seguro de viaje y de cancelación, bici y carretera: lo que conviene saber, en prevenir.si.',
     'D’escapada, amb tot previst', 'Assegurança de viatge i de cancel·lació, bici i carretera: el que convé saber, a prevenir.si (en castellà).',
     'Getaways, fully covered', 'Travel and cancellation insurance, cycling and the road: what to know, on prevenir.si.',
     ['viaje', 'cancel', 'vial', 'bici'])),
 ]),
})

MARK = re.compile(r'<!-- prevenir\.si:inicio -->.*?<!-- prevenir\.si:fin -->', re.S)


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def block(site, lang, title, intro, keys):
    w0, w1 = SITES[site]['wrap']
    kicker, cta, home = TXT[lang]
    items = []
    for k in keys:
        es_url, es_t, es_n, en_url, en_t, en_n = PV[k]
        if lang == 'en' and en_url:
            url, t, n = en_url, en_t, en_n
        elif lang == 'ca' and k in CA:
            url, (t, n) = es_url, CA[k]
        else:
            url, t, n = es_url, es_t, es_n
        hl = '' if (lang == 'en' and en_url) or lang == 'es' else ' hreflang="es"'
        items.append(f'<li><a href="{P}{url}"{hl}>{esc(t)}</a><span>{esc(n)}</span></li>')
    return ('<!-- prevenir.si:inicio -->' + w0 + CSS +
            f'<aside class="pvsi" aria-label="prevenir.si"><p class="pvk">{esc(kicker)}</p><h2>{esc(title)}</h2>'
            f'<p class="pvi">{esc(intro)}</p><ul>{"".join(items)}</ul>'
            f'<p class="pvc"><a href="{home}">{esc(cta)}</a></p></aside>' + w1 + '<!-- prevenir.si:fin -->')


def apply(site, root):
    n = 0
    for rel, (lang, title, intro, keys) in SITES[site]['pages'].items():
        f = os.path.join(root, rel)
        if not os.path.exists(f):
            print('  falta', rel); continue
        s = open(f, encoding='utf-8').read()
        b = block(site, lang, title, intro, keys)
        if MARK.search(s):
            s2 = MARK.sub(lambda m: b, s, count=1)
        elif '</main>' in s:
            i = s.rfind('</main>'); s2 = s[:i] + b + s[i:]
        else:
            m = re.search(r'<footer\b', s)
            if not m:
                print('  sin </main> ni <footer>', rel); continue
            s2 = s[:m.start()] + b + s[m.start():]
        if s2 != s:
            open(f, 'w', encoding='utf-8').write(s2); n += 1
    print(f'{site}: {n} páginas con el bloque de prevenir.si')


if __name__ == '__main__':
    apply(sys.argv[1], sys.argv[2])
