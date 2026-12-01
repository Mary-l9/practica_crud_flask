from flask import (Flask, render_template, request,redirect, url_for, flash, abort)
import re
import db

app = Flask(__name__)
app.secret_key = "clave_secreta_practica_flask"

# PAGINA PRINCIPAL
@app.route("/")
def inicio():
    return redirect(url_for("listar_carreras"))

# CARRERAS
@app.route("/carreras")
def listar_carreras():
    carreras = db.listar_carreras()
    return render_template(
        "carreras/lista.html",
        carreras=carreras
    )

@app.route("/carreras/nueva", methods=["GET", "POST"])
def crear_carrera():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        descripcion = request.form.get("descripcion", "").strip()

        if not nombre:
            flash("El nombre de la carrera es obligatorio.", "danger")
            return render_template(
                "carreras/form.html",
                carrera=request.form
            )

        if len(nombre) > 100 or len(descripcion) > 255:
            flash("Se superó la longitud máxima permitida.", "danger")
            return render_template(
                "carreras/form.html",
                carrera=request.form
            )

        try:
            db.crear_carrera(nombre, descripcion)
            flash("Carrera creada correctamente.", "success")
            return redirect(url_for("listar_carreras"))

        except Exception:
            flash("Error: el nombre de la carrera ya existe o ocurrió un problema.", "danger")

            return render_template(
                "carreras/form.html",
                carrera=request.form
            )

    return render_template("carreras/form.html", carrera={})

@app.route("/carreras/<int:id>/editar", methods=["GET", "POST"])
def editar_carrera(id):
    carrera = db.obtener_carrera(id)

    if carrera is None:
        abort(404)

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        descripcion = request.form.get("descripcion", "").strip()

        if not nombre:
            flash("El nombre es obligatorio.", "danger")
            return render_template(
                "carreras/form.html",
                carrera=request.form
            )

        if len(nombre) > 100 or len(descripcion) > 255:
            flash("Se superó la longitud máxima permitida.", "danger")
            return render_template(
                "carreras/form.html",
                carrera=request.form
            )

        try:
            db.actualizar_carrera(id, nombre, descripcion)
            flash("Carrera actualizada correctamente.", "success")
            return redirect(url_for("listar_carreras"))

        except Exception:
            flash("Error: el nombre ya está registrado.", "danger")
            return render_template(
                "carreras/form.html",
                carrera=request.form
            )

    return render_template("carreras/form.html", carrera=carrera)

@app.route("/carreras/<int:id>/eliminar", methods=["POST"])
def eliminar_carrera(id):
    carrera = db.obtener_carrera(id)

    if carrera is None:
        abort(404)

    try:
        resultado = db.eliminar_carrera(id)

        if resultado:
            flash("Carrera eliminada correctamente.", "success")
        else:
            flash(
                "No se puede eliminar: la carrera tiene estudiantes.",
                "warning"
            )

    except Exception:
        flash("Ocurrió un error al eliminar la carrera.", "danger")

    return redirect(url_for("listar_carreras"))

@app.route("/carreras/<int:id>")
def detalle_carrera(id):
    carrera = db.obtener_detalle_carrera(id)

    if carrera is None:
        abort(404)

    return render_template(
        "carreras/detalle.html",
        carrera=carrera
    )

# ESTUDIANTES
@app.route("/estudiantes")
def listar_estudiantes():
    busqueda = request.args.get("buscar", "").strip()
    carrera_id = request.args.get("carrera_id", "").strip()

    try:
        pagina = max(1, int(request.args.get("pagina", 1)))
    except ValueError:
        pagina = 1

    if carrera_id:
        try:
            carrera_id = int(carrera_id)
        except ValueError:
            carrera_id = None

    por_pagina = 5

    total = db.contar_estudiantes(busqueda, carrera_id)
    total_paginas = (total + por_pagina - 1) // por_pagina

    if total_paginas > 0:
        pagina = min(pagina, total_paginas)
    else:
        pagina = 1

    estudiantes = db.listar_estudiantes(
        busqueda,
        carrera_id,
        pagina,
        por_pagina
    )

    carreras = db.obtener_todas_carreras()

    return render_template(
        "estudiantes/lista.html",
        estudiantes=estudiantes,
        carreras=carreras,
        busqueda=busqueda,
        carrera_seleccionada=carrera_id,
        pagina=pagina,
        total_paginas=total_paginas
    )

@app.route("/estudiantes/nuevo", methods=["GET", "POST"])
def crear_estudiante():
    carreras = db.obtener_todas_carreras()

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        apellido = request.form.get("apellido", "").strip()
        correo = request.form.get("correo", "").strip()
        carrera_id = request.form.get("carrera_id", "").strip()

        errores = []

        if not nombre or not apellido or not correo or not carrera_id:
            errores.append("Todos los campos son obligatorios.")

        if len(nombre) > 80 or len(apellido) > 80 or len(correo) > 120:
            errores.append("Se superó la longitud máxima permitida.")

        if correo and not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+", correo
        ):
            errores.append("El correo electrónico no tiene un formato válido.")

        carrera = None
        if carrera_id:
            try:
                carrera = db.obtener_carrera(int(carrera_id))
            except ValueError:
                carrera = None

            if carrera is None:
                errores.append("La carrera seleccionada no existe.")

        if errores:
            for error in errores:
                flash(error, "danger")

            return render_template(
                "estudiantes/form.html",
                estudiante=request.form,
                carreras=carreras
            )

        try:
            db.crear_estudiante(
                nombre, apellido, correo, int(carrera_id)
            )
            flash("Estudiante creado correctamente.", "success")
            return redirect(url_for("listar_estudiantes"))

        except Exception:
            flash(
                "Error: el correo ya está registrado o ocurrió un problema.",
                "danger"
            )
            return render_template(
                "estudiantes/form.html",
                estudiante=request.form,
                carreras=carreras
            )

    return render_template(
        "estudiantes/form.html",
        estudiante={},
        carreras=carreras
    )

@app.route("/estudiantes/<int:id>/editar", methods=["GET", "POST"])
def editar_estudiante(id):
    estudiante = db.obtener_estudiante(id)

    if estudiante is None:
        abort(404)

    carreras = db.obtener_todas_carreras()

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        apellido = request.form.get("apellido", "").strip()
        correo = request.form.get("correo", "").strip()
        carrera_id = request.form.get("carrera_id", "").strip()

        errores = []

        if not nombre or not apellido or not correo or not carrera_id:
            errores.append("Todos los campos son obligatorios.")

        if len(nombre) > 80 or len(apellido) > 80 or len(correo) > 120:
            errores.append("Se superó la longitud máxima permitida.")

        if correo and not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+", correo
        ):
            errores.append("El correo electrónico no es válido.")

        carrera = None
        if carrera_id:
            try:
                carrera = db.obtener_carrera(int(carrera_id))
            except ValueError:
                carrera = None

            if carrera is None:
                errores.append("La carrera seleccionada no existe.")

        if errores:
            for error in errores:
                flash(error, "danger")

            return render_template(
                "estudiantes/form.html",
                estudiante=request.form,
                carreras=carreras
            )

        try:
            db.actualizar_estudiante(
                id, nombre, apellido, correo, int(carrera_id)
            )
            flash("Estudiante actualizado correctamente.", "success")
            return redirect(url_for("listar_estudiantes"))

        except Exception:
            flash(
                "Error: el correo ya está registrado o ocurrió un problema.",
                "danger"
            )
            return render_template(
                "estudiantes/form.html",
                estudiante=request.form,
                carreras=carreras
            )

    return render_template(
        "estudiantes/form.html",
        estudiante=estudiante,
        carreras=carreras
    )

@app.route("/estudiantes/<int:id>/eliminar", methods=["POST"])
def eliminar_estudiante(id):
    estudiante = db.obtener_estudiante(id)

    if estudiante is None:
        abort(404)

    try:
        db.eliminar_estudiante(id)
        flash("Estudiante eliminado correctamente.", "success")
    except Exception:
        flash("Error al eliminar el estudiante.", "danger")

    return redirect(url_for("listar_estudiantes"))

# ERROR 404
@app.errorhandler(404)
def pagina_no_encontrada(error):
    return render_template("404.html"), 404

# EJECUTAR APLICACION
if __name__ == "__main__":
    app.run(debug=True)