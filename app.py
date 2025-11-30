from flask import Flask, render_template, request
app=Flask(__name__)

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
            Chocolate("Milk Chocolate",1.5,25),
            Chocolate("Dark Chocolate",2.2,30),
            Chocolate("White Chocolate",2.0,25),
            PremiumChocolate("Hazelnut Desire",3.1,20),
            PremiumChocolate("Dubai Kunafa Chocolate",3.5,15),
            PremiumChocolate("Raspberry Vienna",4.2,10)
        ]
        self.cart=[]

    def low_stock(self):
        return [c for c in self.inventory if c.get_stock() < 3]

store=Inventory()

@app.route("/", methods=['GET','POST'])
def home():
    message=""
    total=sum(c[2] for c in store.cart)
    if request.method=='POST':
        action=request.form.get("action")
        if action=='buy':
            idx=int(request.form["choice"])-1
            qty=int(request.form["qty"])
            chocolate=store.inventory[idx]
            cost=chocolate.sell(qty)

            if cost>0:
                store.cart.append((chocolate.c_name,qty,cost))
                message=f"Added {qty} {chocolate.c_name}  - ₹{cost}"
            else:
                message="Not enough stock!"
                return render_template('index.html',
                                       chocolates=store.inventory,
                                       cart=store.cart,
                                       total=[c[2] for c in store.cart],
                                       low=store.low_stock(),
                                       message=message,
                                       show='buy'
                                       )
        
        elif action=='checkout':
            bought=store.cart.copy()
            bill=total
            store.cart.clear()
            return render_template('index.html',
                               chocolates=store.inventory,
                               cart=[],
                               total=0,
                               low=store.low_stock(),
                               message=f"Check out complete! You paid ₹{bill}",
                               show="checkout")
    return render_template('index.html',
                           chocolates=store.inventory,
                           cart=store.cart,
                           total=total,
                           low=store.low_stock(),
                           message=message,
                           show=request.args.get("show","inventory"))
if __name__=='__main__':
    app.run(debug=True)
    
    


    