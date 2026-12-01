from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from employees.models import Employee, EmployeeSkill, Skill

from .models import Workplace

User = get_user_model()


class WorkplaceValidatorTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        skill_qa = Skill.objects.create(name="Тестировщик")
        skill_backend = Skill.objects.create(name="Бэкендер")
        skill_frontend = Skill.objects.create(name="Фронтендер")

        user_qa = User.objects.create_user(username="qa_user", password="123")
        cls.tester = Employee.objects.create(
            user=user_qa, gender="F", first_name="Анна", last_name="Тестова"
        )
        EmployeeSkill.objects.create(employee=cls.tester, skill=skill_qa, level=8)

        user_be = User.objects.create_user(username="be_user", password="123")
        cls.backend_dev = Employee.objects.create(
            user=user_be, gender="M", first_name="Иван", last_name="Бэкендов"
        )
        EmployeeSkill.objects.create(
            employee=cls.backend_dev, skill=skill_backend, level=9
        )

        user_fe = User.objects.create_user(username="fe_user", password="123")
        cls.frontend_dev = Employee.objects.create(
            user=user_fe, gender="F", first_name="Елена", last_name="Фронтендова"
        )
        EmployeeSkill.objects.create(
            employee=cls.frontend_dev, skill=skill_frontend, level=7
        )

    def test_developer_cannot_sit_next_to_tester(self):
        Workplace.objects.create(table_number=2, employee=self.tester)

        with self.assertRaises(ValidationError):
            Workplace.objects.create(table_number=1, employee=self.backend_dev)

        with self.assertRaises(ValidationError):
            Workplace.objects.create(table_number=3, employee=self.frontend_dev)

    def test_tester_cannot_sit_next_to_developer(self):
        Workplace.objects.create(table_number=5, employee=self.backend_dev)

        with self.assertRaises(ValidationError):
            Workplace.objects.create(table_number=4, employee=self.tester)

    def test_tester_and_developer_can_sit_at_non_adjacent_tables(self):
        wp_tester = Workplace.objects.create(table_number=2, employee=self.tester)
        wp_dev = Workplace.objects.create(table_number=4, employee=self.backend_dev)

        self.assertEqual(wp_tester.table_number, 2)
        self.assertEqual(wp_dev.table_number, 4)
