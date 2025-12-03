from flask import Flask, render_template, request, redirect, session, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
import os
app=Flask(__name__, static_folder='static', template_folder='templates')
app.secret_key="chocolate_store@1003"


def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="admin",
        database="chocolate_store"
    )

class Chocolate:
    def __init__(self,name,price,stock):
        self.c_name=name
        self.c_price=price
        self._stock=stock

    def get_stock(self):
        return self._stock
    
    def sell(self,qty):
        if self._stock>=qty:
            self._stock-=qty
            return self.c_price * qty
        return 0
    
class PremiumChocolate(Chocolate):
    def __init__(self, name, price, stock):
        super().__init__(name, price*2.0, stock)
    
    def sell(self,qty):
        return super().sell(qty)

class Inventory:
    def __init__(self):
        self.inventory=[
            Chocolate("Milk Chocolate",1.5,105),
            Chocolate("Dark Chocolate",2.2,130),
            Chocolate("White Chocolate",2.0,125),
            Chocolate("Caramel Melts",2.1,155),
            PremiumChocolate("Spicy Desire",3.1,80),
            PremiumChocolate("Chocolate Pinata",3.5,75),
            PremiumChocolate("Raspberry Vienna",4.2,70),
            PremiumChocolate("Belgium Truffles",4.5,75)
        ]
        self.cart=[]

    def low_stock(self):
        return [c for c in self.inventory if c.get_stock() < 3]

store=Inventory()

@app.route("/signup",methods=['GET','POST'])
def signup():
    message =""
    if request.method=='POST':
        username=request.form["username"]
        email=request.form["email"]
        password=request.form["password"]
        hashed=generate_password_hash(password)
        try:
            db=get_db()
            cursor=db.cursor()
            cursor.execute("INSERT INTO users (username,email,password) values (%s,%s,%s)",(username,email,hashed))
            db.commit()
            cursor.close()
            db.close()
            return redirect("/login")
        except:
            message="User already exists or DB error"
    return render_template("signup.html",message=message)

@app.route("/login", methods=['GET','POST'])
def login():
    message=""
    if request.method=='POST':
        email=request.form["email"]
        password=request.form["password"]
        db=get_db()
        cursor=db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM USERS WHERE email=%s",(email,))
        user=cursor.fetchone()
        cursor.close()
        db.close()
        if user and check_password_hash(user["password"],password):
            session["user_id"]=user["id"]
            session["username"]=user["username"]
            return redirect('/inventory')
        else:
            message="Invalid username or password"
    return render_template("login.html",message=message)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# @app.route("/admin_login",methods=['GET','POST'])
# def admin_login():
#     if request.method=='POST':
#         username=request.form["username"]
#         password=request.form["password"]
#         if username=="admin" and password=="admin123":
#             session["admin"]=True
#             return redirect(url_for("admin_dashboard"))
#         else:
#             flash("Invalid credentials!")
#     return render_template("admin_login.html")

# @app.route("/admin_logout")
# def admin_logout():
#     session.pop("admin",None)
#     return redirect(url_for("admin_login"))

# @app.route("/admin_dashboard")
# def admin_dashboard():
#     if "admin" not in session:
#         return redirect(url_for("admin_login"))
#     db=get_db()
#     cursor=db.cursor(dictionary=True)
#     cursor.execute("SELECT * FROM chocolates")
#     chocolates=cursor.fetchall()
#     db.close()
#     return render_template("admin_dashboard.html",chocolates=chocolates)



@app.route("/",methods=['GET','POST'])
def home():
    return render_template("index.html")

@app.route("/inventory")
def inventory():
    if "user_id" not in session:
        return redirect("/login")

    return render_template(
        "inventory.html",
        chocolates=store.inventory,
        low=store.low_stock()
    )


@app.route("/buy", methods=["GET", "POST"])
def buy():
    if "user_id" not in session:
        return redirect("/login")

    message = ""

    if request.method == "POST":
        idx = int(request.form["choice"]) - 1
        qty = int(request.form["qty"])
        chocolate = store.inventory[idx]

        cost = chocolate.sell(qty)
        if cost > 0:
            store.cart.append((chocolate.c_name, qty, cost))
            message = f"Added {qty} {chocolate.c_name} - ₹{cost}"
        else:
            message = "Not enough stock!"

    return render_template(
        "buy.html",
        chocolates=store.inventory,
        message=message
    )


@app.route("/cart")
def cart():
    if "user_id" not in session:
        return redirect("/login")

    total = sum(c[2] for c in store.cart)

    return render_template(
        "cart.html",
        cart=store.cart,
        total=total
    )


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    if "user_id" not in session:
        return redirect("/login")

    total = sum(c[2] for c in store.cart)

    if request.method == "POST":
        store.cart.clear()
        return render_template("checkout.html", bill=total, done=True)

    return render_template("checkout.html", bill=total, done=False)

if __name__=='__main__':
    app.run(debug=True)
    
    


    