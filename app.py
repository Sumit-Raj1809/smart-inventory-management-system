from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3

app = Flask(__name__)
app.secret_key = "sumit_secret"

@app.route("/login", methods=["GET", "POST"])

def login():

    if request.method == "POST":

        username = request.form["username"]

        password = request.form["password"]

        if username == "admin" and password == "admin123":

            session["user"] = username

            flash("Login Successful!")

            return redirect("/")

        else:

            flash("Invalid Credentials")

            return redirect("/login")

    return render_template("login.html")

@app.route("/", methods =["GET","POST"])
def home():
    print("Route Running")

    if "user" not in session:

        return redirect("/login")

    conn = sqlite3.connect("database/products.db")

    cursor = conn.cursor()

    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS products (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   name TEXT,
                   price INTEGER,
                   quantity INTEGER
                   )
                   """)

    if request.method == "POST":

        product_name = request.form["product"]
        product_price = request.form["price"]
        product_quantity = request.form["quantity"]
        request.form["quantity"]

        if(
            product_name ==""
            or product_price ==""
            or product_quantity ==""
        ):
            flash("Please fill all fields!")

            return redirect(url_for("home"))

        cursor.execute(
            "INSERT INTO products (name, price, quantity) VALUES (?, ?, ?)",
            (product_name, product_price, product_quantity)
        )

        conn.commit()

        flash("Product Added Successfully!")
        return redirect(url_for("home"))


    search = request.args.get("search")

    sort = request.args.get("sort")

    order = request.args.get("order")

    min_price = request.args.get("min_price")
    max_price = request.args.get("max_price")

    min_quantity = request.args.get("min_quantity")
    max_quantity = request.args.get("max_quantity")



    query = "SELECT * FROM products"

    params = []
    conditions = []

    if search:

        conditions.append("name LIKE ?")
        params.append('%' + search + '%')
    
    if min_price:

        conditions.append("price >= ?")
        params.append(min_price)

    if max_price:

        conditions.append("price <= ?")
        params.append(max_price)

    if min_quantity:

        conditions.append("quantity >= ?")
        params.append(min_quantity)

    if max_quantity:

        conditions.append("quantity <= ?")
        params.append(max_quantity)
    
    if conditions:
        query += " WHERE "
        query += " AND ".join(conditions)



    allowed_sort_columns = [
        "name",
        "price",
        "quantity"
    ]

    if sort in allowed_sort_columns:

        if order == "desc":

            query += f" ORDER BY {sort} DESC"

        else:

            query += f" ORDER BY {sort} ASC"

    cursor.execute(query, params)

    products = cursor.fetchall()

    product_names = []
    product_quantities = []

    for product in products:
        product_names.append(product[1])
        product_quantities.append(product[3])

    total_products = len(products)

    low_stock = 0;

    for product in products:
        if int(product[3]) < 5:
            low_stock += 1

    conn.close()
    return render_template("index.html",
                            items=products,
                            total_products=total_products,
                            low_stock = low_stock,
                            product_names=product_names,
                            product_quantities=product_quantities
                            )

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    if "user" not in session:

        return redirect("/login")
    conn = sqlite3.connect("database/products.db")

    cursor = conn.cursor()

    if request.method =="POST":

        updated_name = request.form["product"]
        updated_price = request.form["price"]
        updated_quantity = request.form["quantity"]

        cursor.execute(
            """
            UPDATE products
            SET name = ?, price = ?, quantity = ?
            where id = ?
            """,
            (updated_name,
             updated_price,
             updated_quantity,
             id)
        )

        conn.commit()

        flash("Product Updated Successfully!")
        return redirect(url_for("home"))
    
    cursor.execute(
        "SELECT * FROM products where id = ?",
        (id,)
    )

    product = cursor.fetchone()
    conn.close()

    return render_template(
        "edit.html",
        product=product
    )

@app.route("/delete/<int:id>")
def delete(id):
    if "user" not in session:

        return redirect("/login")

    conn = sqlite3.connect("database/products.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM products where id =?",
        (id,)
    )
    conn.commit()
    conn.close()
    flash("Product Deleted Successfully!")
    return redirect(url_for("home"))

app.run(debug = True)