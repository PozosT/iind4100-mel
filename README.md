# IIND-4100 Modelos Estadísticos Lineales

Sitio del curso IIND-4100 (Departamento de Ingeniería Industrial, Universidad de los Andes),
construido con [Quarto](https://quarto.org) y publicado en GitHub Pages.

## Estructura

- `index.qmd`, `programa.qmd`: portada y programa.
- `nivelacion/`: módulos N1 a N6 (probabilidad, estadística, álgebra lineal, vectores
  aleatorios, descomposiciones, optimización).
- `semanas/sNN/`: por semana, `lectura.qmd`, `teoria.qmd`, `diapositivas.qmd` (reveal.js) y
  `ejercicios.qmd`.
- `resultados/`, `evaluaciones/`, `proyecto/`: lectura de salidas, evaluaciones resueltas y
  proyecto.
- `estilos/`: temas del sitio y de las diapositivas.

## Construir localmente

```bash
pip install -r requirements.txt
quarto render
quarto preview
```

Las cifras del texto se calculan al renderizar. Las salidas quedan congeladas en `_freeze/`,
que se versiona: GitHub Actions publica sin volver a ejecutar el código de las páginas que no
cambiaron. Después de editar una página con código, hay que renderizarla localmente y
versionar su carpeta de `_freeze/`.
