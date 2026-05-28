from enum import StrEnum

class ProductSortField(StrEnum):
    # ASC
    PRODUCT_UUID = "product_uuid"
    NAME = "name"
    PRICE = "price"
    QUANTITY = "quantity"

    # DESC
    PRODUCT_UUID_DESC = "-product_uuid"
    NAME_DESC = "-name"
    PRICE_DESC = "-price"
    QUANTITY_DESC = "-quantity"
