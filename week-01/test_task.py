
# Define the function with two parameters
## Output: convert str 12

# Write a function format_rupees(amount) that returns text such as Rs 12,800.
# Test it with 12800, 999 and 1250000.
# Then use it to print Noor Foods owes Rs 11,520.

def format_rupees(amount):
   return f"Rs {amount:,.0f}"

# Test the function with 12800, 999, and 1250000
print(format_rupees(12800))     # Output: Rs 12,800
print(format_rupees(999))       # Output: Rs 999
print(format_rupees(1250000))   # Output: Rs 1,250,000

print(f"Noor Foods owes {format_rupees(11520)}")

#  Write add_tax(subtotal, rate=0.18). The rate=0.18 part is a default value:
# it's used when you don't pass a rate. Check that add_tax(7200) returns 8496.0
# and add_tax(7200, 0.05) returns 7560.0. Now write a second version that uses print()
# instead of return, store its result in a variable and print the variable. What do you get, and why?

def add_tax(subtotal, rate=0.18):
    taxtotal = subtotal * rate
    total = subtotal + taxtotal
    return total
print(add_tax(7200))

# Write shipping_charge(weight_kg, city) that returns the charge as a number: Rs 200 for Karachi,
# Lahore and Islamabad, Rs 350 for every other city, and double that when the weight is over 5 kg.
# Clean the city inside the function, so " karachi " counts as Karachi. Call it for at least four combinations,
# including exactly 5 kg, and print each result with your format_rupees() function, for example Shipping to Karachi:
# Rs 200. If you solved Demo 4, problem 4, add its free-shipping rule as a third parameter, order_total.


def shipping_charge(weight_kg, city):
    clean_city = city.strip().title()
    if clean_city in ("Karachi", "Lahore", "Islamabad"):
        charge = 200
    else:
        charge = 350
    if weight_kg > 5:
        charge *= 2
    return charge

print(f"Shipping to Karachi: {format_rupees(shipping_charge(5, 'Karachi'))}")
print(f"Shipping to Lahore: {format_rupees(shipping_charge(5, 'Lahore'))}")
print(f"Shipping to Islamabad: {format_rupees(shipping_charge(6, 'Islamabad'))}")
print(f"Shipping to Peshawar: {format_rupees(shipping_charge(3, 'Peshawar'))}")
# Write total_by_status(orders, status) that returns the total amount of all orders with the given status.
# Test it with the orders list from Demo 4, problem 5.


# Write total_by_status(orders, status) that takes a list of order dictionaries and a status,
# and returns the sum of the totals with that status. Using the orders list from Demo 5, check that
# # "delivered" gives 6800, "pending" gives 12800 and "cancelled" gives 0.
def total_by_status(orders, status):
    total = 0
    for order in orders:
        if order["status"] == status:
            total += order["total"]
    return total

orders = [
    {"status": "delivered", "total": 6800},
    {"status": "pending", "total": 12800},
]
print(total_by_status(orders, "delivered"))


# Take your reorder report from Demo 5, problem 5, and split it into three small functions:

# needs_reorder(product) returns True or False
# reorder_quantity(product) returns how many to order
# reorder_cost(product) returns the cost of that order, using reorder_quantity()
#Rewrite the loop so it uses these functions, and check you still get the same lines and the
# same total (Rs 8,920). Write a comment explaining one way the new version is easier to read, test or change than the old one.


def needs_reorder(product):
    if product["stock"] < 10:
        return True
    else:
        return False

def reorder_quantity(product):
    if needs_reorder(product):
        return 2 * product["reorder_level"] - product["stock"]
    return 0

def reorder_cost(product):
    quantity = reorder_quantity(product)
    cost = quantity * product["unit_price"]
    return cost

# Inventory used by the reorder report.
products = [
    {"name": "Rice", "stock": 5, "reorder_level": 10, "unit_price": 400},
    {"name": "Flour", "stock": 8, "reorder_level": 10, "unit_price": 200},
    {"name": "Oil", "stock": 7, "reorder_level": 10, "unit_price": 40},
]

# Keeping the calculations in small functions makes them easier to test or change.
reorder_total = 0
for product in products:
        if needs_reorder(product):
            quantity = reorder_quantity(product)
            cost = reorder_cost(product)
            reorder_total += cost
            print(f"Reorder {quantity} x {product['name']} ({format_rupees(cost)})")
if reorder_total == 0:
    print("All stock OK")
print(f"Total cost: {format_rupees(reorder_total)}")
