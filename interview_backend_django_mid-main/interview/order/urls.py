from django.urls import path
from interview.order.views import (
    OrderListCreateView,
    OrderTagListCreateView,
    OrderTagsOnOrderView,
    OrdersOnTagView,
    DeactivateOrderView,
    OrderListBetweenDatesView,
)


urlpatterns = [
    path(
        "<int:id>/deactivate/",
        DeactivateOrderView.as_view(),
        name="order-deactivate",
    ),
    path(
        "between-dates/",
        OrderListBetweenDatesView.as_view(),
        name="order-between-dates",
    ),
    path(
        "<int:id>/tags/",
        OrderTagsOnOrderView.as_view(),
        name="order-tags",
    ),
    path(
        "tags/<int:id>/orders/",
        OrdersOnTagView.as_view(),
        name="orders-on-tag",
    ),
    path("tags/", OrderTagListCreateView.as_view(), name="order-detail"),
    path("", OrderListCreateView.as_view(), name="order-list"),
]
