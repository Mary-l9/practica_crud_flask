import mysql.connector

def obtener_conexion():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="academico"
    )

# CARRERAS
def listar_carreras():
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT c.id, c.nombre, c.descripcion,
                   COUNT(e.id) AS total_estudiantes
            FROM carreras c
            LEFT JOIN estudiantes e ON c.id = e.carrera_id
            GROUP BY c.id, c.nombre, c.descripcion
            ORDER BY c.id
        """)
        return cursor.fetchall()
    finally:
        cursor.close()
        conexion.close()


def obtener_todas_carreras():
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM carreras ORDER BY nombre")
        return cursor.fetchall()
    finally:
        cursor.close()
        conexion.close()


def obtener_carrera(id):
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM carreras WHERE id = %s", (id,))
        return cursor.fetchone()
    finally:
        cursor.close()
        conexion.close()


def crear_carrera(nombre, descripcion):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute(
            "INSERT INTO carreras (nombre, descripcion) VALUES (%s, %s)",
            (nombre, descripcion)
        )
        conexion.commit()
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()


def actualizar_carrera(id, nombre, descripcion):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute("""
            UPDATE carreras
            SET nombre = %s, descripcion = %s
            WHERE id = %s
        """, (nombre, descripcion, id))
        conexion.commit()
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()


def eliminar_carrera(id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute(
            "SELECT COUNT(*) FROM estudiantes WHERE carrera_id = %s",
            (id,)
        )
        cantidad = cursor.fetchone()[0]

        if cantidad > 0:
            return False

        cursor.execute("DELETE FROM carreras WHERE id = %s", (id,))
        conexion.commit()
        return True
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()

# ESTUDIANTES
def listar_estudiantes(busqueda="", carrera_id=None,
                       pagina=1, por_pagina=5):

    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)

    try:
        condiciones = []
        parametros = []

        if busqueda:
            condiciones.append(
                "(e.apellido LIKE %s OR e.correo LIKE %s)"
            )
            parametros.extend([
                "%" + busqueda + "%",
                "%" + busqueda + "%"
            ])

        if carrera_id:
            condiciones.append("e.carrera_id = %s")
            parametros.append(carrera_id)

        where = ""
        if condiciones:
            where = "WHERE " + " AND ".join(condiciones)

        cursor.execute(f"""
            SELECT e.*, c.nombre AS carrera
            FROM estudiantes e
            INNER JOIN carreras c ON e.carrera_id = c.id
            {where}
            ORDER BY e.id ASC
            LIMIT %s OFFSET %s
        """, tuple(parametros + [por_pagina, (pagina - 1) * por_pagina]))

        return cursor.fetchall()

    finally:
        cursor.close()
        conexion.close()


def contar_estudiantes(busqueda="", carrera_id=None):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        condiciones = []
        parametros = []

        if busqueda:
            condiciones.append(
                "(apellido LIKE %s OR correo LIKE %s)"
            )
            parametros.extend([
                "%" + busqueda + "%",
                "%" + busqueda + "%"
            ])

        if carrera_id:
            condiciones.append("carrera_id = %s")
            parametros.append(carrera_id)

        where = ""
        if condiciones:
            where = "WHERE " + " AND ".join(condiciones)

        cursor.execute(
            f"SELECT COUNT(*) FROM estudiantes {where}",
            tuple(parametros)
        )

        return cursor.fetchone()[0]

    finally:
        cursor.close()
        conexion.close()


def obtener_estudiante(id):
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT * FROM estudiantes WHERE id = %s",
            (id,)
        )
        return cursor.fetchone()
    finally:
        cursor.close()
        conexion.close()


def crear_estudiante(nombre, apellido, correo, carrera_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute("""
            INSERT INTO estudiantes
            (nombre, apellido, correo, carrera_id)
            VALUES (%s, %s, %s, %s)
        """, (nombre, apellido, correo, carrera_id))
        conexion.commit()
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()


def actualizar_estudiante(id, nombre, apellido, correo, carrera_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute("""
            UPDATE estudiantes
            SET nombre = %s, apellido = %s,
                correo = %s, carrera_id = %s
            WHERE id = %s
        """, (nombre, apellido, correo, carrera_id, id))
        conexion.commit()
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()


def eliminar_estudiante(id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute(
            "DELETE FROM estudiantes WHERE id = %s",
            (id,)
        )
        conexion.commit()
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()


def obtener_detalle_carrera(id):
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM carreras WHERE id = %s",
            (id,)
        )
        carrera = cursor.fetchone()

        if carrera is None:
            return None

        cursor.execute("""
            SELECT * FROM estudiantes
            WHERE carrera_id = %s
            ORDER BY apellido
        """, (id,))

        carrera["estudiantes"] = cursor.fetchall()
        return carrera

    finally:
        cursor.close()
        conexion.close()