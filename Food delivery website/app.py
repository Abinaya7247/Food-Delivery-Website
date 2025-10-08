from flask import Flask, render_template, request, redirect
from models import db, Restaurant, MenuItem, Order

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///food_delivery.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

@app.before_request
def setup():
    db.create_all()
    if not Restaurant.query.first():
        r1 = Restaurant(name="Spicy Bites")
        r2 = Restaurant(name="Green Bowl")
        db.session.add_all([r1, r2])
        db.session.commit()
        db.session.add_all([
            MenuItem(name="Paneer Tikka", price=180, restaurant_id=r1.id),
            MenuItem(name="Butter Naan", price=40, restaurant_id=r1.id),
            MenuItem(name="Veg Salad", price=120, restaurant_id=r2.id),
            MenuItem(name="Fruit Bowl", price=150, restaurant_id=r2.id),
        ])
        db.session.commit()

@app.route('/')
def index():
    restaurants = Restaurant.query.all()
    return render_template('index.html', restaurants=restaurants)

@app.route('/restaurant/<int:restaurant_id>')
def restaurant(restaurant_id):
    restaurant = Restaurant.query.get_or_404(restaurant_id)
    menu = MenuItem.query.filter_by(restaurant_id=restaurant_id).all()
    return render_template('restaurant.html', restaurant=restaurant, menu=menu)

@app.route('/order/<int:item_id>', methods=['GET', 'POST'])
def order(item_id):
    item = MenuItem.query.get_or_404(item_id)
    if request.method == 'POST':
        customer_name = request.form['name']
        address = request.form['address']
        order = Order(customer_name=customer_name, address=address, item_id=item.id)
        db.session.add(order)
        db.session.commit()
        return f"<h2>Order placed for {item.name}!</h2><p>Thank you, {customer_name}. Your food will be delivered to {address}.</p><a href='/'>Back to Home</a>"
    return render_template('order.html', item=item)

if __name__ == '__main__':
    app.run(debug=True)
