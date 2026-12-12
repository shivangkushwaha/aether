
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
    User,
    Role,
    Permission,
    UserRole,
    RolePermission,
)

from app.core.security import hash_password
fake = Faker("en_IN")
random.seed(42)
Faker.seed(42)


# Development-only default credentials.
# Never use these defaults in production.
DEFAULT_CUSTOMER_PASSWORD = "Aether@12345"
DEFAULT_ADMIN_PASSWORD = "AetherAdmin@2026!"


PERMISSIONS = {
    "customer.read": "View customer information",
    "customer.update": "Update customer information",

    "order.read": "View orders",
    "order.update": "Update order information",

    "ticket.create": "Create support tickets",
    "ticket.read": "View support tickets",
    "ticket.update": "Update support tickets",
    "ticket.assign": "Assign support tickets",
    "ticket.close": "Close support tickets",

    "return.create": "Create return requests",
    "return.read": "View return requests",
    "return.approve": "Approve return requests",
    "return.reject": "Reject return requests",

    "refund.prepare": "Prepare refund requests",
    "refund.read": "View refunds",
    "refund.approve": "Approve refunds",
    "refund.reject": "Reject refunds",
    "refund.execute": "Execute approved refunds",
    "refund.reconcile": "Reconcile refund execution",

    "approval.read": "View approval requests",
    "approval.decide": "Make approval decisions",

    "user.read": "View users",
    "user.create": "Create users",
    "user.update": "Update users",
    "user.deactivate": "Deactivate users",

    "role.read": "View roles",
    "role.create": "Create roles",
    "role.update": "Update roles",
    "role.delete": "Delete roles",
    "role.assign": "Assign roles to users",

    "permission.read": "View permissions",
    "permission.create": "Create permissions",
    "permission.update": "Update permissions",

    "knowledge.read": "View knowledge base",
    "knowledge.create": "Create knowledge documents",
    "knowledge.update": "Update knowledge documents",
    "knowledge.delete": "Delete knowledge documents",

    "agent.run": "Run AI agent",
    "agent.read": "View agent executions",

    "audit.read": "View audit logs",
}


ROLE_DEFINITIONS = {
    "admin": {
        "description": "Full application administration",
        "permissions": list(PERMISSIONS.keys()),
    },

    "customer": {
        "description": "Standard customer access",
        "permissions": [
            "order.read",
            "ticket.create",
            "ticket.read",
            "return.create",
            "return.read",
            "refund.read",
            "customer.read"   
        ],
    },

    "support_agent": {
        "description": "Customer support operations",
        "permissions": [
            "customer.read",
            "order.read",
            "ticket.create",
            "ticket.read",
            "ticket.update",
            "ticket.assign",
            "ticket.close",
            "return.read",
            "refund.prepare",
            "refund.read",
            "approval.read",
        ],
    },

    "refund_reviewer": {
        "description": "Refund review and approval",
        "permissions": [
            "customer.read",
            "order.read",
            "refund.read",
            "refund.approve",
            "refund.reject",
            "approval.read",
            "approval.decide",
        ],
    },

    "fulfillment_agent": {
        "description": "Order fulfillment operations",
        "permissions": [
            "customer.read",
            "order.read",
            "order.update",
        ],
    },
}


async def seed_rbac(db):
    """
    Idempotently seed permissions, roles, role assignments,
    customer user accounts, and the initial admin account.
    """

    now = datetime.now(timezone.utc)

    # 1. Create or update permissions.
    permission_records = {}

    for code, description in PERMISSIONS.items():
        permission = await db.scalar(
            select(Permission).where(Permission.code == code)
        )

        if permission is None:
            permission = Permission(
                id=uuid.uuid4(),
                code=code,
                description=description,
            )
            db.add(permission)
        else:
            permission.description = description

        permission_records[code] = permission

    await db.flush()

    # 2. Create or update roles.
    role_records = {}

    for role_name, definition in ROLE_DEFINITIONS.items():
        role = await db.scalar(
            select(Role).where(Role.name == role_name)
        )

        if role is None:
            role = Role(
                id=uuid.uuid4(),
                name=role_name,
                description=definition["description"],
                is_active=True,
            )
            db.add(role)
        else:
            role.description = definition["description"]
            role.is_active = True

        role_records[role_name] = role

    await db.flush()

    # 3. Ensure every configured role has its permissions.
    # Existing custom assignments are preserved.
    for role_name, definition in ROLE_DEFINITIONS.items():
        role = role_records[role_name]

        for permission_code in definition["permissions"]:
            permission = permission_records[permission_code]

            assignment = await db.get(
                RolePermission,
                {
                    "role_id": role.id,
                    "permission_id": permission.id,
                },
            )

            if assignment is None:
                db.add(
                    RolePermission(
                        role_id=role.id,
                        permission_id=permission.id,
                    )
                )

    await db.flush()

    # 4. Create or update the initial admin account.
    admin_email = "admin@aether.demo"

    admin = await db.scalar(
        select(User).where(User.email == admin_email)
    )

    if admin is None:
        admin = User(
            id=uuid.uuid4(),
            full_name="AETHER Administrator",
            email=admin_email,
            password_hash=hash_password(DEFAULT_ADMIN_PASSWORD),
            user_type="staff",
            is_active=True,
            email_verified_at=now,
        )
        db.add(admin)
        await db.flush()
    else:
        admin.is_active = True

        if not admin.password_hash:
            admin.password_hash = hash_password(
                DEFAULT_ADMIN_PASSWORD
            )

        if not admin.email_verified_at:
            admin.email_verified_at = now

    admin_role = role_records["admin"]

    admin_assignment = await db.get(
        UserRole,
        {
            "user_id": admin.id,
            "role_id": admin_role.id,
        },
    )

    if admin_assignment is None:
        db.add(
            UserRole(
                user_id=admin.id,
                role_id=admin_role.id,
            )
        )

    await db.flush()

    # 5. Link existing customers to shared User accounts.
    customers = (
        await db.scalars(select(Customer))
    ).all()

    customer_role = role_records["customer"]

    for customer in customers:

        user = None

        if customer.user_id:
            user = await db.get(User, customer.user_id)

        if user is None:
            user = await db.scalar(
                select(User).where(User.email == customer.email)
            )

        if user is None:
            user = User(
                id=customer.id,
                full_name=customer.full_name,
                email=customer.email,
                password_hash=(
                    customer.password_hash
                    or hash_password(DEFAULT_CUSTOMER_PASSWORD)
                ),
                user_type="customer",
                is_active=customer.is_active,
                email_verified_at=(
                    customer.email_verified_at or now
                ),
            )
            db.add(user)
            await db.flush()

        else:
            # Synchronize profile information without overwriting
            # existing passwords.
            user.full_name = customer.full_name
            user.is_active = customer.is_active
            user.user_type = "customer"

            if not user.password_hash:
                user.password_hash = (
                    customer.password_hash
                    or hash_password(DEFAULT_CUSTOMER_PASSWORD)
                )

            if not user.email_verified_at:
                user.email_verified_at = (
                    customer.email_verified_at or now
                )

        customer.user_id = user.id

        assignment = await db.get(
            UserRole,
            {
                "user_id": user.id,
                "role_id": customer_role.id,
            },
        )

        if assignment is None:
            db.add(
                UserRole(
                    user_id=user.id,
                    role_id=customer_role.id,
                )
            )

    await db.flush()

    print("RBAC and user seed completed.")
    print(f"Permissions: {len(PERMISSIONS)}")
    print(f"Roles: {len(ROLE_DEFINITIONS)}")
    print(f"Customer accounts synchronized: {len(customers)}")
    print(f"Admin account: {admin_email}")


async def seed_database():
    async with AsyncSessionLocal() as db:

        # Prevent accidental duplicate demo data
        existing = await db.scalar(
            select(Customer).where(
                Customer.email == "customer01@aether.demo"
            )
        )

        if existing:
            # Business demo data already exists.
            # Still synchronize RBAC and user accounts.
            await seed_rbac(db)
            await db.commit()

            print("Demo business data already exists.")
            print("RBAC and user accounts synchronized.")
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
        # Create shared users and assign customer roles.
        await seed_rbac(db)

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
