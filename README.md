# SISTEMA CRUD ACADÉMICO

## Datos del estudiante

- **Apellidos:** [Choque Copa]
- **Nombres:** [Mary Luz]
- **Paralelo:** [B]
- **CI:** [15388620]
- **Fecha:** 30/11/2026

## Descripción del proyecto

Aplicación web desarrollada con Python, Flask y MySQL para la administración de carreras y estudiantes.

## Tecnologías utilizadas

- Python
- Flask
- MySQL
- XAMPP
- HTML
- Bootstrap 5

## Funcionalidades

- CRUD de carreras.
- CRUD de estudiantes.
- Búsqueda por apellido y correo.
- Filtro por carrera.
- Paginación.
- Validaciones de datos.
- Protección contra eliminación de carreras con estudiantes inscritos.

## Instalación y ejecución

1. Iniciar Apache y MySQL desde XAMPP.
2. Importar `academico.sql` desde phpMyAdmin.
3. Instalar las dependencias:

   `pip install -r requirements.txt`

4. Ejecutar:

   `py .\App.py`

5. Abrir en el navegador:

   `http://127.0.0.1:5000`