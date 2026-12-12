# Base legal mexicana

Los agentes **solo citan artículos de [`backend/app/legal/mx_laws.json`](../backend/app/legal/mx_laws.json)**.
El texto de cada artículo se extrajo de los PDF oficiales de la Cámara de Diputados
(diputados.gob.mx/LeyesBiblio) el 11 de diciembre de 2026. Si un agente intenta citar un id que no existe,
`to_reference()` lo descarta: así nunca aparecen leyes inventadas.

> En arrendamiento de vivienda aplica además el Código Civil del estado donde está el inmueble.
> ContratoBlindado es una herramienta de apoyo y no sustituye la asesoría de un abogado.

## Guía rápida: cláusula sospechosa → por qué → ley

| Cláusula típica | Por qué es un riesgo | Artículos |
|---|---|---|
| "Te pago cuando yo apruebe / a mi entera satisfacción" | El cumplimiento no puede quedar al arbitrio de una sola parte | CCF 1797, CCF 2613 |
| "El código es mío desde el día uno, aunque no pague" | La cesión debe ser pagada y temporal. Ojo: en obra por encargo es **normal** ceder lo encargado (LFDA 83); lo abusivo es cederlo antes de cobrar o ceder lo preexistente | LFDA 30, 31, 33, 83 |
| "Cesión a perpetuidad" | Sin plazo pactado son 5 años; más de 15 solo excepcionalmente (software de empleados: sin límite, LFDA 103) | LFDA 33, 103 |
| "Multa del 10% diario sin límite" | La pena no puede exceder la obligación principal | CCF 1840, 1843, 1846 |
| "Todos los cambios sin costo" | Los cambios al diseño se cobran si se autorizan por escrito con precio | CCF 2626, 2627 |
| "Pueden cancelar sin pagarte lo trabajado" | Quien cancela una obra a precio fijo indemniza gastos, trabajo y utilidad | CCF 2635, 1949 |
| "Horario, jefe y exclusividad, pero por honorarios" | Puede ser una relación laboral disfrazada | LFT 8, 20, 21 |
| "Intereses moratorios del 10% mensual" | Un interés desproporcionado se puede reducir; sin pacto mercantil es 6% anual | CCF 2395, CCom 362 |
| "Pueden cambiar el contrato cuando quieran" (formato del proveedor) | En contratos de adhesión esa cláusula no vale | LFPC 85, 90 |
| "Tribunales de otro país / renuncia a tu fuero" | Solo se pueden elegir los tribunales del domicilio de una parte, del lugar de cumplimiento o de la cosa | CCom 1093, LFPC 90 |
| "Las reparaciones estructurales las pagas tú" (renta) | El arrendador debe entregar y conservar el inmueble en condiciones de uso | CCF 2412, 2416 |
| "Usamos tus datos / los de tus clientes para lo que sea" | Requiere consentimiento y aviso de privacidad | LFPDPPP 7, 15 |

## Artículos disponibles

| id | Ley | Art. | Resumen | Categorías |
|---|---|---|---|---|
| `CCF-1796` | CCF | 1796 | Los contratos obligan a lo pactado y también a lo que exige la buena fe, el uso o la ley. | general |
| `CCF-1797` | CCF | 1797 | Ninguna parte puede decidir sola si el contrato vale o si se cumple. Aplica a "te pago cuando yo apruebe" o "a mi entera satisfacción". | pagos, terminacion, alcance_cambios |
| `CCF-1840` | CCF | 1840 | Se puede pactar una pena por incumplimiento, pero entonces no se cobran además daños y perjuicios. | penalizaciones |
| `CCF-1843` | CCF | 1843 | La pena nunca puede ser mayor que el valor de la obligación principal. Una multa "sin límite" o mayor al precio total es contraria a la ley. | penalizaciones |
| `CCF-1846` | CCF | 1846 | Se exige el cumplimiento o la pena, no ambos (salvo pena por simple retraso). | penalizaciones |
| `CCF-1949` | CCF | 1949 | Si una parte no cumple, la otra puede exigir el cumplimiento o terminar el contrato, más daños y perjuicios. | terminacion, pagos |
| `CCF-2395` | CCF | 2395 | Interés legal del 9% anual. Un interés desproporcionado que abuse del apuro o la inexperiencia del deudor puede reducirse por un juez. | intereses |
| `CCF-2398` | CCF | 2398 | Define el arrendamiento. Máximo 10 años para vivienda y 20 para comercio o industria. | arrendamiento |
| `CCF-2412` | CCF | 2412 | El arrendador debe entregar el inmueble en condiciones de uso, higiene y seguridad, y hacer las reparaciones necesarias aunque no se pacte. | arrendamiento |
| `CCF-2416` | CCF | 2416 | Si el arrendador no hace las reparaciones necesarias, el arrendatario puede rescindir o acudir al juez. | arrendamiento |
| `CCF-2425` | CCF | 2425 | Obligaciones del arrendatario: pagar la renta, cuidar el inmueble y usarlo para lo convenido. | arrendamiento |
| `CCF-2478` | CCF | 2478 | Arrendamientos sin plazo determinado: terminan con aviso por escrito de 15 días (urbano) o un año (rústico). | arrendamiento, terminacion |
| `CCF-2606` | CCF | 2606 | Las partes fijan de común acuerdo los honorarios por servicios profesionales. | pagos |
| `CCF-2607` | CCF | 2607 | Si no se pactaron honorarios, se fijan según la costumbre del lugar, la importancia del trabajo y la reputación del profesional. Sirve como base para comparar con el mercado. | pagos, mercado |
| `CCF-2613` | CCF | 2613 | El profesional cobra sus honorarios sin importar el éxito del negocio, salvo pacto en contrario. | pagos |
| `CCF-2614` | CCF | 2614 | Quien deja de prestar el servicio debe avisar a tiempo, o responde por daños y perjuicios. | terminacion |
| `CCF-2626` | CCF | 2626 | En obra a precio fijo no se puede exigir aumento después, aunque suban materiales o mano de obra. | alcance_cambios, pagos |
| `CCF-2627` | CCF | 2627 | Los cambios o aumentos al diseño solo se cobran si el dueño los autoriza por escrito y con precio. Por eso "todos los cambios sin costo" debe limitarse por escrito. | alcance_cambios |
| `CCF-2635` | CCF | 2635 | El dueño de una obra a precio fijo puede cancelarla, pero debe indemnizar los gastos, el trabajo y la utilidad esperada. "Terminar sin pagar lo trabajado" va en contra de esto. | terminacion, pagos |
| `LFDA-24` | LFDA | 24 | El autor tiene el derecho exclusivo de explotar su obra o autorizar a otros. | propiedad_intelectual |
| `LFDA-30` | LFDA | 30 | Toda cesión de derechos patrimoniales debe ser onerosa (pagada) y temporal, y constar por escrito, o es nula de pleno derecho. | propiedad_intelectual |
| `LFDA-31` | LFDA | 31 | Toda cesión debe prever una regalía proporcional o una remuneración fija y determinada. Es irrenunciable. | propiedad_intelectual, pagos |
| `LFDA-33` | LFDA | 33 | Si no se pacta plazo, la cesión dura 5 años. Más de 15 años solo excepcionalmente. | propiedad_intelectual |
| `LFDA-83` | LFDA | 83 | Obra por encargo: salvo pacto en contrario, quien encarga y paga la obra obtiene los derechos patrimoniales. El autor conserva el derecho a ser mencionado. Por eso ceder el código encargado no es abusivo en sí; lo abusivo es cederlo antes de cobrar o ceder también el material preexistente. | propiedad_intelectual, confidencialidad |
| `LFDA-84` | LFDA | 84 | Obra hecha bajo contrato laboral escrito: salvo pacto, los derechos se dividen por partes iguales entre empleador y empleado. | propiedad_intelectual, relacion_laboral |
| `LFDA-101` | LFDA | 101 | Define qué es un programa de computación. | propiedad_intelectual |
| `LFDA-102` | LFDA | 102 | El software (incluida la inteligencia artificial) se protege como obra literaria, tanto en código fuente como en código objeto. | propiedad_intelectual |
| `LFDA-103` | LFDA | 103 | El software creado por empleados en sus funciones pertenece al empleador, y esa cesión no tiene límite de plazo. Aplica a empleados, no a freelancers independientes. | propiedad_intelectual, relacion_laboral |
| `LFT-8` | LFT | 8 | Trabajador es quien presta un trabajo personal subordinado. | relacion_laboral |
| `LFT-20` | LFT | 20 | Hay relación laboral si hay trabajo personal subordinado y pago de salario, sin importar cómo se llame el contrato. Un contrato "por honorarios" con horario, jefe y exclusividad puede ser una relación laboral disfrazada. | relacion_laboral |
| `LFT-21` | LFT | 21 | Se presume que existe relación de trabajo entre quien presta un trabajo personal y quien lo recibe. | relacion_laboral |
| `LFT-13` | LFT | 13 | Solo se permite subcontratar servicios especializados que no sean la actividad principal de la empresa, con contratista registrado (REPSE). | relacion_laboral |
| `LFPC-85` | LFPC | 85 | Contratos de adhesión (formatos del proveedor): deben estar en español, ser legibles y no imponer obligaciones desproporcionadas, inequitativas o abusivas al consumidor. | consumidor, arrendamiento |
| `LFPC-90` | LFPC | 90 | En contratos de adhesión no valen las cláusulas que permitan al proveedor cambiar el contrato por su cuenta, librarse de su responsabilidad, acortar plazos de prescripción o someter al consumidor a tribunales extranjeros. | consumidor, terminacion, jurisdiccion |
| `CCom-78` | CCom | 78 | En contratos mercantiles cada parte se obliga en los términos en que quiso obligarse; no se requieren formalidades especiales. | general |
| `CCom-362` | CCom | 362 | En deudas mercantiles se debe el interés moratorio pactado o, si no hay pacto, el 6% anual. | intereses, pagos |
| `CCom-1093` | CCom | 1093 | Las partes pueden elegir los tribunales del domicilio de cualquiera de ellas, del lugar de cumplimiento o de la ubicación de la cosa. | jurisdiccion |
| `LFPDPPP-7` | LFPDPPP | 7 | Todo tratamiento de datos personales requiere el consentimiento del titular. Los datos financieros o patrimoniales requieren consentimiento expreso, y se puede revocar. | datos_personales, confidencialidad |
| `LFPDPPP-15` | LFPDPPP | 15 | Contenido mínimo del aviso de privacidad: responsable, datos tratados, finalidades y cómo limitar su uso. | datos_personales |

## Fuentes oficiales

- **CCF**: [Código Civil Federal](https://www.diputados.gob.mx/LeyesBiblio/pdf/CCF.pdf) (última reforma DOF 14-11-2025)
- **LFDA**: [Ley Federal del Derecho de Autor](https://www.diputados.gob.mx/LeyesBiblio/pdf/LFDA.pdf) (última reforma DOF 14-05-2026)
- **LFT**: [Ley Federal del Trabajo](https://www.diputados.gob.mx/LeyesBiblio/pdf/LFT.pdf) (última reforma DOF 14-05-2026)
- **LFPC**: [Ley Federal de Protección al Consumidor](https://www.diputados.gob.mx/LeyesBiblio/pdf/LFPC.pdf) (última reforma DOF 12-12-2025)
- **CCom**: [Código de Comercio](https://www.diputados.gob.mx/LeyesBiblio/pdf/CCom.pdf) (última reforma DOF 14-11-2025)
- **LFPDPPP**: [Ley Federal de Protección de Datos Personales en Posesión de los Particulares](https://www.diputados.gob.mx/LeyesBiblio/pdf/LFPDPPP.pdf) (última reforma DOF 14-11-2025)

## Cómo agregar un artículo
1. Copia el texto del PDF oficial (no de blogs).
2. Agrégalo a `mx_laws.json` con un id `LEY-artículo` y sus categorías.
3. Corre `pytest` (revisa que tenga fuente oficial).
