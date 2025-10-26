from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import json


class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)  # Authenticate the client
        self.calculator_url = reverse('calculator')
        self.calculations_url = reverse('calculations')

    def test_get_endpoint(self):
        Calculation.objects.create(num1=5.0, num2=3.0, operation='add', result=8.0)
        response = self.client.get(self.calculations_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['num1'], 5.0)
        self.assertEqual(response.data[0]['num2'], 3.0)
        self.assertEqual(response.data[0]['operation'], 'add')
        self.assertEqual(response.data[0]['result'], 8.0)

    def test_post_endpoint(self):
        data = {
            'num1': 10.5,
            'num2': 20.3,
            'operation': 'add'
        }
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['num1'], 10.5)
        self.assertEqual(response.data['num2'], 20.3)
        self.assertEqual(response.data['operation'], 'add')
        self.assertEqual(response.data['result'], 30.8)  # Result computed by view

    def test_post_add_positive_floats(self):
        data = {
            'num1': 10.5,
            'num2': 20.3,
            'operation': 'add'
        }
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 30.8)

    def test_post_add_negative_float_with_zero(self):
        data = {
            'num1': -5.7,
            'num2': 0.0,
            'operation': 'add'
        }
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -5.7)

    def test_post_add_reject_non_numeric_string_input(self):
        data = {
            'num1': 10.5,
            'num2': "abc",
            'operation': 'add'
        }
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)

    def test_post_add_reject_missing_required_operand(self):
        data = {
            'num1': 15.0,
            'operation': 'add'
        }
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)

    def test_post_subtract_positive_numbers(self):
        data = {
            'num1': 10.0,
            'num2': 5.0,
            'operation': 'subtract'
        }
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)

    def test_post_subtract_negative_numbers(self):
        data = {
            'num1': -10.0,
            'num2': -5.0,
            'operation': 'subtract'
        }
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -5.0)

    def test_post_subtract_invalid_operation(self):
        data = {
            'num1': 10.0,
            'num2': 5.0,
            'operation': 'invalid'
        }
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)

    def test_post_subtract_missing_operand(self):
        data = {
            'num1': 10.0,
            'operation': 'subtract'
        }
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)

    def test_post_multiply_positive_numbers(self):
        data = {
            'num1': 2.5,
            'num2': 3.0,
            'operation': 'multiply'
        }
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 7.5)

    def test_post_multiply_mixed_sign_and_zero(self):
        data = {
            'num1': -2.0,
            'num2': 0.0,
            'operation': 'multiply'
        }
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 0.0)

    def test_post_multiply_reject_non_numeric_input(self):
        data = {
            'num1': 'abc',
            'num2': 3.0,
            'operation': 'multiply'
        }
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

    def test_post_multiply_reject_missing_parameter(self):
        data = {
            'num1': 2.5,
            'operation': 'multiply'
        }
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)

    def test_post_divide_positive_integers(self):
        data = {
            'num1': 10.0,
            'num2': 2.0,
            'operation': 'divide'
        }
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)

    def test_post_divide_decimal_inputs(self):
        data = {
            'num1': 7.5,
            'num2': 2.5,
            'operation': 'divide'
        }
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 3.0)

    def test_post_divide_by_zero(self):
        data = {
            'num1': 10.0,
            'num2': 0.0,
            'operation': 'divide'
        }
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)

    def test_post_divide_non_numeric_numerator(self):
        data = {
            'num1': 'abc',
            'num2': 2.0,
            'operation': 'divide'
        }
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

    def test_get_calculation_detail(self):
        calculation = Calculation.objects.create(num1=5.0, num2=3.0, operation='add', result=8.0)
        detail_url = reverse('calculation_detail', args=[calculation.pk])
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['num1'], 5.0)
        self.assertEqual(response.data['num2'], 3.0)
        self.assertEqual(response.data['operation'], 'add')
        self.assertEqual(response.data['result'], 8.0)

    def test_update_calculation(self):
        calculation = Calculation.objects.create(num1=5.0, num2=3.0, operation='add', result=8.0)
        update_url = reverse('calculation_update', args=[calculation.pk])
        data = {
            'num1': 10.0,
            'num2': 5.0,
            'operation': 'subtract'
        }
        response = self.client.put(update_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['num1'], 10.0)
        self.assertEqual(response.data['num2'], 5.0)
        self.assertEqual(response.data['operation'], 'subtract')

    def test_delete_calculation(self):
        calculation = Calculation.objects.create(num1=5.0, num2=3.0, operation='add', result=8.0)
        delete_url = reverse('calculation_delete', args=[calculation.pk])
        response = self.client.delete(delete_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)