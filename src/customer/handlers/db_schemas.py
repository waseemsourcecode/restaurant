from enum import StrEnum


class DBSCHEMAS:
    class __DatabaseTables(StrEnum):
        """Enum class for database table names."""

        CUSTOMERS = "customers"
        MENU_ITEMS = "menu_items"
        ORDERS = "orders"
        ORDER_ITEMS = "order_items"
        MENU_IMAGES = "menu_images"

    class __OrderStatus(StrEnum):
        """Enum class for order statuses."""

        PENDING = "pending"
        COMPLETED = "completed"
        CANCELLED = "cancelled"
        RECEIVED = "received"

    class __UserRoles(StrEnum):
        """Enum class for user roles."""

        CUSTOMER = "CUSTOMER"
        ADMIN = "ADMIN"
        STAFF = "STAFF"
        DRIVER = "DRIVER"
        RESTAURANT_OWNER = "RESTAURANT_OWNER"

    
    tables = __DatabaseTables
    order_statuses = __OrderStatus
    roles = __UserRoles


# Ready-to-use instance so you can import directly
db_schema = DBSCHEMAS()