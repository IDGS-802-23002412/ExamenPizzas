from wtforms import Form
from wtforms import StringField, IntegerField, SelectField, SelectMultipleField, DateField
from wtforms import validators
from wtforms.widgets import ListWidget, CheckboxInput


class MultiCheckboxField(SelectMultipleField):
    widget = ListWidget(prefix_label=False)
    option_widget = CheckboxInput()


class PedidoForm(Form):

    nombre = StringField('Nombre', [
        validators.DataRequired(message='El campo es requerido'),
        validators.Length(max=100)
    ])

    direccion = StringField('Direccion', [
        validators.Length(max=200)
    ])

    telefono = StringField('Telefono', [
        validators.Length(max=20)
    ])

    tamano = SelectField('Tamaño Pizza',
        choices=[('Chica',   'Chica $40'),('Mediana', 'Mediana $80'),('Grande',  'Grande $120'),],
        validators=[validators.DataRequired(message='Seleccione un tamaño')]
    )

    ingredientes = MultiCheckboxField('Ingredientes',
        choices=[('jamon','Jamon $10'),('pina','Piña $10'),('champinones','Champiñones $10'),
    ])

    numPizzas = IntegerField('Num. de Pizzas', [
        validators.DataRequired(message='El campo es requerido'),
        validators.NumberRange(min=1, message='Ingrese una cantidad válida')
    ])