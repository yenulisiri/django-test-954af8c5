from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation


class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_model_creation(self):
        calculation = Calculation.objects.create(
            num1=10.5,
            num2=20.3,
            operation='add',
            result=30.8
        )
        self.assertEqual(calculation.num1, 10.5)
        self.assertEqual(calculation.num2, 20.3)
        self.assertEqual(calculation.operation, 'add')
        self.assertEqual(calculation.result, 30.8)
        self.assertIsNotNone(calculation.timestamp)

    def test_model_validation(self):
        calculation = Calculation(
            num1=10.0,
            num2=0.0,
            operation='divide',
            result=0.0  # Initial value, will be updated
        )
        with self.assertRaises(ValidationError) as context:
            calculation.clean()  # Call the model's clean method
        self.assertEqual(str(context.exception), "['Division by zero is not allowed.']")

    def test_model_methods(self):
        calculation = Calculation.objects.create(
            num1=5.0,
            num2=3.0,
            operation='add',
            result=8.0
        )
        self.assertEqual(str(calculation), "5.0 add 3.0 = 8.0")