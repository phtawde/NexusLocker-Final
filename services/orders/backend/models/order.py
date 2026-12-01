# File: order.py
# Description: Represent customer orders and their purchased items.
# Author: NexusLocker project team (individual author unlisted)

# Order Classes

class Order:
    def __init__(
        self,
        orderId,
        checkoutId,
        userId,
        datePlaced,
        orderStatus,
        subtotal,
        orderItems,
    ):
        self.orderId = orderId
        self.checkoutId = checkoutId
        self.userId = userId
        self.datePlaced = datePlaced
        self.orderStatus = orderStatus
        self.subtotal = subtotal
        self.orderItems = orderItems

    def getId(self):
        return self.orderId

    def getCheckoutId(self):
        return self.checkoutId

    def getUserId(self):
        return self.userId

    def getDatePlaced(self):
        return self.datePlaced

    def getOrderStatus(self):
        return self.orderStatus

    def getSubtotal(self):
        return self.subtotal

    def getOrderItems(self):
        return self.orderItems

    def getDict(self):
        return {
            "order_id": self.orderId,
            "checkout_id": self.checkoutId,
            "user_id": self.userId,
            "date_placed": self.datePlaced,
            "order_status": self.orderStatus,
            "subtotal": self.subtotal,
            "order_items": [
                item.getDict() for item in self.orderItems
            ],
        }


class OrderItem:
    def __init__(
        self,
        orderItemId,
        orderId,
        productId,
        productName,
        quantity,
        purchasePrice,
    ):
        self.orderItemId = orderItemId
        self.orderId = orderId
        self.productId = productId
        self.productName = productName
        self.quantity = quantity
        self.purchasePrice = purchasePrice

    def getId(self):
        return self.orderItemId

    def getOrderId(self):
        return self.orderId

    def getProductId(self):
        return self.productId

    def getProductName(self):
        return self.productName

    def getQuantity(self):
        return self.quantity

    def getPurchasePrice(self):
        return self.purchasePrice

    def getTotalPurchasePrice(self):
        return self.quantity * self.purchasePrice

    def getDict(self):
        return {
            "order_item_id": self.orderItemId,
            "order_id": self.orderId,
            "product_id": self.productId,
            "product_name": self.productName,
            "quantity": self.quantity,
            "purchase_price": self.purchasePrice,
        }