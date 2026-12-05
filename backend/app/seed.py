import asyncio
import random
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from database.db import AsyncSessionLocal
from models.models import (
    User,
    Customer,
    Order,
    Payment,
    Refund,
    Return,
    Case,
    CaseStatus,
    CasePriority,
    CaseCategory,
)

from helpers.id_generator import generate_id_code


# ============================================================
# CONFIGURATION
# ============================================================

NUM_USERS = 20
NUM_CUSTOMERS = 200
NUM_ORDERS = 300
NUM_REFUNDS = 50
NUM_RETURNS = 50


# ============================================================
# COMPANY USERS
# ============================================================

USERS = [
    ("Alice Martin", "alice@cortora.com", "support_agent"),
    ("Marco Rossi", "marco@cortora.com", "support_manager"),
    ("Sarah Chen", "sarah@cortora.com", "operations_admin"),
    ("Thomas Bernard", "thomas@cortora.com", "support_agent"),
    ("Sophie Laurent", "sophie@cortora.com", "support_agent"),
    ("Luca Bianchi", "luca@cortora.com", "operations_admin"),
    ("Emma Wilson", "emma@cortora.com", "support_agent"),
    ("James Anderson", "james@cortora.com", "support_manager"),
    ("Olivia Taylor", "olivia@cortora.com", "support_agent"),
    ("Daniel Martin", "daniel@cortora.com", "operations_admin"),
    ("Chloe Dubois", "chloe@cortora.com", "support_agent"),
    ("Matteo Romano", "matteo@cortora.com", "support_agent"),
    ("Emily Johnson", "emily@cortora.com", "support_agent"),
    ("Lucas Moreau", "lucas@cortora.com", "support_manager"),
    ("Anna Müller", "anna@cortora.com", "operations_admin"),
    ("David Smith", "david@cortora.com", "support_agent"),
    ("Sofia Garcia", "sofia@cortora.com", "support_agent"),
    ("Noah Brown", "noah@cortora.com", "support_manager"),
    ("Claire Martin", "claire@cortora.com", "support_agent"),
    ("Ethan Rossi", "ethan@cortora.com", "operations_admin"),
]


# ============================================================
# CUSTOMER DATA
# ============================================================

FIRST_NAMES = [
    "Jean",
    "Pierre",
    "Marie",
    "Lucas",
    "Thomas",
    "Sophie",
    "Claire",
    "Emma",
    "Oliver",
    "James",
    "Daniel",
    "Sarah",
    "Emily",
    "David",
    "Anna",
    "Sofia",
    "Liam",
    "Noah",
    "Mia",
    "Chloe",
]

LAST_NAMES = [
    "Dupont",
    "Martin",
    "Bernard",
    "Moreau",
    "Laurent",
    "Rossi",
    "Bianchi",
    "Garcia",
    "Smith",
    "Johnson",
    "Brown",
    "Wilson",
    "Taylor",
    "Müller",
    "Anderson",
]

COUNTRIES = [
    "France",
    "Italy",
    "Germany",
    "Spain",
    "United Kingdom",
    "Belgium",
    "Netherlands",
    "Switzerland",
    "Portugal",
]


# ============================================================
# BUSINESS STATES
# ============================================================

ORDER_STATUSES = [
    "PENDING",
    "PROCESSING",
    "SHIPPED",
    "DELIVERED",
    "CANCELLED",
    "RETURNED",
]

PAYMENT_STATUSES = [
    "PENDING",
    "CAPTURED",
    "FAILED",
    "DUPLICATE",
    "PARTIALLY_REFUNDED",
    "REFUNDED",
]

REFUND_STATUSES = [
    "REQUESTED",
    "PROCESSING",
    "COMPLETED",
    "FAILED",
]

RETURN_REASONS = [
    "DAMAGED",
    "WRONG_ITEM",
    "NOT_AS_DESCRIBED",
    "CHANGED_MIND",
    "DEFECTIVE",
]

RETURN_STATUSES = [
    "REQUESTED",
    "APPROVED",
    "RECEIVED",
    "INSPECTING",
    "COMPLETED",
    "REJECTED",
]


# ============================================================
# REALISTIC ORDER AMOUNTS
# ============================================================

COMMON_ORDER_TOTALS = [
    Decimal("39.99"),
    Decimal("49.99"),
    Decimal("59.99"),
    Decimal("79.99"),
    Decimal("99.99"),
    Decimal("119.99"),
    Decimal("149.99"),
    Decimal("199.99"),
    Decimal("249.99"),
    Decimal("299.99"),
    Decimal("399.99"),
    Decimal("499.99"),
    Decimal("599.99"),
    Decimal("749.99"),
    Decimal("899.99"),
    Decimal("999.99"),
    Decimal("1299.99"),
    Decimal("1499.99"),
    Decimal("1899.99"),
    Decimal("2499.99"),
]


# ============================================================
# HELPERS
# ============================================================


def now() -> datetime:
    return datetime.now(timezone.utc)


def random_datetime(days_back: int = 90) -> datetime:
    """
    Generate a realistic timestamp within the last `days_back` days.
    """

    current = now()

    seconds_back = random.randint(
        0,
        days_back * 24 * 60 * 60,
    )

    return current - timedelta(seconds=seconds_back)


def random_order_amount() -> Decimal:
    """
    Pick a realistic e-commerce order total.

    Using predefined values is more realistic than completely
    uniform random values such as €713.42.
    """

    return random.choice(COMMON_ORDER_TOTALS)


def random_customer_name() -> str:
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"


def customer_email(name: str, index: int) -> str:
    safe_name = name.lower().replace(" ", ".").replace("ü", "u")

    return f"{safe_name}.{index + 1}@example.com"


def make_order_id() -> str:
    """
    Business-facing order identifier.

    Example:
        order-8F3A92
    """

    return generate_id_code("order")


def make_payment_id() -> str:
    return generate_id_code("payment")


def make_refund_id() -> str:
    return generate_id_code("refund")


def make_return_id() -> str:
    return generate_id_code("return")


def subtract_minutes(timestamp: datetime, minutes: int) -> datetime:
    return timestamp - timedelta(minutes=minutes)


def add_minutes(timestamp: datetime, minutes: int) -> datetime:
    return timestamp + timedelta(minutes=minutes)


# ============================================================
# USERS
# ============================================================


async def seed_users(
    session: AsyncSession,
) -> list[User]:

    users = []

    for name, email, role in USERS[:NUM_USERS]:
        user = User(
            name=name,
            email=email,
            role=role,
        )

        session.add(user)
        users.append(user)

    await session.flush()

    print(f"Created {len(users)} users")

    return users


# ============================================================
# CUSTOMERS
# ============================================================


async def seed_customers(
    session: AsyncSession,
) -> list[Customer]:

    customers = []

    for i in range(NUM_CUSTOMERS):
        name = random_customer_name()

        customer = Customer(
            name=name,
            email=customer_email(name, i),
            country=random.choice(COUNTRIES),
        )

        session.add(customer)
        customers.append(customer)

    await session.flush()

    print(f"Created {len(customers)} customers")

    return customers


# ============================================================
# ORDER CREATION HELPERS
# ============================================================


async def create_order(
    session: AsyncSession,
    customer: Customer,
    *,
    status: str,
    total: Decimal,
    created_at: datetime,
) -> Order:

    order = Order(
        order_id=make_order_id(),
        customer_id=customer.id,
        total=total,
        status=status,
        created_at=created_at,
        updated_at=created_at,
    )

    session.add(order)

    await session.flush()

    return order


# ============================================================
# PAYMENT CREATION
# ============================================================


async def create_payment(
    session: AsyncSession,
    order: Order,
    *,
    status: str,
    created_at: datetime,
) -> Payment:

    payment = Payment(
        payment_id=make_payment_id(),
        order_id=order.id,
        customer_id=order.customer_id,
        amount=order.total,
        status=status,
        created_at=created_at,
        updated_at=created_at,
    )

    session.add(payment)

    await session.flush()

    return payment


# ============================================================
# REFUND CREATION
# ============================================================


async def create_refund(
    session: AsyncSession,
    order: Order,
    payment: Payment,
    *,
    amount: Decimal,
    status: str,
    created_at: datetime,
) -> Refund:

    refund = Refund(
        refund_id=make_refund_id(),
        order_id=order.id,
        payment_id=payment.id,
        amount=amount,
        status=status,
        created_at=created_at,
        updated_at=created_at,
    )

    session.add(refund)

    await session.flush()

    return refund


# ============================================================
# RETURN CREATION
# ============================================================


async def create_return(
    session: AsyncSession,
    order: Order,
    *,
    reason: str,
    status: str,
    created_at: datetime,
) -> Return:

    return_record = Return(
        return_id=make_return_id(),
        order_id=order.id,
        reason=reason,
        status=status,
        created_at=created_at,
        updated_at=created_at,
    )

    session.add(return_record)

    await session.flush()

    return return_record


# ============================================================
# SCENARIO 1
# NORMAL COMPLETED ORDER
# ============================================================


async def scenario_normal_order(
    session: AsyncSession,
    customer: Customer,
) -> Order:

    created = random_datetime(60)

    payment_time = add_minutes(created, 5)
    shipped_time = add_minutes(created, 24 * 60)
    delivered_time = add_minutes(created, 3 * 24 * 60)

    order = await create_order(
        session,
        customer,
        status="DELIVERED",
        total=random_order_amount(),
        created_at=created,
    )

    await create_payment(
        session,
        order,
        status="CAPTURED",
        created_at=payment_time,
    )

    order.updated_at = delivered_time

    return order


# ============================================================
# SCENARIO 2
# PENDING PAYMENT
# ============================================================


async def scenario_pending_payment(
    session: AsyncSession,
    customer: Customer,
) -> Order:

    created = random_datetime(7)

    order = await create_order(
        session,
        customer,
        status="PENDING",
        total=random_order_amount(),
        created_at=created,
    )

    await create_payment(
        session,
        order,
        status="PENDING",
        created_at=add_minutes(created, 3),
    )

    return order


# ============================================================
# SCENARIO 3
# FAILED PAYMENT
# ============================================================


async def scenario_failed_payment(
    session: AsyncSession,
    customer: Customer,
) -> Order:

    created = random_datetime(30)

    order = await create_order(
        session,
        customer,
        status="PENDING",
        total=random_order_amount(),
        created_at=created,
    )

    await create_payment(
        session,
        order,
        status="FAILED",
        created_at=add_minutes(created, 2),
    )

    return order


# ============================================================
# SCENARIO 4
# CANCELLED ORDER
# ============================================================


async def scenario_cancelled_order(
    session: AsyncSession,
    customer: Customer,
) -> Order:

    created = random_datetime(45)

    order = await create_order(
        session,
        customer,
        status="CANCELLED",
        total=random_order_amount(),
        created_at=created,
    )

    await create_payment(
        session,
        order,
        status="CAPTURED",
        created_at=add_minutes(created, 5),
    )

    order.updated_at = add_minutes(created, 90)

    return order


# ============================================================
# SCENARIO 5
# DELIVERED + REFUND REQUESTED
# ============================================================


async def scenario_refund_requested(
    session: AsyncSession,
    customer: Customer,
) -> Order:

    created = random_datetime(40)

    order = await create_order(
        session,
        customer,
        status="DELIVERED",
        total=Decimal("249.99"),
        created_at=created,
    )

    payment = await create_payment(
        session,
        order,
        status="CAPTURED",
        created_at=add_minutes(created, 5),
    )

    refund_time = add_minutes(created, 7 * 24 * 60)

    await create_refund(
        session,
        order,
        payment,
        amount=order.total,
        status="REQUESTED",
        created_at=refund_time,
    )

    order.updated_at = refund_time

    return order


# ============================================================
# SCENARIO 6
# FULL REFUND COMPLETED
# ============================================================


async def scenario_full_refund(
    session: AsyncSession,
    customer: Customer,
) -> Order:

    created = random_datetime(50)

    order = await create_order(
        session,
        customer,
        status="DELIVERED",
        total=Decimal("399.99"),
        created_at=created,
    )

    payment = await create_payment(
        session,
        order,
        status="CAPTURED",
        created_at=add_minutes(created, 5),
    )

    refund_time = add_minutes(
        created,
        10 * 24 * 60,
    )

    await create_refund(
        session,
        order,
        payment,
        amount=order.total,
        status="COMPLETED",
        created_at=refund_time,
    )

    payment.status = "REFUNDED"

    order.updated_at = refund_time

    return order


# ============================================================
# SCENARIO 7
# PARTIAL REFUND
# ============================================================


async def scenario_partial_refund(
    session: AsyncSession,
    customer: Customer,
) -> Order:

    created = random_datetime(50)

    order = await create_order(
        session,
        customer,
        status="DELIVERED",
        total=Decimal("799.99"),
        created_at=created,
    )

    payment = await create_payment(
        session,
        order,
        status="CAPTURED",
        created_at=add_minutes(created, 5),
    )

    refund_amount = Decimal("150.00")

    refund_time = add_minutes(
        created,
        12 * 24 * 60,
    )

    await create_refund(
        session,
        order,
        payment,
        amount=refund_amount,
        status="COMPLETED",
        created_at=refund_time,
    )

    payment.status = "PARTIALLY_REFUNDED"

    order.updated_at = refund_time

    return order


# ============================================================
# SCENARIO 8
# REFUND PROCESSING
# ============================================================


async def scenario_refund_processing(
    session: AsyncSession,
    customer: Customer,
) -> Order:

    created = random_datetime(20)

    order = await create_order(
        session,
        customer,
        status="DELIVERED",
        total=Decimal("599.99"),
        created_at=created,
    )

    payment = await create_payment(
        session,
        order,
        status="CAPTURED",
        created_at=add_minutes(created, 5),
    )

    refund_time = add_minutes(
        created,
        8 * 24 * 60,
    )

    await create_refund(
        session,
        order,
        payment,
        amount=order.total,
        status="PROCESSING",
        created_at=refund_time,
    )

    order.updated_at = refund_time

    return order


# ============================================================
# SCENARIO 9
# FAILED REFUND
# ============================================================


async def scenario_failed_refund(
    session: AsyncSession,
    customer: Customer,
) -> Order:

    created = random_datetime(30)

    order = await create_order(
        session,
        customer,
        status="DELIVERED",
        total=Decimal("299.99"),
        created_at=created,
    )

    payment = await create_payment(
        session,
        order,
        status="CAPTURED",
        created_at=add_minutes(created, 5),
    )

    refund_time = add_minutes(
        created,
        6 * 24 * 60,
    )

    await create_refund(
        session,
        order,
        payment,
        amount=order.total,
        status="FAILED",
        created_at=refund_time,
    )

    order.updated_at = refund_time

    return order


# ============================================================
# SCENARIO 10
# RETURN REQUESTED
# ============================================================


async def scenario_return_requested(
    session: AsyncSession,
    customer: Customer,
) -> Order:

    created = random_datetime(30)

    order = await create_order(
        session,
        customer,
        status="DELIVERED",
        total=Decimal("449.99"),
        created_at=created,
    )

    await create_payment(
        session,
        order,
        status="CAPTURED",
        created_at=add_minutes(created, 5),
    )

    return_time = add_minutes(
        created,
        8 * 24 * 60,
    )

    await create_return(
        session,
        order,
        reason="CHANGED_MIND",
        status="REQUESTED",
        created_at=return_time,
    )

    order.updated_at = return_time

    return order


# ============================================================
# SCENARIO 11
# RETURN APPROVED
# ============================================================


async def scenario_return_approved(
    session: AsyncSession,
    customer: Customer,
) -> Order:

    created = random_datetime(45)

    order = await create_order(
        session,
        customer,
        status="DELIVERED",
        total=Decimal("699.99"),
        created_at=created,
    )

    await create_payment(
        session,
        order,
        status="CAPTURED",
        created_at=add_minutes(created, 5),
    )

    return_time = add_minutes(
        created,
        9 * 24 * 60,
    )

    await create_return(
        session,
        order,
        reason="WRONG_ITEM",
        status="APPROVED",
        created_at=return_time,
    )

    order.updated_at = return_time

    return order


# ============================================================
# SCENARIO 12
# RETURN COMPLETED + FULL REFUND
# ============================================================


async def scenario_completed_return(
    session: AsyncSession,
    customer: Customer,
) -> Order:

    created = random_datetime(60)

    order = await create_order(
        session,
        customer,
        status="RETURNED",
        total=Decimal("899.99"),
        created_at=created,
    )

    payment = await create_payment(
        session,
        order,
        status="CAPTURED",
        created_at=add_minutes(created, 5),
    )

    return_time = add_minutes(
        created,
        10 * 24 * 60,
    )

    await create_return(
        session,
        order,
        reason="DEFECTIVE",
        status="COMPLETED",
        created_at=return_time,
    )

    refund_time = add_minutes(
        return_time,
        24 * 60,
    )

    await create_refund(
        session,
        order,
        payment,
        amount=order.total,
        status="COMPLETED",
        created_at=refund_time,
    )

    payment.status = "REFUNDED"
    order.updated_at = refund_time

    return order


# ============================================================
# SCENARIO 13
# HIGH VALUE ORDER
# ============================================================


async def scenario_high_value_order(
    session: AsyncSession,
    customer: Customer,
) -> Order:

    created = random_datetime(25)

    order = await create_order(
        session,
        customer,
        status="DELIVERED",
        total=Decimal("2499.99"),
        created_at=created,
    )

    await create_payment(
        session,
        order,
        status="CAPTURED",
        created_at=add_minutes(created, 5),
    )

    order.updated_at = add_minutes(
        created,
        5 * 24 * 60,
    )

    return order


# ============================================================
# SCENARIO 14
# MULTIPLE REFUNDS
# ============================================================


async def scenario_multiple_refunds(
    session: AsyncSession,
    customer: Customer,
) -> Order:

    created = random_datetime(60)

    order = await create_order(
        session,
        customer,
        status="DELIVERED",
        total=Decimal("999.99"),
        created_at=created,
    )

    payment = await create_payment(
        session,
        order,
        status="PARTIALLY_REFUNDED",
        created_at=add_minutes(created, 5),
    )

    first_refund_time = add_minutes(
        created,
        7 * 24 * 60,
    )

    second_refund_time = add_minutes(
        created,
        14 * 24 * 60,
    )

    await create_refund(
        session,
        order,
        payment,
        amount=Decimal("100.00"),
        status="COMPLETED",
        created_at=first_refund_time,
    )

    await create_refund(
        session,
        order,
        payment,
        amount=Decimal("200.00"),
        status="COMPLETED",
        created_at=second_refund_time,
    )

    order.updated_at = second_refund_time

    return order


# ============================================================
# BACKGROUND ORDERS
# ============================================================


async def create_background_order(
    session: AsyncSession,
    customer: Customer,
) -> Order:
    """
    Create ordinary e-commerce traffic.

    These records are less important than the deliberate
    scenarios above, but they make the database look like
    a real production dataset.
    """

    created = random_datetime(90)

    scenario = random.random()

    # -----------------------------------------
    # Failed payment
    # -----------------------------------------

    if scenario < 0.05:
        order = await create_order(
            session,
            customer,
            status="PENDING",
            total=random_order_amount(),
            created_at=created,
        )

        await create_payment(
            session,
            order,
            status="FAILED",
            created_at=add_minutes(created, 3),
        )

        return order

    # -----------------------------------------
    # Pending order/payment
    # -----------------------------------------

    if scenario < 0.10:
        order = await create_order(
            session,
            customer,
            status="PENDING",
            total=random_order_amount(),
            created_at=created,
        )

        await create_payment(
            session,
            order,
            status="PENDING",
            created_at=add_minutes(created, 3),
        )

        return order

    # -----------------------------------------
    # Cancelled order
    # -----------------------------------------

    if scenario < 0.15:
        order = await create_order(
            session,
            customer,
            status="CANCELLED",
            total=random_order_amount(),
            created_at=created,
        )

        await create_payment(
            session,
            order,
            status="CAPTURED",
            created_at=add_minutes(created, 5),
        )

        order.updated_at = add_minutes(created, 120)

        return order

    # -----------------------------------------
    # Processing
    # -----------------------------------------

    if scenario < 0.25:
        order = await create_order(
            session,
            customer,
            status="PROCESSING",
            total=random_order_amount(),
            created_at=created,
        )

        await create_payment(
            session,
            order,
            status="CAPTURED",
            created_at=add_minutes(created, 5),
        )

        order.updated_at = add_minutes(created, 24 * 60)

        return order

    # -----------------------------------------
    # Shipped
    # -----------------------------------------

    if scenario < 0.40:
        order = await create_order(
            session,
            customer,
            status="SHIPPED",
            total=random_order_amount(),
            created_at=created,
        )

        await create_payment(
            session,
            order,
            status="CAPTURED",
            created_at=add_minutes(created, 5),
        )

        order.updated_at = add_minutes(
            created,
            random.randint(1, 5) * 24 * 60,
        )

        return order

    # -----------------------------------------
    # Normal delivered order
    # -----------------------------------------

    order = await create_order(
        session,
        customer,
        status="DELIVERED",
        total=random_order_amount(),
        created_at=created,
    )

    await create_payment(
        session,
        order,
        status="CAPTURED",
        created_at=add_minutes(created, 5),
    )

    order.updated_at = add_minutes(
        created,
        random.randint(3, 10) * 24 * 60,
    )

    return order


# ============================================================
# ORDERS
# ============================================================


async def seed_orders(
    session: AsyncSession,
    customers: list[Customer],
) -> list[Order]:

    orders = []

    # --------------------------------------------------------
    # Deliberate customers
    #
    # We reuse some customers for multiple important scenarios.
    # This allows OpsPilot to answer questions such as:
    #
    # "Show me everything about this customer's orders."
    #
    # --------------------------------------------------------

    scenario_customers = customers[:20]

    scenario_functions = [
        scenario_normal_order,
        scenario_pending_payment,
        scenario_failed_payment,
        scenario_cancelled_order,
        scenario_refund_requested,
        scenario_full_refund,
        scenario_partial_refund,
        scenario_refund_processing,
        scenario_failed_refund,
        scenario_return_requested,
        scenario_return_approved,
        scenario_completed_return,
        scenario_high_value_order,
        scenario_multiple_refunds,
    ]

    # --------------------------------------------------------
    # Create deliberate scenarios first.
    # --------------------------------------------------------

    for i, scenario_function in enumerate(scenario_functions):
        customer = scenario_customers[i % len(scenario_customers)]

        order = await scenario_function(
            session,
            customer,
        )

        orders.append(order)

    # --------------------------------------------------------
    # Create realistic background orders.
    # --------------------------------------------------------

    remaining_orders = NUM_ORDERS - len(orders)

    for _ in range(remaining_orders):
        customer = random.choice(customers)

        order = await create_background_order(
            session,
            customer,
        )

        orders.append(order)

    print(f"Created {len(orders)} orders")

    return orders



# ============================================================
# CASE SCENARIOS
# ============================================================

CASE_SCENARIOS = [
    # --------------------------------------------------------
    # ALICE MARTIN - 15 CASES
    # --------------------------------------------------------

    {
        "title": "Charged twice for the same order",
        "description": "Hi, I was charged 2 times for my order. Please fix this!",
        "summary": "Customer reports a duplicate charge and wants one payment refunded.",
        "category": CaseCategory.DUPLICATE_CHARGE,
        "status": CaseStatus.NEW,
        "priority": CasePriority.HIGH,
        "customer_index": 0,
        "order_index": 0,
        "resolution": None,
    },
    {
        "title": "Refund has not arrived",
        "description": "I returned my item over a week ago and I still don't have my money back.",
        "summary": "Customer is waiting for a refund after returning an item.",
        "category": CaseCategory.REFUND,
        "status": CaseStatus.INVESTIGATING,
        "priority": CasePriority.MEDIUM,
        "customer_index": 1,
        "order_index": 4,
        "resolution": None,
    },
    {
        "title": "Cancel my recent order",
        "description": "I accidentally ordered the wrong product. Can you cancel it?",
        "summary": "Customer wants to cancel an order because they selected the wrong product.",
        "category": CaseCategory.CANCELLATION,
        "status": CaseStatus.NEW,
        "priority": CasePriority.MEDIUM,
        "customer_index": 2,
        "order_index": 1,
        "resolution": None,
    },
    {
        "title": "Package is delayed",
        "description": "My package was supposed to arrive three days ago. Where is it?",
        "summary": "Customer reports a delayed delivery and requests a shipment update.",
        "category": CaseCategory.DELIVERY,
        "status": CaseStatus.INVESTIGATING,
        "priority": CasePriority.HIGH,
        "customer_index": 3,
        "order_index": 2,
        "resolution": None,
    },
    {
        "title": "Request to return a product",
        "description": "I changed my mind about this purchase. How do I return it?",
        "summary": "Customer wants to initiate a return because they no longer want the product.",
        "category": CaseCategory.RETURN,
        "status": CaseStatus.WAITING_APPROVAL,
        "priority": CasePriority.LOW,
        "customer_index": 4,
        "order_index": 9,
        "resolution": None,
    },
    {
        "title": "Received the wrong product",
        "description": "I ordered a black jacket but received a completely different item.",
        "summary": "Customer received an incorrect product and wants the correct item.",
        "category": CaseCategory.RETURN,
        "status": CaseStatus.RESOLVED,
        "priority": CasePriority.HIGH,
        "customer_index": 5,
        "order_index": 10,
        "resolution": "Replacement arranged for the customer.",
    },
    {
        "title": "Payment failed but money was deducted",
        "description": "Your website said payment failed, but the money has left my bank account.",
        "summary": "Customer reports a failed payment attempt despite seeing a bank deduction.",
        "category": CaseCategory.DUPLICATE_CHARGE,
        "status": CaseStatus.INVESTIGATING,
        "priority": CasePriority.URGENT,
        "customer_index": 6,
        "order_index": 2,
        "resolution": None,
    },
    {
        "title": "Order cancellation confirmation",
        "description": "I cancelled my order but I haven't received any confirmation.",
        "summary": "Customer wants confirmation that their cancellation was successfully processed.",
        "category": CaseCategory.CANCELLATION,
        "status": CaseStatus.NEW,
        "priority": CasePriority.MEDIUM,
        "customer_index": 7,
        "order_index": 3,
        "resolution": None,
    },
    {
        "title": "Partial refund is incorrect",
        "description": "I only received part of my refund. I was expecting the full amount.",
        "summary": "Customer disputes a partial refund and believes the remaining amount is outstanding.",
        "category": CaseCategory.REFUND,
        "status": CaseStatus.WAITING_APPROVAL,
        "priority": CasePriority.HIGH,
        "customer_index": 8,
        "order_index": 6,
        "resolution": None,
    },
    {
        "title": "Delivery address needs correction",
        "description": "I entered the wrong delivery address. Can you help me change it?",
        "summary": "Customer requests an address correction for an order that may still be in transit.",
        "category": CaseCategory.DELIVERY,
        "status": CaseStatus.NEW,
        "priority": CasePriority.HIGH,
        "customer_index": 9,
        "order_index": 12,
        "resolution": None,
    },
    {
        "title": "Refund processed to wrong card",
        "description": "The refund seems to have gone to a card I no longer use.",
        "summary": "Customer is concerned that a refund was issued to an old payment card.",
        "category": CaseCategory.REFUND,
        "status": CaseStatus.INVESTIGATING,
        "priority": CasePriority.MEDIUM,
        "customer_index": 10,
        "order_index": 5,
        "resolution": None,
    },
    {
        "title": "Product arrived damaged",
        "description": "The item arrived with a cracked screen. This is unacceptable.",
        "summary": "Customer received a damaged product and wants a replacement or refund.",
        "category": CaseCategory.RETURN,
        "status": CaseStatus.RESOLVED,
        "priority": CasePriority.URGENT,
        "customer_index": 11,
        "order_index": 11,
        "resolution": "Return approved and full refund completed.",
    },
    {
        "title": "Order marked delivered but missing",
        "description": "Tracking says delivered but nothing was at my door.",
        "summary": "Customer cannot locate an order marked as delivered and requests an investigation.",
        "category": CaseCategory.DELIVERY,
        "status": CaseStatus.INVESTIGATING,
        "priority": CasePriority.URGENT,
        "customer_index": 12,
        "order_index": 13,
        "resolution": None,
    },
    {
        "title": "Cancellation after dispatch",
        "description": "I don't need this anymore. Can I still cancel it even though it shipped?",
        "summary": "Customer wants to cancel an order that has already been dispatched.",
        "category": CaseCategory.CANCELLATION,
        "status": CaseStatus.WAITING_APPROVAL,
        "priority": CasePriority.MEDIUM,
        "customer_index": 13,
        "order_index": 14,
        "resolution": None,
    },
    {
        "title": "Unexpected additional charge",
        "description": "There is an extra charge on my statement that I don't recognize.",
        "summary": "Customer disputes an unexpected transaction and requests payment verification.",
        "category": CaseCategory.DUPLICATE_CHARGE,
        "status": CaseStatus.CLOSED,
        "priority": CasePriority.HIGH,
        "customer_index": 14,
        "order_index": 15,
        "resolution": "Payment records reviewed and the additional charge was reversed.",
    },

    # --------------------------------------------------------
    # MARCO ROSSI - 5 CASES
    # --------------------------------------------------------

    {
        "title": "Refund request for cancelled order",
        "description": "My order was cancelled but I was still charged. I need my money back.",
        "summary": "Customer was charged for a cancelled order and requests a full refund.",
        "category": CaseCategory.REFUND,
        "status": CaseStatus.NEW,
        "priority": CasePriority.HIGH,
        "customer_index": 15,
        "order_index": 3,
        "resolution": None,
    },
    {
        "title": "Two orders charged as one",
        "description": "I placed one order but my bank statement shows two transactions.",
        "summary": "Customer reports two transactions associated with a single order.",
        "category": CaseCategory.DUPLICATE_CHARGE,
        "status": CaseStatus.INVESTIGATING,
        "priority": CasePriority.URGENT,
        "customer_index": 16,
        "order_index": 16,
        "resolution": None,
    },
    {
        "title": "Return approval taking too long",
        "description": "I submitted a return request days ago and nobody has responded.",
        "summary": "Customer is following up on a return request that has not yet been reviewed.",
        "category": CaseCategory.RETURN,
        "status": CaseStatus.WAITING_APPROVAL,
        "priority": CasePriority.MEDIUM,
        "customer_index": 17,
        "order_index": 10,
        "resolution": None,
    },
    {
        "title": "Wrong delivery location",
        "description": "The courier delivered my package to another building.",
        "summary": "Customer reports that the courier delivered the package to an incorrect location.",
        "category": CaseCategory.DELIVERY,
        "status": CaseStatus.INVESTIGATING,
        "priority": CasePriority.HIGH,
        "customer_index": 18,
        "order_index": 17,
        "resolution": None,
    },
    {
        "title": "Refund amount does not match",
        "description": "I paid 399.99 but the refund I received is only 299.99. Why?",
        "summary": "Customer disputes a refund amount that is lower than the original purchase amount.",
        "category": CaseCategory.REFUND,
        "status": CaseStatus.RESOLVED,
        "priority": CasePriority.HIGH,
        "customer_index": 19,
        "order_index": 5,
        "resolution": "Refund calculation reviewed and the outstanding balance was refunded.",
    },

    # --------------------------------------------------------
    # SARAH CHEN - 10 CASES
    # --------------------------------------------------------

    {
        "title": "Order not received",
        "description": "It has been two weeks and my order still hasn't arrived.",
        "summary": "Customer reports a significantly delayed order and requests delivery assistance.",
        "category": CaseCategory.DELIVERY,
        "status": CaseStatus.NEW,
        "priority": CasePriority.HIGH,
        "customer_index": 20,
        "order_index": 18,
        "resolution": None,
    },
    {
        "title": "Request to cancel duplicate order",
        "description": "I accidentally placed the same order twice. Please cancel one.",
        "summary": "Customer accidentally submitted duplicate orders and wants one cancelled.",
        "category": CaseCategory.CANCELLATION,
        "status": CaseStatus.INVESTIGATING,
        "priority": CasePriority.MEDIUM,
        "customer_index": 21,
        "order_index": 19,
        "resolution": None,
    },
    {
        "title": "Refund still processing",
        "description": "My refund has been processing for days. Is something wrong?",
        "summary": "Customer requests an update on a refund that remains in processing.",
        "category": CaseCategory.REFUND,
        "status": CaseStatus.WAITING_APPROVAL,
        "priority": CasePriority.MEDIUM,
        "customer_index": 22,
        "order_index": 7,
        "resolution": None,
    },
    {
        "title": "Duplicate payment on checkout",
        "description": "The checkout page froze and I tried again. Now I see two payments.",
        "summary": "Customer may have been charged twice after retrying a frozen checkout session.",
        "category": CaseCategory.DUPLICATE_CHARGE,
        "status": CaseStatus.NEW,
        "priority": CasePriority.URGENT,
        "customer_index": 23,
        "order_index": 20,
        "resolution": None,
    },
    {
        "title": "Return rejected unexpectedly",
        "description": "My return was rejected but the product is still within the return period.",
        "summary": "Customer disputes a rejected return request and asks for a review.",
        "category": CaseCategory.RETURN,
        "status": CaseStatus.INVESTIGATING,
        "priority": CasePriority.HIGH,
        "customer_index": 24,
        "order_index": 21,
        "resolution": None,
    },
    {
        "title": "No tracking information",
        "description": "I received an order confirmation but there is no tracking number.",
        "summary": "Customer wants tracking information for an order without a tracking update.",
        "category": CaseCategory.DELIVERY,
        "status": CaseStatus.NEW,
        "priority": CasePriority.LOW,
        "customer_index": 25,
        "order_index": 22,
        "resolution": None,
    },
    {
        "title": "Refund for defective product",
        "description": "The product stopped working after one day. I want a refund.",
        "summary": "Customer reports a defective product and requests a refund.",
        "category": CaseCategory.REFUND,
        "status": CaseStatus.RESOLVED,
        "priority": CasePriority.HIGH,
        "customer_index": 26,
        "order_index": 11,
        "resolution": "Defective product verified and refund completed.",
    },
    {
        "title": "Order cancellation not reflected",
        "description": "I cancelled yesterday but my account still shows processing.",
        "summary": "Customer wants confirmation that their cancellation has taken effect.",
        "category": CaseCategory.CANCELLATION,
        "status": CaseStatus.WAITING_APPROVAL,
        "priority": CasePriority.MEDIUM,
        "customer_index": 27,
        "order_index": 23,
        "resolution": None,
    },
    {
        "title": "Unrecognized transaction",
        "description": "I don't recognize this payment from your company. Please investigate.",
        "summary": "Customer disputes an unfamiliar transaction and requests payment investigation.",
        "category": CaseCategory.DUPLICATE_CHARGE,
        "status": CaseStatus.CLOSED,
        "priority": CasePriority.URGENT,
        "customer_index": None,
        "order_index": None,
        "resolution": "Transaction reviewed and no duplicate charge was found.",
    },
    {
        "title": "Need help with an order",
        "description": "Hello, I need help with an issue regarding a recent purchase.",
        "summary": "Customer requests assistance with a purchase but has not provided enough details to identify the issue.",
        "category": CaseCategory.OTHER,
        "status": CaseStatus.NEW,
        "priority": CasePriority.LOW,
        "customer_index": None,
        "order_index": None,
        "resolution": None,
    },
]


async def seed_cases(
    session: AsyncSession,
    users: list[User],
    customers: list[Customer],
    orders: list[Order],
) -> list[Case]:

    if len(users) < 3:
        raise ValueError("At least 3 users are required to seed cases.")

    cases = []

    for index, scenario in enumerate(CASE_SCENARIOS):

        # Exactly 15 for Alice, 5 for Marco, and 10 for Sarah.
        if index < 15:
            assigned_user = users[0]
        elif index < 20:
            assigned_user = users[1]
        else:
            assigned_user = users[2]

        order = (
            orders[scenario["order_index"]]
            if scenario["order_index"] is not None
            else None
        )

        if order:
            customer = next(
                (
                    item for item in customers
                    if item.id == order.customer_id
                ),
                None,
            )
        elif scenario["customer_index"] is not None:
            customer = customers[scenario["customer_index"]]
        else:
            customer = None

        created_at = random_datetime(90)
        updated_at = min(
            created_at + timedelta(days=random.randint(0, 5)),
            now(),
        )

        closed_at = (
            updated_at
            if scenario["status"] in (
                CaseStatus.RESOLVED,
                CaseStatus.CLOSED,
            )
            else None
        )

        case = Case(
            case_number=f"CASE-{10001 + index}",
            customer_id=customer.id if customer else None,
            order_id=order.id if order else None,
            title=scenario["title"],
            description=scenario["description"],
            summary=scenario["summary"],
            category=scenario["category"],
            status=scenario["status"],
            priority=scenario["priority"],
            resolution=scenario["resolution"],
            assigned_user_id=assigned_user.id,
            created_at=created_at,
            updated_at=updated_at,
            closed_at=closed_at,
        )

        session.add(case)
        cases.append(case)

    await session.flush()

    print(f"Created {len(cases)} cases")
    print(f"  - {sum(1 for c in cases if c.assigned_user_id == users[0].id)} assigned to {users[0].name}")
    print(f"  - {sum(1 for c in cases if c.assigned_user_id == users[1].id)} assigned to {users[1].name}")
    print(f"  - {sum(1 for c in cases if c.assigned_user_id == users[2].id)} assigned to {users[2].name}")

    return cases



# ============================================================
# REALISTIC RETURN SCENARIOS
# ============================================================


async def seed_returns(
    session: AsyncSession,
    orders: list[Order],
) -> list[Return]:

    returns = []

    # --------------------------------------------------------
    # Important:
    #
    # We deliberately choose delivered orders for returns.
    # We do NOT randomly attach returns to cancelled/pending
    # orders.
    # --------------------------------------------------------

    eligible_orders = [order for order in orders if order.status == "DELIVERED"]

    random.shuffle(eligible_orders)

    selected_orders = eligible_orders[:NUM_RETURNS]

    for order in selected_orders:
        created_at = order.created_at + timedelta(
            days=random.randint(7, 25),
        )

        # Make sure the return isn't in the future.
        if created_at > now():
            created_at = now() - timedelta(hours=1)

        status_roll = random.random()

        if status_roll < 0.25:
            status = "REQUESTED"

        elif status_roll < 0.45:
            status = "APPROVED"

        elif status_roll < 0.65:
            status = "RECEIVED"

        elif status_roll < 0.80:
            status = "INSPECTING"

        elif status_roll < 0.95:
            status = "COMPLETED"

        else:
            status = "REJECTED"

        return_record = await create_return(
            session,
            order,
            reason=random.choice(RETURN_REASONS),
            status=status,
            created_at=created_at,
        )

        returns.append(return_record)

        if status == "COMPLETED":
            order.status = "RETURNED"

            order.updated_at = created_at

    print(f"Created {len(returns)} returns")

    return returns


# ============================================================
# MAIN SEED
# ============================================================


async def seed_database():

    async with AsyncSessionLocal() as session:
        try:
            print()
            print("=" * 60)
            print("CORTORA DATABASE SEED")
            print("=" * 60)
            print()

            # ------------------------------------------------
            # DELETE EXISTING DATA
            # ------------------------------------------------

            print("Removing existing data...")
            
            await session.execute(delete(Case))
            await session.execute(delete(Refund))
            await session.execute(delete(Return))
            await session.execute(delete(Payment))
            await session.execute(delete(Order))
            await session.execute(delete(Customer))
            await session.execute(delete(User))

            await session.flush()

            print("Existing data removed.")
            print()

            # ------------------------------------------------
            # USERS
            # ------------------------------------------------

            users = await seed_users(session)

            # ------------------------------------------------
            # CUSTOMERS
            # ------------------------------------------------

            customers = await seed_customers(session)

            # ------------------------------------------------
            # ORDERS
            # ------------------------------------------------

            orders = await seed_orders(
                session,
                customers,
            )

            # ------------------------------------------------
            # RETURNS
            #
            # Returns are generated AFTER orders so we can
            # deliberately select appropriate orders.
            # ------------------------------------------------

            returns = await seed_returns(
                session,
                orders,
            )
            cases = await seed_cases(
                session,
                users,
                customers,
                orders,
            )

            # ------------------------------------------------
            # COMMIT
            # ------------------------------------------------

            await session.commit()

            print()
            print("=" * 60)
            print("DATABASE SEEDED SUCCESSFULLY")
            print("=" * 60)
            print()
            print(f"Users:     {len(users)}")
            print(f"Customers: {len(customers)}")
            print(f"Orders:    {len(orders)}")
            print(f"Returns:   {len(returns)}")
            print(f"Cases:     {len(cases)}")
            print()

            print("Important scenarios included:")
            print("  - Normal delivered orders")
            print("  - Pending payments")
            print("  - Failed payments")
            print("  - Cancelled orders")
            print("  - Requested refunds")
            print("  - Processing refunds")
            print("  - Completed full refunds")
            print("  - Completed partial refunds")
            print("  - Failed refunds")
            print("  - Requested returns")
            print("  - Approved returns")
            print("  - Completed returns")
            print("  - High-value orders")
            print("  - Multiple refunds")
            print("  - Cases")
            print()

        except Exception:
            await session.rollback()

            print()
            print("DATABASE SEED FAILED")
            print("Transaction rolled back.")
            print()

            raise


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    asyncio.run(seed_database())
