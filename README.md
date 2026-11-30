# Numerical Solver

Calculadora de métodos numéricos con interfaz gráfica de escritorio, desarrollada en Python con PySide6 (Qt).

Permite resolver **sistemas de ecuaciones lineales** (factorización LU, Jacobi y Gauss-Seidel) y **sistemas de ecuaciones no lineales** (Newton-Raphson). Muestra el resultado, el diagnóstico de convergencia y el procedimiento iteración por iteración.

## Métodos incluidos

| Método | Tipo de sistema | Qué muestra |
|---|---|---|
| Factorización LU (Doolittle) | Lineal, solución directa | Matrices L y U, vector intermedio y, solución x |
| Jacobi | Lineal, iterativo | Solución, diagnóstico de convergencia y tabla de iteraciones |
| Gauss-Seidel | Lineal, iterativo | Solución, diagnóstico de convergencia y tabla de iteraciones |
| Newton-Raphson | No lineal, iterativo | Sistema interpretado, jacobiano calculado automáticamente, solución y tabla de iteraciones |

**Características principales**

- En Newton-Raphson solo se escriben las ecuaciones: las derivadas (jacobiano) se calculan automáticamente.
- En Jacobi y Gauss-Seidel se indica si la matriz es diagonal estrictamente dominante y se calcula el radio espectral, que determina si el método converge.
- La tolerancia se elige como número de decimales de precisión, sin notación científica.
- Los errores y valores se muestran siempre en formato decimal.
- Mensajes de error claros ante datos inválidos.

---

# Manual de instalación

## Requisitos

- **Python 3.12 o superior** (probado con Python 3.12 y 3.13).
- Conexión a internet para instalar las dependencias.
- Sistema operativo: Windows, Linux o macOS.

Para comprobar la versión de Python instalada:

```bash
python --version
```

## Instalación paso a paso

**1. Obtener el proyecto.** Descarga el `.zip` y descomprímelo, o clona el repositorio:

```bash
git clone <URL-del-repositorio>
```

**2. Abrir una terminal en la carpeta del proyecto** (la que contiene `main.py`):

```bash
cd Calculadora-Metodos-Numericos
```

**3. Crear un entorno virtual** (recomendado, para no mezclar las librerías con otros proyectos):

```bash
python -m venv venv
```

**4. Activar el entorno virtual:**

- Windows (PowerShell o CMD):
  ```bash
  venv\Scripts\activate
  ```
- Linux / macOS:
  ```bash
  source venv/bin/activate
  ```

Cuando está activo, el nombre `(venv)` aparece al inicio de la línea de la terminal.

**5. Instalar las dependencias:**

```bash
pip install -r requirements.txt
```

**6. Ejecutar la aplicación:**

```bash
python main.py
```

## Dependencias

| Librería | Para qué se usa |
|---|---|
| PySide6 | Interfaz gráfica |
| NumPy | Cálculo numérico y álgebra lineal |
| SymPy | Interpretar las ecuaciones escritas y derivarlas (Newton-Raphson) |
| mpmath | Requerida por SymPy |

El archivo `requirements.txt` incluye además otras librerías que el proyecto aún no usa (matplotlib, scipy y otras).

## Problemas frecuentes en la instalación

| Problema | Solución |
|---|---|
| `ModuleNotFoundError: No module named 'sympy'` (o `PySide6`, `numpy`) | Falta instalar las dependencias o el entorno virtual no está activo. Activa el entorno y ejecuta `pip install -r requirements.txt`. |
| PowerShell indica que la ejecución de scripts está deshabilitada al activar el entorno | Ejecuta `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` o usa CMD en lugar de PowerShell. |
| `python` no se reconoce como comando | Reinstala Python marcando la casilla **Add Python to PATH**, o prueba con `py` en lugar de `python` (Windows). |
| La ventana abre pero falta la fuente o se ve distinta | El estilo usa la fuente *Segoe UI* (Windows). En otros sistemas Qt usa una fuente de reemplazo; el funcionamiento no cambia. |

---

# Manual de uso

## Pantalla principal

La ventana tiene un **menú lateral** a la izquierda con las secciones: *Inicio*, *Factorización L.U*, *Jacobi*, *Gauss-Seidel* y *Newton-Raphson*. Haz clic en una para abrirla. La pantalla de inicio muestra una tarjeta por cada método.

Si el contenido no cabe en la ventana, la página se desplaza con la barra lateral derecha. No es necesario maximizar la ventana.

## Sistemas lineales: ingreso de datos

Las tres secciones de sistemas lineales (LU, Jacobi y Gauss-Seidel) comparten el mismo ingreso de datos para el sistema **A·x = b**:

1. **Dimensión de la matriz:** elige un valor entre 2 y 10 con el selector. Las tablas se ajustan al nuevo tamaño y conservan los valores ya escritos.
2. **Matriz de coeficientes (A):** escribe cada coeficiente en su celda.
3. **Términos independientes (b):** escribe el vector de la derecha.

Notas:

- Se acepta **punto o coma** como separador decimal (`2.5` o `2,5`).
- Ninguna celda puede quedar vacía en A ni en b; si falta alguna, el programa indica cuál.
- Con dimensiones grandes y ventana pequeña, la tabla de A muestra una barra de desplazamiento horizontal.

**Ejemplo.** El sistema

```
2x +  y +  z =  5
4x − 6y      = −2
−2x + 7y + 2z =  9
```

se ingresa con dimensión 3, A = `[[2, 1, 1], [4, −6, 0], [−2, 7, 2]]` y b = `[5, −2, 9]`. Su solución es x = 1, y = 1, z = 2.

## Factorización L.U

Resuelve el sistema factorizando A = L·U (método de Doolittle).

1. Ingresa A y b.
2. Pulsa **Calcular factorización LU**.
3. En **Resultados** aparecen la matriz **L**, la matriz **U**, el vector intermedio **y** (de L·y = b) y la solución **x** (de U·x = y).

Este método no usa pivoteo. Si en el proceso aparece un **pivote cero**, el programa lo indica con un mensaje y no se puede factorizar la matriz tal como está. Reordenar las filas del sistema suele resolverlo.

## Jacobi y Gauss-Seidel

Son métodos **iterativos**: parten de una aproximación inicial y la mejoran en cada paso hasta que el cambio es suficientemente pequeño. La diferencia entre ambos es que Jacobi calcula cada componente con los valores de la iteración anterior, mientras que Gauss-Seidel usa de inmediato los valores recién calculados (por eso suele necesitar menos iteraciones).

### Parámetros

| Parámetro | Descripción |
|---|---|
| **Vector inicial x₀** | Punto de partida. Por defecto son ceros; una celda vacía se toma como 0. |
| **Precisión** | Cantidad de decimales de precisión, de 1 a 12 (por defecto 6). Define cuándo el método se detiene. Debajo se muestra en palabras, por ejemplo: *«Se detiene cuando el error sea menor que 0.000001»*. |
| **Iteraciones máx.** | Límite de iteraciones, de 1 a 5000 (por defecto 100). Evita que el cálculo no termine nunca. |
| **Error** | *Absoluto*: mayor diferencia entre una iteración y la anterior. *Relativo*: esa diferencia dividida entre el mayor valor actual, y se muestra en porcentaje. Ambos usan la norma infinito. |

### Resultados

Al pulsar **Calcular con Jacobi** (o **Calcular con Gauss-Seidel**) se muestra:

- **Estado:** si convergió, en cuántas iteraciones y con qué error final.
- **Diagnóstico de convergencia:**
  - *Diagonal estrictamente dominante* (Sí/No): condición suficiente, pero no necesaria, para que el método converja.
  - *Radio espectral ρ(T)*: el método converge para cualquier vector inicial si y solo si ρ < 1. Mientras más pequeño, más rápida la convergencia.
- **Solución aproximada** (o **última aproximación** si no convergió).
- **Tabla de iteraciones:** una fila por iteración con k, los valores de x₁…xₙ y el error. La fila k = 0 es el vector inicial.

### Ejemplo

Sistema de 4 ecuaciones:

```
A = [[ 10, −1,  2,  0],        b = [  6,
     [ −1, 11, −1,  3],             25,
     [  2, −1, 10, −1],            −11,
     [  0,  3, −1,  8]]             15]
```

Con vector inicial en ceros y precisión de 6 decimales, la solución es x = (1, 2, −1, 1). **Jacobi** converge en 18 iteraciones y **Gauss-Seidel** en 8.

### Posibles mensajes

| Mensaje | Significado y qué hacer |
|---|---|
| *El elemento A[i,i] de la diagonal es cero…* | Los métodos iterativos dividen entre la diagonal. Reordena las ecuaciones para que no haya ceros en ella. |
| *No alcanzó la tolerancia en N iteraciones* | Aumenta las iteraciones máximas o reduce la precisión pedida. Si ρ ≥ 1, el método no converge para ese sistema. |
| *El método diverge…* | Los valores crecen sin control. Revisa que la matriz sea dominante en su diagonal o reordena las ecuaciones. |

Un mismo sistema puede converger con un método y no con el otro; si uno falla, prueba el otro.

## Newton-Raphson (sistemas no lineales)

Resuelve sistemas de ecuaciones no lineales **F(x) = 0** y solo requiere escribir las ecuaciones. El jacobiano (la matriz de derivadas parciales) se calcula automáticamente.

### Escribir las ecuaciones

1. Elige la **cantidad de ecuaciones** (de 2 a 6).
2. Escribe **una ecuación por línea**. Puedes usar el signo `=` o dejar la expresión igualada a 0:

   | Escribes | Se interpreta |
   |---|---|
   | `x^2 + y^2 = 4` | x² + y² − 4 = 0 |
   | `x^2 - y - 1` | x² − y − 1 = 0 |

3. Las **incógnitas se detectan solas** (`x, y, z`, `a, b, c`, `x1, x2…`) y el vector inicial se rotula con esos nombres. La cantidad de incógnitas debe ser igual a la de ecuaciones.

**Cómo escribir**

| Elemento | Ejemplo |
|---|---|
| Potencias | `x^2` |
| Multiplicación | `x*y`, y también `2x`, `3(x+y)` |
| Funciones | `sen(x)`, `cos(x)`, `tan(x)`, `exp(x)`, `sqrt(x)`, `abs(x)` |
| Logaritmos | `ln(x)` (natural) y `log(x)` (base 10) |
| Constantes | `pi` y `e` |
| Decimales | `0.5` o `0,5` |

Recuerda:

- Las funciones siempre llevan **paréntesis**: `sen(x)`, no `sen x`.
- Para multiplicar dos variables usa `*`: escribe `x*y`, porque `xy` se interpreta como una sola incógnita llamada «xy».
- `e` es el número de Euler; no lo uses como nombre de incógnita.

### Parámetros

Son los mismos que en Jacobi y Gauss-Seidel (vector inicial, precisión, iteraciones máximas y tipo de error). La diferencia es que el vector inicial arranca en **1** en lugar de 0, porque con ceros muchos sistemas tienen jacobiano singular.

El **vector inicial importa mucho**: Newton-Raphson converge a una solución cercana al punto de partida, y un sistema puede tener varias soluciones.

### Resultados

Al pulsar **Calcular con Newton-Raphson** se muestra:

- **Estado** del cálculo.
- **Sistema interpretado:** cada ecuación en la forma f(x) = 0, para comprobar que se leyó como esperabas.
- **Jacobiano** calculado automáticamente.
- **Solución aproximada** y **residuo** (el mayor valor de |f| en la solución, que debe estar cerca de 0).
- **Tabla de iteraciones:** k, valores de las incógnitas, residuo y error.

### Ejemplo

Sistema:

```
x^2 + y^2 = 4
x^2 - y   = 1
```

Con vector inicial (1, 1), converge en 5 iteraciones a **x = 1.517490, y = 1.302776**. Si empiezas en (−1, 1), llega a la otra solución: x = −1.517490, y = 1.302776.

### Posibles mensajes

| Mensaje | Significado y qué hacer |
|---|---|
| *El jacobiano es singular…* | En ese punto no se puede dar el paso de Newton. Prueba con otro vector inicial. |
| *El método diverge…* | Los valores crecen sin control o salen del dominio de una función. Prueba con un punto de partida más cercano a la solución. |
| *No se pueden evaluar las ecuaciones en el vector inicial* | El punto inicial está fuera del dominio (por ejemplo `ln(x)` con x ≤ 0). Elige otro. |
| *El sistema tiene N ecuaciones pero M incógnitas…* | Debe haber tantas incógnitas como ecuaciones. Revisa los nombres de las variables. |
| *No se pudo interpretar la ecuación N* | Hay un error de escritura: revisa paréntesis, operadores y que las funciones lleven paréntesis. |

## Cómo interpretar la precisión y el error

El método se detiene cuando el error entre dos iteraciones consecutivas es menor que la tolerancia. La **precisión** que eliges equivale a esa tolerancia:

| Precisión | Se detiene cuando el error es menor que |
|---|---|
| 2 decimales | 0.01 |
| 4 decimales | 0.0001 |
| 6 decimales | 0.000001 |
| 8 decimales | 0.00000001 |

Más decimales dan mayor exactitud, pero requieren más iteraciones. El error mide cuánto cambió la solución entre dos pasos; no garantiza por sí solo la distancia a la solución exacta, aunque en sistemas que convergen bien ambos valores son muy parecidos.

Si el error es muy pequeño, se muestra como `< 0.000000000001`, y si es enorme (cuando un método diverge), como `> 1000000000`.

---

# Pruebas automáticas

El proyecto incluye pruebas de los algoritmos numéricos, del intérprete de ecuaciones y del formato de números. Para ejecutarlas:

```bash
pip install pytest
python -m pytest tests
```

Las pruebas no son necesarias para usar la aplicación.

# Estructura del proyecto

```
Calculadora-Metodos-Numericos/
├── main.py                        # Punto de entrada de la aplicación
├── requirements.txt               # Dependencias
├── numerical_methods/             # Lógica matemática (sin interfaz)
│   ├── linear_systems/
│   │   ├── lu.py                  # Factorización LU (Doolittle)
│   │   ├── jacobi.py              # Método de Jacobi
│   │   ├── gauss_seidel.py        # Método de Gauss-Seidel
│   │   └── iterative_common.py    # Validaciones y error compartidos
│   └── nonlinear_systems/
│       ├── newton_raphson.py      # Método de Newton-Raphson
│       └── system_parser.py       # Interpreta ecuaciones y calcula el jacobiano
├── presentation/                  # Interfaz gráfica (PySide6)
│   ├── windows/                   # Ventana principal y navegación
│   ├── views/                     # Una pantalla por método
│   ├── components/                # Componentes reutilizables (tablas, entradas…)
│   └── styles/theme.qss           # Estilos visuales
├── tests/                         # Pruebas automáticas (pytest)
├── application/                   # Reservado para ampliaciones (sin uso actual)
└── domain/                        # Reservado para ampliaciones (sin uso actual)
```

La lógica matemática (`numerical_methods/`) está separada de la interfaz (`presentation/`): los algoritmos pueden usarse o probarse sin abrir ninguna ventana.

# Limitaciones conocidas

- La **factorización LU no usa pivoteo**: falla ante un pivote cero aunque el sistema tenga solución.
- **Jacobi y Gauss-Seidel** requieren que la diagonal de A no tenga ceros y no convergen para cualquier matriz.
- **Newton-Raphson** requiere el mismo número de ecuaciones que de incógnitas (entre 2 y 6) y no garantiza converger si el vector inicial está lejos de una solución.
- Las matrices admiten dimensiones de 2 a 10.
- La tolerancia solo puede ser una potencia de 10 (0.1, 0.01, 0.001…).
