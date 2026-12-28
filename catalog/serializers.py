from rest_framework import serializers
from .models import *


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = '__all__'


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError
        return value


class WarehouseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warehouse
        fields = "__all__"


class StockSerializer(serializers.ModelSerializer):
    class Meta:
        model = Stock
        fields = "__all__"


class StockInSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockIn
        fields = "__all__"
        read_only_fields = ["created_at", "created_by"]
    
    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError
        return value


class StockOutSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockOut
        fields = "__all__"
        read_only_fields = ["created_at", "created_by"]
    
    def validate_quantity(self, value):
            if value <= 0:
                raise serializers.ValidationError
            return value