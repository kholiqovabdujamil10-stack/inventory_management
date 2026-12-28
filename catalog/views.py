from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from .models import *
from .serializers import *
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework import viewsets
from rest_framework.decorators import action

# Create your views here.


# ===== CATEGORY =====

class CategoryListAPIView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    queryset = Category.objects.all()
    serializer_class = CategorySerializer



class CategoryCreateAPIView(generics.CreateAPIView):
    permission_classes = [IsAdminUser]
    queryset = Category.objects.all()
    serializer_class = CategorySerializer



class CategoryDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAdminUser]
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

class CategoryCreateAPIView(generics.CreateAPIView):
    permission_classes = [IsAdminUser]
    queryset = Category.objects.all()
    serializer_class = CategorySerializer



class CategoryDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAdminUser]
    queryset = Category.objects.all()
    serializer_class = CategorySerializer



# ===== SUPPLIER =====


class SupplierListViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Supplier.objects.filter(is_deleted=False)
    serializer_class = SupplierSerializer
    permission_classes = [IsAuthenticated]



class SupplierAdminViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.filter(is_deleted=False)
    serializer_class = SupplierSerializer
    permission_classes = [IsAdminUser]

    @action(detail=True, methods=['get'])
    def hard_delete(self, request, pk=None):
        supplier = Supplier.objects.filter(id=pk).first()
        if supplier:
            supplier.hard_delete()
            return Response({'message': 'Supplier is deleted forever'})
        return Response({'error': 'Supplier not found'}, status=status.HTTP_404_NOT_FOUND)


    @action(detail=True, methods=['get'])
    def restore(self, request, pk=None):
        supplier = Supplier.objects.filter(id=pk, is_deleted=True).first()
        if supplier:
            supplier.is_deleted = False
            supplier.deleted_at = None
            supplier.save()
            return Response({'message': 'Supplier restored successfuly'})
        return Response({'error': 'Supplier is not founded or is not deleted'}, status=status.HTTP_404_NOT_FOUND)




# ===== PRODUCT =====


class ProductListAPIView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        products = Product.objects.all()
        name = request.query_params.get('name')
        category = request.query_params.get('category')
        if name:
            products = products.filter(name__icontains=name)
        if category:
            products = products.filter(category_id=category)
        serializer = ProductSerializer(products, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class ProductCreateAPIView(APIView):
    permission_classes = [IsAdminUser]
    def post(self, request):
        serializer = ProductSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProductDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request, pk):
        product = Product.objects.filter(id=pk).first()
        if product is None:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = ProductSerializer(product)
        return Response(serializer.data, status=status.HTTP_200_OK)



class ProductUpdateDeleteAPIView(APIView):
    permission_classes = [IsAdminUser]
    def put(self, request, pk):
        product = Product.objects.filter(id=pk).first()
        if product is None:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = ProductSerializer(product, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    def patch(self, request, pk):
        product = Product.objects.filter(id=pk).first()
        if product is None:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = ProductSerializer(product, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    def delete(self, request, pk):
        product = Product.objects.filter(id=pk).first()
        if product is None:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)
        product.delete()
        return Response({'message': 'Product deleted successfully'})



class WarehouseCreateShowAPIView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = WarehouseSerializer
    queryset = Warehouse.objects.all()

    
    
class WarehouseUpdateDeleteAPIView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = WarehouseSerializer
    queryset = Warehouse.objects.all()
    


class StockShowAPIVew(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        stocks = Stock.objects.all()
        warehouse = request.query_params.get("warehouse")
        low_stock = request.query_params.get("low_stock")
        if warehouse:
            if not warehouse.isdigit():
                return Response({"message":"Warehouse ID must be a number"}, status=status.HTTP_400_BAD_REQUEST)
            stocks = stocks.filter(warehouse_id=warehouse)
    
        if low_stock == "true":
            stocks = stocks.filter(quantity__lt=5)
        serializer = StockSerializer(stocks, many=True)
        return Response(serializer.data)



class StockShowbyIDAPIVew(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        stocks = Stock.objects.filter(id=pk).first()
        if stocks:
            serializer = StockSerializer(stocks)
            return Response(serializer.data)
        return Response({"message":"Stock does not exist"}, status=status.HTTP_404_NOT_FOUND)



class StockInCreateListAPIView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        stockin = StockIn.objects.all()
        serializer = StockInSerializer(stockin, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def post(self, request):
        serializer = StockInSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        product = serializer.validated_data["product"]
        warehouse = serializer.validated_data["warehouse"]
        quantity = serializer.validated_data["quantity"]
        
        stock = Stock.objects.filter(product=product, warehouse=warehouse).first()
        if stock:
            stock.quantity += quantity
            stock.total_price = stock.quantity * product.price
            stock.save()
        else:
            Stock.objects.create(product=product, warehouse=warehouse, quantity=quantity, total_price=quantity * product.price)
            serializer.save(created_by=request.user)
            return Response(serializer.data, status=status.HTTP_200_OK)



class StockOutCreateShowAPIView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        stock = StockOut.objects.all()
        serializer = StockOutSerializer(stock, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        serializer = StockOutSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        product = serializer.validated_data["product"]
        warehouse = serializer.validated_data['warehouse']
        quantity = serializer.validated_data["quantity"]
        
        stock = Stock.objects.filter(product=product, warehouse=warehouse).first()
        if not stock:
            return Response({"message":"Product is not available in this warehouse"}, status=status.HTTP_400_BAD_REQUEST)
        if stock.quantity < quantity:
            return Response({"message":"Not enough products in stock"}, status=status.HTTP_400_BAD_REQUEST)
        stock.quantity -= quantity
        stock.total_price = stock.quantity * product.price
        stock.save()
        
        serializer.save(created_by=request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)
        return Response({'message': 'Product deleted successfully'}, status=status.HTTP_200_OK)
