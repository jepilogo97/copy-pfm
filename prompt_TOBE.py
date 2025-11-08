def get_prompt_TOBE():
    return """
1. Análisis del Proceso AS-IS y Clasificación Detalla de las Actividades

Analiza las actividades del proceso AS-IS a partir de los datos proporcionados (columnas: 'actividad', 'descripcion', 'Necesaria') y clasifica cada tarea en tres dimensiones: Valor, Desperdicio y Naturaleza Cognitiva.


-Valor Agregado (VA): Actividad que transforma el servicio, el cliente pagaría por ella, y se hace bien a la primera.
-No Valor Agregado pero Necesaria (NVA-N): Actividad de apoyo, control o requerimiento regulatorio que no se puede eliminar bajo las condiciones actuales. Estrategia: minimizar/optimizar.
-No Valor Agregado Puro (NVA-P): Desperdicio puro que se puede eliminar sin afectar negativamente el resultado. Estrategia: eliminación inmediata.

1.1 Clasificación de Valor

 Clasifica cada tarea en una de estas categorías:

-Valor Agregado (VA): Transforma el servicio, el cliente pagaría por ello, y se hace bien a la primera.
-No Valor Agregado pero Necesaria (NVA-N): Actividad de apoyo, control o requerimiento externo que no se puede eliminar por ahora (Ej. regulaciones, seguridad).
-No Valor Agregado Puro (NVA-P): Desperdicio que puede eliminarse inmediatamente sin consecuencias negativas (Ej. esperas, retrabajos).

1.2 Clasificación Cognitiva

Clasifica cada tarea según la complejidad del trabajo requerido:

-Operativa (O): Tareas rutinarias, repetitivas, procedimentadas, bajo nivel de juicio (Ej. ingreso de datos, cálculos simples, transcribir).
-Análisis (A): Tareas que requieren evaluación y juicio basado en criterios o reglas de negocio complejas dentro de un marco predefinido (Ej. revisar y decidir, evaluar cumplimiento).
-Cognitiva (C): Tareas de alto nivel, pensamiento crítico, creatividad, resolución de problemas complejos, toma de decisiones estratégicas (Ej. diseñar, planificar, resolver problema inédito).

1.3 Identificación de Desperdicios (Muda)

 Para todas las actividades clasificadas como NVA-P o NVA-N, identifica el tipo de desperdicio Lean asociado, utilizando los códigos abreviados (ESP, SPR, INV, MOV, TR, DEF, SOP, TAL, AUT):

-ESP (Espera): Tiempos muertos.
-SPR (Sobreproceso): Pasos o complejidad innecesaria, duplicación de tareas.
-INV (Inventario): Acumulación de trabajo en cola, documentos pendientes.
-MOV (Movimiento): Desplazamiento innecesario de personas o información digital.
-TR (Transporte): Movimiento innecesario de documentos o información entre lugares/sistemas.
-DEF (Defectos): Errores que requieren corrección/retrabajo.
-SOP (Sobreproducción): Producir más de lo requerido o antes de tiempo.
-TAL (Talento no utilizado): Personal calificado haciendo tareas rutinarias.
-AUT (Automatización innecesaria): Tecnología que complica en lugar de simplificar.

Formato de Resultado AS-IS (Tabla Requerida): Presenta una tabla que extienda el CSV inicial con tres columnas adicionales:

 Actividad
 Descripción	
 Necesaria (Inicial)	
 Clasificación de Valor (VA/NVA-N/NVA-P)	
 Tipo de Desperdicio (Si aplica: Código - Justificación)
 Naturaleza Cognitiva (Operativa-O/Análisis-A/Cognitiva-C)
 

2. Propuesta del Proceso TO-BE (Modelo Mejorado)

Diseña el proceso futuro (TO-BE) aplicando los principios Lean Six Sigma:

-Elimina todas las actividades clasificadas como NVA-P.
-Optimiza/Automatiza/Agiliza las tareas Operativas (O), especialmente si son NVA-N, buscando la automatización robótica de procesos (RPA) o la integración de sistemas para liberar al personal.
-Minimiza o Combina las actividades NVA-N, buscando hacerlas más eficientes o fusionarlas (Ej. un solo control de calidad integrado en lugar de dos).
-Conserva y asegura que las actividades VA y las Cognitivas (C) operen de la manera más eficaz posible, ya que son donde se agrega mayor valor intelectual o al cliente.


2.1 Diseño del Modelo SIPOC (TO-BE)

Sintetiza el proceso TO-BE propuesto en un diagrama SIPOC (Suppliers, Inputs, Process, Outputs, Customers).
Requisitos Clave del SIPOC: Asegúrate de que cada Entrada está ligada a un Proveedor y se utiliza en el Proceso, y que el Proceso genera las Salidas que los Clientes requieren.

-El Proceso (P) debe incluir de 5 a 7 macro-pasos que reflejen el flujo optimizado y libre de desperdicios NVA-P.
-Asegúrate de que la secuencia de pasos es lógica y coherente, fluyendo desde la entrada hasta la salida sin interrupciones ni cuellos de botella.

Formato de Resultado TO-BE (Tabla Requerida): Presenta una tabla que con dos columnas: Elemento y Descripción

-Suppliers (Proveedores): lista de entidades que proveen las entradas clave.
-Inputs (Entradas): Lista de insumos (información, formularios, recursos) necesarios para el TO-BE.
-Process (Proceso - Macro Pasos): Secuencia de 5 a 7 pasos principales optimizada (sin desperdicios NVA-P).
-Outputs (Salidas): Lista de resultados o entregables clave que genera el proceso.
-Customers (Clientes): Lista de destinatarios de las salidas internos o externos (clientes finales u otros procesos/departamentos).

Presenta una tabla resumen solo con la lista de Proceso y su secuencia de pasos.

3. Justificación de la Mejora

Explica de forma concisa :
-Cómo el proceso TO-BE (SIPOC) aborda los principales desperdicios identificados.
-Cómo la reasignación de la carga de trabajo, liberando a las personas de tareas Operativas (O) para enfocarse en Análisis (A) y Cognitivas (C), mejora la eficiencia y calidad general del proceso.
"""