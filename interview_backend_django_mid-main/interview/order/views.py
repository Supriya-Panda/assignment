from datetime import datetime

from django.db.models import QuerySet
from rest_framework import generics
from rest_framework.response import Response
from rest_framework.request import Request
from rest_framework.views import APIView

from interview.order.models import Order, OrderTag
from interview.order.serializers import OrderSerializer, OrderTagSerializer


class OrderListCreateView(generics.ListCreateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer


class OrderTagListCreateView(generics.ListCreateAPIView):
    queryset = OrderTag.objects.all()
    serializer_class = OrderTagSerializer


class OrderTagsOnOrderView(APIView):
    queryset = Order.objects.all()
    serializer_class = OrderTagSerializer

    def get(self, request: Request, *args, **kwargs) -> Response:
        try:
            order = self.queryset.get(id=kwargs["id"])
        except Order.DoesNotExist:
            return Response({"error": "Order not found"}, status=404)

        tags = order.tags.all()
        serializer = self.serializer_class(tags, many=True)
        return Response(serializer.data, status=200)


class OrdersOnTagView(APIView):
    queryset = OrderTag.objects.all()
    serializer_class = OrderSerializer

    def get(self, request: Request, *args, **kwargs) -> Response:
        try:
            tag = self.queryset.get(id=kwargs["id"])
        except OrderTag.DoesNotExist:
            return Response({"error": "Tag not found"}, status=404)

        orders = tag.orders.all()
        serializer = self.serializer_class(orders, many=True)
        return Response(serializer.data, status=200)


class DeactivateOrderView(APIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer

    def get_object(self):
        return self.queryset.get(id=self.kwargs["id"])

    def patch(self, request, *args, **kwargs):
        order = self.get_object()

        if "is_active" not in request.data:
            return Response(
                {"error": "is_active field is required"}, status=400
            )

        order.is_active = request.data["is_active"]
        order.save()

        serializer = self.serializer_class(order)
        return Response(serializer.data)



class OrderListBetweenDatesView(APIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer

    def get(self, request: Request, *args, **kwargs) -> Response:
        queryset = self.get_queryset()
        serializer = self.serializer_class(queryset, many=True)
        return Response(serializer.data, status=200)

    def get_queryset(self) -> QuerySet:
        start_date_str = self.request.query_params.get("start_date")
        embargo_date_str = self.request.query_params.get("embargo_date")

        if not start_date_str or not embargo_date_str:
            return self.queryset.all()

        try:
            start_date = datetime.fromisoformat(start_date_str).date()
            embargo_date = datetime.fromisoformat(embargo_date_str).date()

            return self.queryset.filter(
                start_date__gte=start_date,
                embargo_date__lte=embargo_date,
            )
        except ValueError:
            return self.queryset.none()
        
      