from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Employee, EmployeeSkill, Skill

User = get_user_model()


class EmployeeViewsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username="testuser", password="testpassword123"
        )
        cls.skill = Skill.objects.create(name="Python")
        cls.employees = []
        base_date = timezone.now().date()
        for i in range(12):
            emp_user = User.objects.create_user(
                username=f"user_{i}", password="password123"
            )
            emp = Employee.objects.create(
                user=emp_user,
                gender="M",
                first_name=f"Имя_{i}",
                last_name=f"Фамилия_{i}",
                date_of_employment=base_date - timedelta(days=12 - i),
            )
            EmployeeSkill.objects.create(employee=emp, skill=cls.skill, level=5)
            cls.employees.append(emp)

        cls.latest_employee = cls.employees[-1]

    def test_index_page_status_and_context(self):
        response = self.client.get(reverse("employees:index"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "index.html")

        self.assertEqual(response.context["total_employees"], 12)
        self.assertEqual(len(response.context["employees"]), 4)
        self.assertEqual(response.context["employees"][0], self.latest_employee)

    def test_employee_list_page_status_and_pagination(self):
        response = self.client.get(reverse("employees:list"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "employees/employee_list.html")

        self.assertTrue(response.context["is_paginated"])
        self.assertEqual(len(response.context["employees"]), 10)

    def test_employee_detail_access_anonymous(self):
        url = reverse("employees:detail", kwargs={"pk": self.latest_employee.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_employee_detail_access_and_context_authorized(self):
        self.client.force_login(self.user)
        url = reverse("employees:detail", kwargs={"pk": self.latest_employee.pk})
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "employees/employee_detail.html")
        self.assertEqual(response.context["employee"], self.latest_employee)
