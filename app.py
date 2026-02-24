from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# ─────────────────────────────────────────
# BASE DE DATOS
# ─────────────────────────────────────────
def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS medicamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            cantidad INTEGER NOT NULL,
            precio REAL NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS proveedores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            telefono TEXT NOT NULL,
            direccion TEXT NOT NULL,
            productos TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

init_db()


def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


# ─────────────────────────────────────────
# LOGIN
# ─────────────────────────────────────────
@app.route("/")
def login():
    return render_template("index.html")


@app.route("/validar_login", methods=["POST"])
def validar_login():
    nombre = request.form["nombre"]
    cedula = request.form["cedula"]
    password = request.form["password"]

    if cedula == "1027662591" and password == "admin":
        return redirect(url_for("seleccion", usuario=nombre))
    else:
        return "❌ Datos incorrectos. <a href='/'>Volver</a>"


@app.route("/seleccion")
def seleccion():
    usuario = request.args.get("usuario", "")
    return render_template("seleccion.html", usuario=usuario)


# ─────────────────────────────────────────
# INVENTARIO - CRUD
# ─────────────────────────────────────────
@app.route("/inventario")
def inventario():
    conn = get_db()
    lista = conn.execute("SELECT * FROM medicamentos").fetchall()
    conn.close()
    return render_template("inventario.html", lista=lista)


@app.route("/agregar", methods=["POST"])
def agregar():
    nombre = request.form["nombre"]
    cantidad = request.form["cantidad"]
    precio = request.form["precio"]
    conn = get_db()
    conn.execute("INSERT INTO medicamentos (nombre, cantidad, precio) VALUES (?, ?, ?)",
                 (nombre, cantidad, precio))
    conn.commit()
    conn.close()
    return redirect(url_for("inventario"))


@app.route("/editar/<int:id>")
def editar(id):
    conn = get_db()
    med = conn.execute("SELECT * FROM medicamentos WHERE id = ?", (id,)).fetchone()
    conn.close()
    return render_template("editar.html", med=med)


@app.route("/actualizar/<int:id>", methods=["POST"])
def actualizar(id):
    nombre = request.form["nombre"]
    cantidad = request.form["cantidad"]
    precio = request.form["precio"]
    conn = get_db()
    conn.execute("UPDATE medicamentos SET nombre = ?, cantidad = ?, precio = ? WHERE id = ?",
                 (nombre, cantidad, precio, id))
    conn.commit()
    conn.close()
    return redirect(url_for("inventario"))


@app.route("/eliminar/<int:id>")
def eliminar(id):
    conn = get_db()
    conn.execute("DELETE FROM medicamentos WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("inventario"))


# ─────────────────────────────────────────
# PROVEEDORES - CRUD
# ─────────────────────────────────────────
@app.route("/proveedores")
def proveedores():
    conn = get_db()
    lista = conn.execute("SELECT * FROM proveedores").fetchall()
    conn.close()
    return render_template("proveedores.html", lista=lista)


@app.route("/agregar_proveedor", methods=["POST"])
def agregar_proveedor():
    nombre = request.form["nombre"]
    telefono = request.form["telefono"]
    direccion = request.form["direccion"]
    productos = request.form["productos"]
    conn = get_db()
    conn.execute("INSERT INTO proveedores (nombre, telefono, direccion, productos) VALUES (?, ?, ?, ?)",
                 (nombre, telefono, direccion, productos))
    conn.commit()
    conn.close()
    return redirect(url_for("proveedores"))


@app.route("/editar_proveedor/<int:id>")
def editar_proveedor(id):
    conn = get_db()
    prov = conn.execute("SELECT * FROM proveedores WHERE id = ?", (id,)).fetchone()
    conn.close()
    return render_template("editar_proveedor.html", prov=prov)


@app.route("/actualizar_proveedor/<int:id>", methods=["POST"])
def actualizar_proveedor(id):
    nombre = request.form["nombre"]
    telefono = request.form["telefono"]
    direccion = request.form["direccion"]
    productos = request.form["productos"]
    conn = get_db()
    conn.execute("UPDATE proveedores SET nombre = ?, telefono = ?, direccion = ?, productos = ? WHERE id = ?",
                 (nombre, telefono, direccion, productos, id))
    conn.commit()
    conn.close()
    return redirect(url_for("proveedores"))


@app.route("/eliminar_proveedor/<int:id>")
def eliminar_proveedor(id):
    conn = get_db()
    conn.execute("DELETE FROM proveedores WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("proveedores"))


# ─────────────────────────────────────────
# REPORTES
# ─────────────────────────────────────────
@app.route("/reportes")
def reportes():
    conn = get_db()
    poco_stock = conn.execute(
        "SELECT * FROM medicamentos WHERE cantidad < 10 ORDER BY cantidad ASC"
    ).fetchall()
    conn.close()
    return render_template("reportes.html", poco_stock=poco_stock)


# ─────────────────────────────────────────
# INICIAR
# ─────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True)