from django.core.exceptions import ValidationError
from django.db import models

from employees.models import Employee


class Workplace(models.Model):
    table_number = models.PositiveIntegerField("Номер стола", unique=True)
    description = models.TextField("Дополнительная информация", blank=True)
    employee = models.OneToOneField(
        Employee,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="workplace",
        verbose_name="Сотрудник",
    )

    class Meta:
        verbose_name = "Рабочее место"
        verbose_name_plural = "Рабочие места"

    def clean(self):
        super().clean()
        if not self.employee or self.table_number is None:
            return

        testers = {"тестировщик"}
        developers = {"разрабочтик", "бэкендер", "фронтендер"}

        emp_skills = {s.name.strip().lower() for s in self.employee.skills.all()}
        is_tester = bool(emp_skills & testers)
        is_developer = bool(emp_skills & developers)

        if not (is_tester or is_developer):
            return

        neighbors = (
            Workplace.objects.filter(
                table_number__in=[self.table_number - 1, self.table_number + 1],
                employee__isnull=False,
            )
            .exclude(pk=self.pk)
            .select_related("employee")
            .prefetch_related("employee__skills")
        )

        for neighbor in neighbors:
            neighbor_skills = {
                s.name.strip().lower() for s in neighbor.employee.skills.all()
            }
            if is_tester and (neighbor_skills & developers):
                raise ValidationError(
                    f"Нельзя посадить тестировщика за стол №{self.table_number}: "
                    f"за соседним столом №{neighbor.table_number} сидит разработчик."
                )
            if is_developer and (neighbor_skills & testers):
                raise ValidationError(
                    f"Нельзя посадить разработчика за стол №{self.table_number}: "
                    f"за соседним столом №{neighbor.table_number} сидит тестировщик."
                )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Стол №{self.table_number}"
