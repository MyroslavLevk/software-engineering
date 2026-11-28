class InventoryOrderProcessor:
    def process_order(self, order, payment_type):
        # 1. Валідація замовлення на поповнення складу
        if len(order.items) == 0:
            raise Exception("Order is empty")

        # 2. Розрахунок знижки постачальника за типом контракту (порушення OCP)
        discount = 0
        if order.contract_type == "VIP":
            discount = 0.2
        elif order.contract_type == "Standard":
            discount = 0.05

        total = sum(item.price for item in order.items) * (1 - discount)

        # 3. Оплата постачальнику (порушення OCP та DIP)
        if payment_type == "CreditCard":
            print(f"Processing credit card payment for {total}")
            # Stripe API call...
        elif payment_type == "Crypto":
            print(f"Processing crypto payment for {total}")
            # Coinbase API call...

        # 4. Збереження в базу (порушення SRP та DIP)
        print(f"Saving restock order {order.id} to MySQL Database...")

        # 5. Відправка повідомлення менеджеру складу (порушення SRP)
        print(f"Sending Email to {order.manager_email}: Restock order is processed.")
