from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer
from rest_framework.decorators import api_view

class CalculatorAPIView(APIView):
    """
    API endpoint for performing basic arithmetic operations.
    """

    def post(self, request):
        """
        Performs the calculation based on the provided data.
        """
        serializer = CalculationSerializer(data=request.data)
        if serializer.is_valid():
            num1 = serializer.validated_data['num1']
            num2 = serializer.validated_data['num2']
            operation = serializer.validated_data['operation']

            try:
                if operation == 'add':
                    result = num1 + num2
                elif operation == 'subtract':
                    result = num1 - num2
                elif operation == 'multiply':
                    result = num1 * num2
                elif operation == 'divide':
                    if num2 == 0:
                        return Response({"error": "Division by zero"}, status=status.HTTP_400_BAD_REQUEST)
                    result = num1 / num2
                else:
                    return Response({"error": "Invalid operation"}, status=status.HTTP_400_BAD_REQUEST)

                serializer.validated_data['result'] = result
                serializer.save(result=result)

                return Response(serializer.data, status=status.HTTP_201_CREATED)
            except Exception as e:
                return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request):
        """
        Lists all calculations
        """
        calculations = Calculation.objects.all()
        serializer = CalculationSerializer(calculations, many=True)
        return Response(serializer.data)

@api_view(['GET'])
def get_calculation(request, pk):
    """
    Retrieve, update or delete a Calculation instance.
    """
    try:
        calculation = Calculation.objects.get(pk=pk)
    except Calculation.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    serializer = CalculationSerializer(calculation)
    return Response(serializer.data)

@api_view(['PUT'])
def update_calculation(request, pk):
    """
    Update a calculation
    """
    try:
        calculation = Calculation.objects.get(pk=pk)
    except Calculation.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    serializer = CalculationSerializer(calculation, data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
def delete_calculation(request, pk):
    """
    Delete a calculation
    """
    try:
        calculation = Calculation.objects.get(pk=pk)
    except Calculation.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    calculation.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)