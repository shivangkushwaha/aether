
import asyncio
import random
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from faker import Faker
from sqlalchemy import select

from app.db.database import AsyncSessionLocal
from app.db.models import (
    Customer,
    Product,
    Order,
    OrderItem,
    Payment,
    Shipment,
    SupportTicket,
    ReturnRequest,
    Refund,
)

fake = Faker("en_IN")
random.seed(42)
Faker.seed(42)


async def seed_database():
    async with AsyncSessionLocal() as db:

        # Prevent accidental duplicate demo data
        existing = await db.scalar(
            select(Customer).where(
                Customer.email == "customer01@aether.demo"
            )
        )

        if existing:
            print("Demo data already exists. Skipping seed.")
            return

        customers = []
        for i in range(1, 21):
            customers.append(
                Customer(
                    id=uuid.uuid4(),
                    full_name=fake.name(),
                    email=f"customer{i:02d}@aether.demo",
                    phone=fake.phone_number()[:20],
                    is_active=True,
                )
            )

        products = [
            Product(
                id=uuid.uuid4(),
                sku=f"AETHER-{i:03d}",
                name=name,
                description=f"Demo product: {name}",
                price=Decimal(str(price)),
                stock_quantity=random.randint(5, 100),
                is_active=True,
            )
            for i, (name, price) in enumerate([
                ("Wireless Headphones", 2499),
                ("Bluetooth Speaker", 1999),
                ("Smart Watch", 4999),
                ("USB-C Charger", 799),
                ("Laptop Backpack", 1599),
                ("Mechanical Keyboard", 3499),
                ("Wireless Mouse", 999),
                ("Power Bank", 1799),
                ("HD Webcam", 2299),
                ("Gaming Headset", 2999),
            ], start=1)
        ]

        db.add_all(customers)
        db.add_all(products)
        await db.flush()

        orders = []
        order_items = []
        payments = []
        shipments = []
        tickets = []
        returns = []
        refunds = []

        order_statuses = [
            "pending", "processing", "shipped",
            "delivered", "cancelled"
        ]

        payment_statuses = [
            "successful", "successful", "successful",
            "pending", "failed"
        ]

        shipment_statuses = [
            "processing", "in_transit", "out_for_delivery",
            "delivered"
        ]

        for i in range(1, 31):
            customer = random.choice(customers)
            selected_products = random.sample(
                products, random.randint(1, 3)
            )

            order_id = uuid.uuid4()
            total = Decimal("0.00")

            for product in selected_products:
                quantity = random.randint(1, 2)
                unit_price = product.price
                total += unit_price * quantity

                order_items.append(
                    OrderItem(
                        id=uuid.uuid4(),
                        order_id=order_id,
                        product_id=product.id,
                        quantity=quantity,
                        unit_price=unit_price,
                    )
                )

            order_status = random.choice(order_statuses)

            orders.append(
                Order(
                    id=order_id,
                    order_number=f"AETH-2026-{i:04d}",
                    customer_id=customer.id,
                    status=order_status,
                    total_amount=total,
                    created_at=datetime.now(timezone.utc)
                    - timedelta(days=random.randint(1, 60)),
                )
            )

            payment_id = uuid.uuid4()
            payment_status = random.choice(payment_statuses)

            payments.append(
                Payment(
                    id=payment_id,
                    order_id=order_id,
                    amount=total,
                    currency="INR",
                    payment_method=random.choice(
                        ["UPI", "card", "net_banking", "COD"]
                    ),
                    status=payment_status,
                    provider_reference=f"PAY-{uuid.uuid4().hex[:16]}",
                )
            )

            shipments.append(
                Shipment(
                    id=uuid.uuid4(),
                    order_id=order_id,
                    carrier=random.choice(
                        ["Delhivery", "Blue Dart", "DTDC", "Ecom Express"]
                    ),
                    tracking_number=f"TRK-{uuid.uuid4().hex[:12]}",
                    status=random.choice(shipment_statuses),
                    estimated_delivery=datetime.now(timezone.utc)
                    + timedelta(days=random.randint(1, 7)),
                )
            )

            if i % 3 == 0:
                tickets.append(
                    SupportTicket(
                        id=uuid.uuid4(),
                        customer_id=customer.id,
                        subject=random.choice([
                            "Order delivery delayed",
                            "Payment status inquiry",
                            "Product replacement request",
                            "Refund not received",
                        ]),
                        description=fake.sentence(nb_words=15),
                        status=random.choice(
                            ["open", "in_progress", "resolved"]
                        ),
                        priority=random.choice(
                            ["low", "medium", "high"]
                        ),
                    )
                )

            if i % 10 == 0:
                returns.append(
                    ReturnRequest(
                        id=uuid.uuid4(),
                        order_id=order_id,
                        customer_id=customer.id,
                        reason="Customer requested a product return",
                        status="requested",
                    )
                )

        db.add_all(orders)
        db.add_all(order_items)
        db.add_all(payments)
        db.add_all(shipments)
        db.add_all(tickets)
        db.add_all(returns)

        await db.flush()

        # Seed a few refund records against successful payments
        successful_payments = [
            payment for payment in payments
            if payment.status == "successful"
        ]

        for payment in successful_payments[:3]:
            refunds.append(
                Refund(
                    id=uuid.uuid4(),
                    order_id=payment.order_id,
                    payment_id=payment.id,
                    amount=payment.amount,
                    reason="Demo refund request",
                    status="pending",
                    idempotency_key=f"SEED-{uuid.uuid4().hex}",
                )
            )

        db.add_all(refunds)
        await db.commit()

        print("AETHER demo data seeded successfully!")
        print(f"Customers: {len(customers)}")
        print(f"Products: {len(products)}")
        print(f"Orders: {len(orders)}")
        print(f"Order items: {len(order_items)}")
        print(f"Payments: {len(payments)}")
        print(f"Shipments: {len(shipments)}")
        print(f"Support tickets: {len(tickets)}")
        print(f"Return requests: {len(returns)}")
        print(f"Refunds: {len(refunds)}")


if __name__ == "__main__":
    asyncio.run(seed_database())
