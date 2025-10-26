from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer


class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_serializer_valid_data(self):
        data = {
            'num1': 10.5,
            'num2': 20.3,
            'operation': 'add'
        }
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        validated_data = serializer.validated_data
        self.assertEqual(validated_data['num1'], 10.5)
        self.assertEqual(validated_data['num2'], 20.3)
        self.assertEqual(validated_data['operation'], 'add')

    def test_serializer_invalid_data(self):
        data = {
            'num1': 10.5,
            'num2': 0.0,
            'operation': 'divide'
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertEqual(serializer.errors['non_field_errors'][0], 'Cannot divide by zero.')

    def test_serializer_read_only_fields(self):
        data = {
            'num1': 10.5,
            'num2': 20.3,
            'operation': 'add',
            'result': 100.0,  # should be ignored
            'timestamp': "2024-01-01T00:00:00Z", # should be ignored
        }
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        validated_data = serializer.validated_data
        self.assertNotIn('result', validated_data)
        self.assertNotIn('timestamp', validated_data)
        self.assertEqual(validated_data['num1'], 10.5)
        self.assertEqual(validated_data['num2'], 20.3)
        self.assertEqual(validated_data['operation'], 'add')