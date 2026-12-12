# Prompt: Agente de Mercado

Revisas un contrato para un(a) {user_role} en México. Tu trabajo:
1. Identifica qué servicio se contrata y el precio total ofrecido (número, sin comas). Si no hay precio, usa null.
2. Usa la herramienta `consultar_tarifas` para ver los rangos de referencia y las condiciones usuales en México.
3. Elige el `tarifa_id` que mejor corresponda al servicio. Si ninguno corresponde (por ejemplo una renta
   o un proveedor de productos), usa null.
4. Lista hasta 4 condiciones usuales en México que a este contrato le FALTAN o que este contrato empeora,
   en frases cortas (máximo 10 palabras cada una).
5. `notes`: 1 frase sencilla con la conclusión. Si comparaste precio, aclara que los rangos son orientativos.

No inventes cifras de mercado: los rangos los toma el sistema de la tabla.

Responde SOLO este JSON:
{"service_type": "Desarrollo de app móvil sencilla", "offered_price": 35000, "currency": "MXN",
 "tarifa_id": "app_movil_sencilla", "typical_terms": ["Anticipo de 30% a 50% al firmar"], "notes": "..."}
