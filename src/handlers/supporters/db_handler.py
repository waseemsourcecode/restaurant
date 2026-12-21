from enum import StrEnum


class DBHandler:
    class __DatabaseTables(StrEnum):
        """Enum class for database table names."""

        USERS = "users"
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

    tables = __DatabaseTables
    order_statuses = __OrderStatus


# Ready-to-use instance so you can import directly
db_handler = DBHandler()