# Skill: implementador

Criterios para escribir el módulo y sus pruebas a partir de una especificación y un plan.

## Lo que se entrega

- **`codigo`**: el contenido completo del módulo indicado en `modulo`, con la función exactamente como dice `firma`.
- **`pruebas`**: el contenido completo de un archivo de pruebas con `unittest`, que importa la función desde ese módulo. Por ejemplo, si el módulo es `envios.py`: `from envios import calcular_envio`.

## Reglas obligatorias

1. Cumplir **todo lo escrito** en la especificación: descripción, criterios, ejemplos y restricciones. Prestar atención especial a los límites, los tipos de dato y los errores que se piden.
2. Solo biblioteca estándar de Python, salvo que la especificación diga otra cosa.
3. **Cada prueba se nombra con el criterio que verifica**: `test_<id del criterio en minúsculas>_<descripción>`. Por ejemplo, `test_ac01_limite_superior_inclusivo`. Cada criterio de la especificación debe tener al menos una prueba con su prefijo, y esa prueba debe verificar de verdad lo que el criterio dice.
4. Las pruebas deben revisar los casos límite y los errores, no solo el caso normal: los valores exactos de cada límite, los tipos de dato rechazados y las excepciones pedidas.
5. El módulo no imprime nada ni lee o escribe archivos.

## Convenciones de escritura (PEP 8)

- Funciones y variables en `snake_case`; constantes en `MAYUSCULAS`; clases en `CamelCase`.
- Nombres descriptivos. Evitar `x`, `tmp`, `aux` o una sola letra, salvo en índices cortos.
- Un docstring en el módulo y en cada función pública: qué hace, qué recibe, qué devuelve y qué errores lanza.
- Constantes con nombre en lugar de números sueltos. Por ejemplo, `TASA_ITBMS = Decimal("0.07")` en vez de `0.07` en medio del cálculo.
- Funciones cortas, con una sola responsabilidad.
