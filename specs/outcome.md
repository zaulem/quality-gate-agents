# Problema y resultado esperado

## ¿Qué se busca crear?
Una herramienta web en la que el desarrollador elige una especificación del catálogo, o describe la función o módulo pequeño en Python que necesita, y un equipo de agentes de IA la convierte en código con sus pruebas. Antes de entregar el resultado, la herramienta lo inspecciona con reglas fijas, sin IA, y decide si se acepta, si se rechaza o si necesita la revisión del desarrollador.

Funciona como una línea de producción con control de calidad: la IA fabrica rápido, los controles inspeccionan, y la persona solo interviene cuando la inspección encuentra algo dudoso.

## Usuario
Desarrollador que usa IA generativa para escribir funciones o módulos pequeños en Python.

## Problema
Los asistentes de IA generan código rápido, pero no garantizan que sea correcto ni que cumpla lo que se pidió. El desarrollador queda entre dos malas opciones:

- Aceptar el código confiando en la IA, con el riesgo de que los errores aparezcan tarde.
- Revisarlo todo a mano, perdiendo gran parte del tiempo que la IA le ahorró.

Además, las pruebas que genera la propia IA pueden pasar sin verificar lo importante, lo que da una falsa sensación de calidad.

## Resultado esperado (Outcome)
Que el desarrollador pase de una especificación a un módulo funcionando en menos tiempo, sabiendo con evidencia si el resultado cumple o no, y en qué casos necesita revisarlo personalmente. Para lograrlo:

- El módulo y sus pruebas se generan a partir de una especificación con criterios de aceptación, usando agentes de IA con roles separados (planificar, implementar y revisar).
- El resultado solo se acepta si pasa controles objetivos: pruebas, cobertura, criterios de aceptación cubiertos y pruebas que miden la eficacia de esas pruebas.
- La revisión humana se pide solo cuando hay dudas o incumplimientos, en lugar de revisar todo.
- Se muestra con datos, comparando el desarrollo con y sin controles, cuánto tiempo cuesta la calidad y cuántos defectos evita.

## Cómo se medirá
- Tiempo desde la especificación hasta el código aceptado.
- Defectos detectados por pruebas independientes, con y sin controles.
- Porcentaje de casos que necesitaron revisión humana.

## Alcance
- **Incluye:** funciones o módulos pequeños en Python, a partir de especificaciones definidas previamente (el catálogo, con el que se mide la comparación) o de una petición libre que la persona aprueba como especificación antes de generar.
- **No incluye:** aplicaciones completas, otros lenguajes ni integración automática a repositorios en producción.
