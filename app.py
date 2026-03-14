from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_wtf.csrf import CSRFProtect
from config import DevelopmentConfig
from datetime import date

import forms
from models import db, Cliente, Pedido, Pizza, DetallePedido

app = Flask(__name__)
app.config.from_object(DevelopmentConfig)

csrf = CSRFProtect()
csrf.init_app(app)
db.init_app(app)

precio_tamanio = {'Chica': 40, 'Mediana': 80, 'Grande': 120}
precio_ing = 10


@app.route('/', methods=['GET', 'POST'])
def index():

    form = forms.PedidoForm(request.form)
    carrito = session.get('carrito', [])

    if request.method == 'POST':

        accion = request.form.get('accion')

        if accion == 'agregar' and form.validate():

            precio = precio_tamanio.get(form.tamano.data, 0) + len(form.ingredientes.data) * precio_ing
            subtotal = precio * form.numPizzas.data

            pizza = {
                'tamano': form.tamano.data,
                'ingredientes': form.ingredientes.data,
                'cantidad': form.numPizzas.data,
                'subtotal': subtotal
            }

            carrito.append(pizza)
            session['carrito'] = carrito
            session.modified = True

            session['cliente'] = {
                'nombre': form.nombre.data,
                'direccion': form.direccion.data,
                'telefono': form.telefono.data,
            }

            return redirect(url_for('index'))

    hoy = date.today()
    ventas = db.session.query(Pedido, Cliente).join(Cliente).filter(db.func.date(Pedido.fecha) == hoy).all()
    total_dia = sum(float(p.total or 0) for p, _ in ventas)

    cliente_data = session.get('cliente', {})
    if cliente_data and not form.nombre.data:
        form.nombre.data = cliente_data.get('nombre', '')
        form.direccion.data = cliente_data.get('direccion', '')
        form.telefono.data = cliente_data.get('telefono', '')

    return render_template('index.html', form=form, carrito=carrito, ventas=ventas, total_dia=total_dia)


@app.route('/terminar', methods=['POST'])
def terminar():

    carrito = session.get('carrito', [])
    cliente_data = session.get('cliente', {})

    if not carrito:
        return redirect(url_for('index'))

    cliente = Cliente(
        nombre = cliente_data.get('nombre', ''),
        direccion = cliente_data.get('direccion', ''),
        telefono = cliente_data.get('telefono', '')
    )

    db.session.add(cliente)
    db.session.commit()

    total = sum(item['subtotal'] for item in carrito)

    pedido = Pedido(
        id_cliente = cliente.id_cliente,
        fecha = date.today(),
        total = total
    )

    db.session.add(pedido)
    db.session.commit() 

    for item in carrito:

        pizza = Pizza(
            tamano = item['tamano'],
            ingredientes = ', '.join(item['ingredientes']) if item['ingredientes'] else '',
            precio = item['subtotal']
        )

        db.session.add(pizza)
        db.session.commit() 

        detalle = DetallePedido(
            id_pedido = pedido.id_pedido,
            id_pizza = pizza.id_pizza,
            cantidad = item['cantidad'],
            subtotal = item['subtotal']
        )

        db.session.add(detalle)

    db.session.commit() 

    session['carrito'] = []
    session.modified = True
    session.pop('cliente', None)

    return redirect(url_for('index'))

@app.route('/quitar', methods=['POST'])
def quitar():

    carrito = session.get('carrito', [])

    if carrito:
        carrito.pop()
        session['carrito'] = carrito
        session.modified = True

    return redirect(url_for('index'))


@app.route('/ventas_dia', methods=['GET', 'POST'])
def ventas_dia():

    dia = request.form.get('dia', '')

    query = db.session.query(Pedido, Cliente).join(Cliente)

    if dia:
        query = query.filter(db.func.dayofweek(Pedido.fecha) == int(dia))

    ventas = query.all()
    total_dia = sum(float(p.total or 0) for p, _ in ventas)

    return render_template('ventasDia.html', ventas=ventas, total_dia=total_dia, dia_seleccionado=dia)


@app.route('/ventas_mes', methods=['GET', 'POST'])
def ventas_mes():

    mes = request.form.get('mes', '')

    query = db.session.query(Pedido, Cliente).join(Cliente)

    if mes:
        query = query.filter(db.extract('month', Pedido.fecha) == int(mes))

    ventas = query.all()
    total_mes = sum(float(p.total or 0) for p, _ in ventas)

    return render_template('ventasMes.html', ventas=ventas, total_mes=total_mes, mes_seleccionado=mes)

if __name__ == '__main__': 
    csrf.init_app(app) 
    with app.app_context(): 
        db.create_all() 
    app.run(debug=True)