# Segundo Taller 

- Crea un proyecto de Python.

- Desarrolla las siguientes actividades, puedes hacerlo tanto en scripts de python específicos (.py) o con Jupyter notebooks. 
    - Actividad A. Usando solo Numpy.
        - 1. ¿Cúal es el color RGB más frecuente en la imagen `data/cria-leopardo-nieves.png`?
        - 2. Reemplaza los diez colores más frecuentes, el top 10, por un azul rgb (0,0,255)
        - ¿Cuanto tarda tu programa/celda en ejecutarse? Usa librería `time`.

    - Actvidad B. 
        - Explica con tus palabras estas dos funciones:
            - numpy.clip https://numpy.org/doc/2.5/reference/generated/numpy.clip.html 
            - numpy.rint https://numpy.org/devdocs/reference/generated/numpy.rint.html
        - Usando los valores númericos (euros) de `data/cierres.csv`, genera otro fichero `data/cierre_aceptable.csv` donde se recorte lo que quede fuera de este rango: a un mínimo de 95.0 y a un máximo de 105.0; y redondea a céntimos.

    - Actividad C. 
        - Crea un script para multiplicar 100 matrices aleatorías entre sí. La primera multiplica a la segunda, a la tercera, etc. La segunda multiplica a la tercera, la cuarta, etc. Usa numpy.dot (https://numpy.org/doc/2.5/reference/generated/numpy.dot.html)
        - Incluye una barra de progreso mediante la librería `tqdm`


Entregable:
    - Adjunta el enlace de Github con tu proyecto del taller.